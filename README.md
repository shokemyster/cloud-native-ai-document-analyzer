# AI Document Analyzer

A production-style Cloud Native AI application built to learn modern software architecture, asynchronous processing, and AI-powered document analysis.

The project demonstrates how to build a scalable AI system using separated components, background workers, and cloud-native design principles instead of a traditional monolithic architecture.

---

# Features

- Upload PDF documents
- Background processing with Celery
- Redis job queue
- AI-powered document analysis
- Structured AI output using OpenAI Responses API
- PostgreSQL persistence
- Analysis history
- REST API with FastAPI
- React frontend
- Docker Compose local environment

---

# Architecture

```text
                React Frontend
                       │
                 HTTP / REST
                       │
                FastAPI Backend
                       │
        Save metadata & enqueue job
                       │
                   PostgreSQL
                       │
                    Redis Queue
                       │
                 Celery Worker
                       │
         PDF Extraction & Processing
                       │
                 OpenAI Responses API
                       │
              Store Analysis Result
                       │
                  PostgreSQL
```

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

---

# Project Structure

```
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

# How It Works

1. User uploads a PDF document.
2. FastAPI stores the document metadata.
3. Backend creates a processing job.
4. Job is pushed into Redis.
5. Celery Worker picks up the job.
6. Worker extracts document text.
7. Worker sends extracted text to OpenAI.
8. Structured analysis is returned.
9. Result is stored in PostgreSQL.
10. Frontend displays analysis history.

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

⬜ Object Storage (S3 / MinIO)

⬜ Kubernetes Deployment

⬜ RAG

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

- MinIO / Amazon S3
- Kubernetes
- Helm
- GitHub Actions
- Terraform
- Vector Database
- RAG Pipeline
- Authentication
- Monitoring
- Cloud Deployment

---

## High-Level Architecture

```mermaid
flowchart TD

    U[User]

    U --> FE[React Frontend]

    FE -->|REST API| API[FastAPI Backend]

    API --> DB[(PostgreSQL)]

    API --> Q[(Redis Queue)]

    Q --> W[Celery Worker]

    W --> EXT[Document Extractor]

    EXT --> AI[OpenAI Responses API]

    AI --> W

    W --> DB

    FE -->|View Analysis| API
```

---

## Processing Flow

```mermaid
sequenceDiagram

participant User
participant Frontend
participant Backend
participant Redis
participant Worker
participant OpenAI
participant DB

User->>Frontend: Upload PDF
Frontend->>Backend: POST /documents
Backend->>DB: Save metadata
Backend->>Redis: Enqueue job
Backend-->>Frontend: Accepted (202)

Worker->>Redis: Fetch job
Worker->>DB: Read document
Worker->>OpenAI: Analyze document
OpenAI-->>Worker: Structured Output
Worker->>DB: Save analysis

Frontend->>Backend: GET /analysis
Backend-->>Frontend: Analysis Result
```

---

# Author

**Shoki Hirayama**

Building AI systems while learning Cloud Native architecture in public.
