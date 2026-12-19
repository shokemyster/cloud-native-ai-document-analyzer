# AI Document Analyzer

A production-style Cloud Native AI application built to learn modern software architecture, asynchronous processing, and AI-powered document analysis.

The project demonstrates how to build a scalable AI system using separated components, background workers, and cloud-native design principles instead of a traditional monolithic architecture.

---

# Why I Built This

I built this project to better understand how modern Cloud Native AI systems are designed beyond Docker and Kubernetes.

Instead of focusing on individual technologies, the goal is to understand how responsibilities are separated across components, how asynchronous processing works, and how AI systems operate in production.

---

# High-Level Architecture

```mermaid
flowchart TD

    U[User]

    U --> FE[React Frontend]

    FE -->|REST API| API[FastAPI Backend]

    API --> DB[(PostgreSQL)]

    API --> S3[(MinIO / S3)]
    API --> Q[(Redis Queue: job IDs only)]

    Q --> W[Celery Worker]

    S3 --> W

    W --> EXT[Document Extractor]

    EXT --> AI[OpenAI Responses API]

    AI --> W

    W --> DB

    FE -->|View Analysis| API
```

---

# Features

- Upload PDF documents
- Background processing with Celery
- Redis job queue
- MinIO S3-compatible document storage
- AI-powered document analysis
- Structured AI output using OpenAI Responses API
- PostgreSQL persistence
- Analysis history
- REST API with FastAPI
- React frontend
- Docker Compose local environment

---

# Tech Stack

## Frontend

- React
- TypeScript
- Vite

## Backend

- FastAPI
- SQLAlchemy
- Alembic
- Pydantic

## AI

- OpenAI Responses API
- Structured Outputs

## Background Processing

- Celery
- Redis

## Database

- PostgreSQL

## Infrastructure

- Docker
- Docker Compose
- MinIO (S3-compatible object storage)

---

# Project Structure

```text
frontend/
backend/
    app/
        api/
        analysis/
        models/
        repositories/
        schemas/
        services/
        worker/
deploy/
docs/
scripts/
```

---

# Processing Flow

```mermaid
sequenceDiagram

participant User
participant Frontend
participant Backend
participant Redis
participant MinIO
participant Worker
participant OpenAI
participant DB

User->>Frontend: Upload PDF
Frontend->>Backend: POST /documents
Backend->>MinIO: Store document bytes
Backend->>DB: Save metadata
Backend->>Redis: Enqueue job ID (no file bytes)
Backend-->>Frontend: Accepted (202)

Worker->>Redis: Fetch job
Worker->>DB: Read document storage key
Worker->>MinIO: Read document bytes
Worker->>OpenAI: Analyze document
OpenAI-->>Worker: Structured Output
Worker->>DB: Save analysis

Frontend->>Backend: GET /analysis
Backend-->>Frontend: Analysis Result
```

---

# How It Works

1. User uploads a PDF document.
2. FastAPI stores document bytes in MinIO and metadata in PostgreSQL.
3. Backend creates a processing job and pushes only its ID into Redis.
4. Celery Worker picks up the job and resolves its object-storage key from PostgreSQL.
5. Worker reads document bytes from MinIO and extracts text.
6. Worker sends extracted text to OpenAI.
7. Structured analysis is stored in PostgreSQL and displayed by the frontend.

## Local development

Start the stack with `docker compose up --build`. MinIO's S3 API is available at
`http://localhost:9000` and its console at `http://localhost:9001` using the
development credentials `minioadmin` / `minioadmin`.

Both API and Worker use the same `APP_STORAGE_BACKEND` configuration. Compose
defaults to `minio`. For filesystem-backed development, use `local` and configure
`APP_UPLOAD_DIRECTORY`. The `minio` backend uses the following settings.

- `APP_S3_ENDPOINT_URL`
- `APP_S3_ACCESS_KEY_ID`
- `APP_S3_SECRET_ACCESS_KEY`
- `APP_S3_BUCKET_NAME`
- `APP_S3_REGION`

For Amazon S3, set `APP_STORAGE_BACKEND=s3`, `APP_S3_BUCKET_NAME` to the name of an
existing bucket, and `APP_S3_REGION` to its AWS Region. Boto3 resolves the AWS
endpoint and credentials through its standard configuration and credential
chain. On EKS, grant the API and Worker service accounts access to the bucket
using EKS Pod Identity.

---

# Design Principles

This project intentionally follows Cloud Native architecture principles.

- Separation of Concerns
- Layered Architecture
- Background Processing
- Asynchronous Workflows
- Replaceable AI Provider
- Production-oriented Project Structure

The goal is not simply to integrate AI, but to understand how modern AI systems are designed and operated.

---

# Current Status

✅ React Frontend

✅ FastAPI Backend

✅ PostgreSQL

✅ Redis Queue

✅ Celery Worker

✅ OpenAI Integration

✅ AI Document Analysis

✅ Docker Compose

✅ Object Storage (S3 / MinIO)

✅ Local Kubernetes Deployment (kind)

⬜ AWS Deployment (Amazon EKS)

⬜ Authentication

⬜ Observability

---

# Learning Goals

This repository is part of my Cloud Native AI Engineer journey.

Topics explored include:

- Docker
- Kubernetes
- Cloud Native Architecture
- System Design
- AI Integration
- Worker Architecture
- Asynchronous Processing
- Cloud Security
- RAG
- AI Agents

---

# Future Roadmap

- Amazon S3 deployment configuration
- Kubernetes
- Helm
- GitHub Actions
- Terraform
- Authentication
- Monitoring
- Cloud Deployment

---

# Related Articles

- **Cloud Native Isn't About Docker or Kubernetes** _(coming soon)_

---

# Author

**Shoki Hirayama**

Building AI systems. Sharing what I learn.
