<p align="center">
  <img src="public/cis_logo2.png" alt="CrustaScan Logo" width="130" />
</p>

# CrustaScan API - Crustaceans Identifier System (Local API)

> A locally-runnable Flask API for crustacean species classification, containerized with Docker and migrated from AWS/Firebase to PostgreSQL.

This is the local backend repository for the **CIS (Crustaceans Identifier System)**, a thesis project developed at **Holy Angel University, School of Computing**, under the Computer Science program.

> **Note:** This is the local version of the API. The original cloud-based version (AWS EC2 + Firebase) is no longer active. This repository was created so students can run the full system locally using Docker.

---

## About the Project

The CrustaScan API serves as the prediction engine for the CrustaScan mobile application. It accepts a crustacean image, preprocesses it, applies K-Means clustering, and feeds both the image and cluster vector into a dual-input VGG16-based CNN model to predict the species. This local version uses PostgreSQL (via Docker) instead of Firebase for data persistence.

### Model Overview

| Component               | Detail                                    |
| ----------------------- | ----------------------------------------- |
| CNN Architecture        | Dual-input VGG16 (transfer learning)      |
| Clustering              | K-Means (K=7, silhouette-optimized)       |
| Feature Vector          | 157-dimensional (color + shape + texture) |
| Input Image Size        | 224×224 px                                |
| Target Species          | 5                                         |
| Training Accuracy       | 0.99                                      |
| Testing Accuracy        | 0.95                                      |
| Average Prediction Time | ~450–520 ms                               |

### Supported Species

| Common Name        | Scientific Name      |
| ------------------ | -------------------- |
| Blue Swimming Crab | _Portunus pelagicus_ |
| Mud Crab           | _Scylla serrata_     |
| River Crab         | _Varuna litterata_   |
| Giant Tiger Prawn  | _Penaeus monodon_    |
| Whiteleg Shrimp    | _Penaeus vannamei_   |

---

## Tech Stack

| Layer            | Technology                          |
| ---------------- | ----------------------------------- |
| Framework        | Flask                               |
| Language         | Python 3.9                          |
| Deep Learning    | TensorFlow / Keras                  |
| Machine Learning | scikit-learn                        |
| Image Processing | OpenCV                              |
| Database         | PostgreSQL (migrated from Firebase) |
| DB Admin         | pgAdmin                             |
| Containerization | Docker & Docker Compose             |

---

## Prerequisites

**Git**

```bash
git --version
# Install: https://git-scm.com/download/win
```

**Docker & Docker Compose**

```bash
docker --version
docker-compose --version
# Install: https://www.docker.com/products/docker-desktop
```

**System Requirements**
| Requirement | Minimum |
|---|---|
| OS | Windows 10/11 |
| RAM | 16 GB |
| Storage | 10 GB free |
| Network | Internet (for pulling Docker images) |

---

## Getting Started

### Step 1: Clone the repository

```bash
git clone https://github.com/gh-kimcharles/CIS-crustascan-api_local.git
cd CIS-crustascan-api_local
```

### Step 2: Open Docker Desktop

Make sure Docker Desktop is running before proceeding.

### Step 3: Build Docker containers

```bash
docker-compose build
```

### Step 4: Start Docker containers

```bash
docker-compose up -d
```

### Step 5: Verify containers are running

```bash
docker ps
```

### Step 6: Check API logs

```bash
docker logs -f cis_flask_api
```

Expected output:

```
Loading ML models...
Loading models from local /models directory...
Models successfully loaded from local storage.
Models loaded successfully!
* Running on http://0.0.0.0:5000
```

### Step 7: Test API health

```bash
curl http://localhost:5000/health
```

Expected response:

```json
{
  "status": "healthy",
  "timestamp": "2025-10-20T10:30:00.123456",
  "database": "connected",
  "models_loaded": true
}
```

---

## API Reference

### `POST /predict`

Accepts a base64-encoded image and returns the predicted crustacean species with a confidence score.

**Request**

```json
{
  "image": "<base64-encoded-image-string>"
}
```

**Response**

```json
{
  "prediction": "Blue Swimming Crab",
  "confidence": 0.9812,
  "scientific_name": "Portunus pelagicus"
}
```

### `GET /health`

Returns the current health status of the API and database connection.

---

## Database Management (pgAdmin)

pgAdmin is included in the Docker setup for easy database management.

### Step 1: Access pgAdmin

Open your browser and navigate to:

```
http://localhost:5050
```

### Step 2: Login

```
Email:    admin@cis.com
Password: admin
```

### Step 3: Connect to server

When prompted for the server password:

```
Password: cis_password
```

### Step 4: View tables

Right-click any table → **View/Edit Data** → **All Rows**

Available tables:

- `users` - registered user accounts
- `history` - past identification results
- `favorites` - bookmarked species per user

---

## Environment Variables

Copy `.env.example` and fill in your values:

```bash
cp .env.example .env
```

```env
# .env.example
MODEL_URL=YOUR_S3_MODEL_URL
KMEANS_URL=YOUR_S3_KMEANS_URL
SCALER_URL=YOUR_S3_SCALER_URL
```

> For local Docker setup, models are loaded directly from the `/models` directory - S3 URLs are only needed for cloud deployment.

---

## Related Repository

- **Local Mobile App:** [CIS-crustascan-app_local](https://github.com/gh-kimcharles/CIS-crustascan-app_local) - Flutter Android application

> Start this API first before building or running the Flutter app.

---

## Video Demonstration

[Watch Demo](https://drive.google.com/file/d/1ejugzzH8qdswk8ppI4_RXW85UTToT9hC/view?usp=sharing)

---

## Authors

Developed as a thesis project at **Holy Angel University — School of Computing**

- Kobe Lester D. Cruz
- Kim Charles M. De Guzman
- Alfred Anthony J. Lapuz
- Djohn Paul A. Turla

---

## License

This project was developed for academic purposes as part of a Computer Science thesis at Holy Angel University.
