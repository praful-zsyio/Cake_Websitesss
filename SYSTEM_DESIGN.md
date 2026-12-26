# Crumb Room & Bowl Room — System Design

```mermaid
flowchart LR
  Client["React + Vite + Tailwind SPA / Bowl Room WebGL"] --> Nginx["Nginx Load Balancer (least_conn + edge rate limit)"]
  Nginx --> API1["Django API Replica 1 (Gunicorn)"]
  Nginx --> API2["Django API Replica 2 (Gunicorn)"]
  Nginx --> RAG["RAG Microservice (:8010)"]
  API1 --> Redis["Redis 7 (cache + rate-limit buckets)"]
  API2 --> Redis
  RAG --> Redis
  API1 --> PG["PostgreSQL 16 (primary catalog & orders)"]
  API2 --> PG
```

## Components
- **Authentication & Authorization**: Stateless HMAC-SHA256 JWT access/refresh tokens (`Cake_Website/security.py`) with RBAC roles (`customer`, `staff`, `admin`) enforced via `@require_auth` and `@require_roles`.
- **Rate Limiting**: Two layers — Nginx `limit_req_zone` at the edge plus Django `RateLimitMiddleware` (`Cake_Website/middleware.py`) backed by Redis with automatic `LocMemCache` fallback.
- **Caching**: Redis (`REDIS_URL`) caches API responses and RAG queries with `LocMemCache` fallback in local dev.
- **RAG Engine**: Grounded TF-IDF cosine-similarity retriever (`Cake_Website/rag.py`) indexing live database `Cake` entries plus bakery policy/FAQ docs, returning cited answers at `POST /api/rag/query/`.
- **Microservices**: Core Django API (`:8000`) plus decoupled `rag-service` (`services/rag_service/`, `:8010`) orchestrated via `docker-compose.yml`.
- **Kubernetes & Autoscaling**: `k8s/` manifests with 3 API replicas, `/healthz` + `/readyz` probes, Ingress rate limit, Redis service, and CPU-based HPA (2–10 pods).
- **CI/CD**: `.github/workflows/ci-cd.yml` runs Django checks, migrations check, seed + smoke tests, React/Vite production build, and Docker image builds.
