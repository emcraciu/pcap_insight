Architecture overview — pcap_insight

High-level components

1. Web UI (frontend)
   - Responsibilities: upload pcaps, display analysis jobs and artifacts, interactive visualizations
   - Tech: React + Vite / Next.js, TypeScript, charting (D3/visx)

2. Backend API (ingest + control)
   - Responsibilities: authentication, upload handling, job orchestration, metadata storage
   - Tech: Python FastAPI, Pydantic for schemas

3. Parser service
   - Responsibilities: convert pcap -> canonical features
   - Tech: scapy or pyshark; output JSON/Parquet; stream large files

4. Model / Inference service
   - Responsibilities: convert features -> insights using LLMs/models, scoring and explanation; support batching, request queuing, rate-limiting, caching, and provenance.
   - Tech: Python wrappers around transformer models or external APIs, caching; development uses in-memory queue & token-bucket rate limiter; production should use durable brokers (Redis/RabbitMQ/Kafka) and an API gateway for rate-limiting and authentication.

5. Storage
   - Responsibilities: raw pcaps (object store), parsed features (Parquet/JSON), DB for metadata (Postgres)

6. Orchestration & CI/CD
   - Responsibilities: job queues (Redis/RabbitMQ), tasks (Celery/RQ), CI pipelines

7. Monitoring & Security
   - Logging: structured logs, request traces
   - Metrics: Prometheus-compatible metrics and Grafana dashboards
   - Security: RBAC, file sandboxing, signed URLs for object storage

Data flow

User -> UI upload -> Backend stores pcap (object store) -> backend creates job -> parser worker receives job -> produces features stored in data store -> inference agent requests features -> model returns insights -> backend persists insights and notifies UI

API sketches

- POST /api/v1/upload
  - body: multipart/form-data pcap file, metadata
  - response: job id

- GET /api/v1/jobs/{id}
  - response: status, progress, artifacts links

- GET /api/v1/insights/{job_id}
  - response: structured insights (summary, anomalies, evidence traces)

Modeling notes

- Keep prompts and templates versioned
- Attach provenance (model id, prompt, time, parameters) to every insight
- Implement deterministic evaluation harness for models (golden pcaps)

Scaling considerations

- Use streaming parsing for large pcaps
- Shard storage and workers; use autoscaling for inference
- Cache repeated model queries for similar features

Security and privacy

- Sanitize and limit file sizes
- Execute parsing in restricted containers or sandboxes
- Encrypt stored pcaps and restrict access

Deployment

- Local dev: docker-compose for services
- Production: k8s manifests and Helm charts (optional)

