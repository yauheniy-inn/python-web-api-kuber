# API Proxy Server with Python and Docker

This project demonstrates the setup of a simple Python web server, containerized with Docker.

## TASK:

### 1) Web Server & Database

* Create a simple web server using Python or Node.js.
* Select any public API that supports text-based queries.
* Proxy the APIs from this web server.
* Dockerize the application.
* Install Database - RethinkDB\MongoDB using Docker.
* Establish a connection from the application to the chosen database using environment variables.

### 2) Docker Compose

* Create a Docker Compose configuration to run the above services together.

### 3) Kubernetes

* Set up a Kubernetes cluster to orchestrate the solution.
* Use Kustomize to create configurations for three different clusters: dev, staging, and production.
* Control various layers using Kustomize (e.g., ports, connection URLs).
* Install Ingress and configure communication between pods using appropriate services.
* Create a Kubernetes secret for the exposed API.
* Create a Kubernetes secret for the Database credentials and utilize it within pods to connect securely to the database.
* Implement a Kubernetes CronJob that rotates the credentials every minute and triggers pod reconnections to the database - strive to zero downtime of the services.

---

## Implementation:

### Web Server & Database in Docker Compose

#### Features

* **Python Web Server**: A simple web server built with Flask.
* **API Proxy**: Proxies text-based search queries to the [GameBrain](https://gamebrain.co/) API. ([Documentation](https://github.com/ddsky/gamebrain-api-clients/blob/master/python/README.md))
* **Query Logging**: Every search query is logged to a RethinkDB database.
* **Containerized**: The application and database are managed by Docker Compose.

#### Prerequisites

* Docker
* Docker Compose

#### Setup and Installation

1.  **Clone the project** 
2.  **Create an environment file**: Create a file named `.env` and add your GameBrain API key.
    ```
    GAMEBRAIN_API_KEY="your key"
    ```
3.  **Build and run the application**:
    ```bash
    docker-compose up --build
    ```
    ![Screenshot](https://github.com/yauheniy-inn/python-web-api-kuber/blob/873cd47156de57ce5c94edd3a7f6712c47ac3172/Images/Screenshot_1.png)

#### Usage

The web server will be available locally at `http://localhost:5000`.

* **Health Check**: `curl http://localhost:5000/health`
* **Search for Games**: `curl "http://localhost:5000/search?q=something"`

##### Example Usage

**Request:**
```bash
curl "http://localhost:5000/search?q=gothic"
```

**Responce:**
``` {
  "results": [
    {
      "adult_only": false,
      "genre": "Open World Role Playing",
      "id": 438337,
      "image": "[https://img.gamebrain.co/games/494/gothic_1_piranhabytes_2001_43.jpg](https://img.gamebrain.co/games/494/gothic_1_piranhabytes_2001_43.jpg)",
      "link": "[https://gamebrain.co/game/gothic-1](https://gamebrain.co/game/gothic-1)",
      "name": "Gothic",
      "rating": {
        "count": 4551,
        "mean": 0.8315016666666668
      },
      "year": 2001
    },
    {
      "adult_only": false,
      "genre": "Open World Role Playing",
      "id": 688777,
      "image": "[https://img.gamebrain.co/games/302/gothic_piranhabytes_2007_1.jpg](https://img.gamebrain.co/games/302/gothic_piranhabytes_2007_1.jpg)",
      "link": "[https://gamebrain.co/game/gothic](https://gamebrain.co/game/gothic)",
      "name": "Gothic",
      "rating": {
        "count": 385,
        "mean": 0.856494
      },
      "year": 2001
    },
    {
      "adult_only": false,
      "genre": "Open World Role Playing",
      "id": 399425,
      "image": "[https://img.gamebrain.co/games/498/gothic_3_piranhabytes_2006_31.jpg](https://img.gamebrain.co/games/498/gothic_3_piranhabytes_2006_31.jpg)",
      "link": "[https://gamebrain.co/game/gothic-3](https://gamebrain.co/game/gothic-3)",
      "name": "Gothic 3",
      "rating": {
        "count": 3580,
        "mean": 0.6950996593968453
      },
      "year": 2009
    }
  ]
}
```

**DB entry:**

![Screenshot](https://github.com/yauheniy-inn/python-web-api-kuber/blob/873cd47156de57ce5c94edd3a7f6712c47ac3172/Images/Screenshot_2.png)


---

### Part 2: Kubernetes + Kustomize

This section covers orchestrating the application in a Kubernetes cluster, with environment-specific configurations.

#### Features

* **Orchestration with Kubernetes**: Manages the deployment and lifecycle of the web server and database.
* **Environment Management with Kustomize**: Provides separate configurations for `dev`, `staging`, and `production` environments from a common base.
* **External Access via Ingress**: Exposes the web service to the internet through a single entry point.
* **Automated Credential Rotation**: A CronJob runs every minute to change the database password and trigger a zero-downtime rolling update of the application pods.

#### Prerequisites

* `kubectl` CLI
* Access to a Kubernetes cluster (e.g., GKE, Minikube)
* A Docker image of the application pushed to a container registry.

#### Setup and Installation

1.  **Clone repo or create the Kubernetes manifests** in the `k8s/` directory structure.
2.  **Create an environment file**: Create a file named `.env` in the `k8s/base/` and add your GameBrain API key.

    ```
    GAMEBRAIN_API_KEY="your key"
    ```
3.  **Deploy an environment** (e.g., `dev`):
    ```bash
    kubectl apply -k k8s/overlays/dev
    ```
    ![Screenshot](https://github.com/yauheniy-inn/python-web-api-kuber/blob/873cd47156de57ce5c94edd3a7f6712c47ac3172/Images/Screenshot_3.png)

#### Example Usage

1.  **Find the external IP address** of the Ingress controller:
    ```bash
    kubectl get ingress -n proxy-app
    ```
    Wait for an IP to be assigned in the `ADDRESS` column.

2.  **Access the service** using `curl`. Replace `<EXTERNAL_IP>` with the address from the previous step and `dev.proxy.com` with the hostname for your environment.
    ```bash
    curl "http://<EXTERNAL_IP>/search?q=somefinegame"
    ```
    ![Screenshot](https://github.com/yauheniy-inn/python-web-api-kuber/blob/873cd47156de57ce5c94edd3a7f6712c47ac3172/Images/Screenshot_5.png)

# Environment: GCP & GKE Autopilot

Task was performed and tested using the Kubernetes cluster that was orchestrated using **Google Kubernetes Engine (GKE)** in **Autopilot** mode. The entire setup was run within the limits of the **GCP Free Tier**, demonstrating a cost-effective solution.

---

## Potential Improvements

* **CI/CD Pipeline**: Implement a full CI/CD pipeline to automate testing,  image builds, and deployments to Kubernetes environments.
* **Caching Layer**: Introduce a Redis cache to store results from the GameBrain API, reducing latency and the number of external requests.
* **Monitoring & Logging**: Integrate Prometheus and Grafana for monitoring application metrics and Loki for centralized log aggregation.
* **Update Kustomize Configuration**: Refactor the Kustomize overlay files to use the resources field instead of the bases field to align with current best practices.
