import os
import gamebrain
from gamebrain.rest import ApiException
from rethinkdb import r
from flask import Flask, request, jsonify

app = Flask(__name__)

RDB_HOST = os.environ.get('RETHINKDB_HOST', 'localhost')
RDB_PORT = os.environ.get('RETHINKDB_PORT', '28015')
DB_NAME = 'gamebrain_proxy'

GAMEBRAIN_API_KEY = os.environ.get('GAMEBRAIN_API_KEY')

configuration = gamebrain.Configuration()
configuration.api_key['api-key'] = GAMEBRAIN_API_KEY
api_client = gamebrain.ApiClient(configuration)
gamebrain_api_instance = gamebrain.DefaultApi(api_client)

def db_connect():
    try:
        connection = r.connect(host=RDB_HOST, port=RDB_PORT)
        return connection
    except r.errors.RqlDriverError as e:
        print(f"Error connecting to RethinkDB: {e}")
        return None

@app.before_request
def setup_database():
    conn = db_connect()
    if not conn:
        return

    try:
        if DB_NAME not in r.db_list().run(conn):
            r.db_create(DB_NAME).run(conn)
            print(f"Database '{DB_NAME}' created.")
        
        conn.use(DB_NAME)

        if 'queries' not in r.table_list().run(conn):
            r.table_create('queries').run(conn)
            print("Table 'queries' created.")
    
    except r.errors.RqlRuntimeError as e:
        print(f"Database setup error (might be expected): {e}")
    finally:
        if conn:
            conn.close()

@app.route('/search', methods=['GET'])
def search_games():
    if not GAMEBRAIN_API_KEY:
        return jsonify({"error": "API key is not configured on the server."}), 500

    query = request.args.get('q')
    if not query:
        return jsonify({"error": "Query parameter 'q' is required"}), 400

    conn = db_connect()
    if conn:
        try:
            conn.use(DB_NAME)
            r.table('queries').insert({'query': query, 'timestamp': r.now()}).run(conn)
            print(f"Logged query '{query}' to the database.")
        except Exception as e:
            print(f"Failed to log query to DB: {e}")
        finally:
            if conn:
                conn.close()
    
    try:
        api_response = gamebrain_api_instance.suggest(query, limit=10, api_key=GAMEBRAIN_API_KEY)
        return jsonify(api_response.to_dict())
    except ApiException as e:
        return jsonify({"error": f"Failed to reach GameBrain API: {e.body}"}), e.status

@app.route('/health', methods=['GET'])
def health_check():
    db_status = "connected"
    conn = db_connect()
    if not conn:
        db_status = "disconnected"
    else:
        conn.close()

    api_key_status = "configured" if GAMEBRAIN_API_KEY else "not_configured"

    return jsonify({
        "status": "ok",
        "database": db_status,
        "apiKey": api_key_status
    }), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)

