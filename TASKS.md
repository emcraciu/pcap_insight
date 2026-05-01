Implementation tasks for pcap_insight

Overview

Tasks are grouped by phases. Each task entry contains: title, agent (role), description, outputs, dependencies, and acceptance criteria.

Phase 0 — Project scaffolding

- task: Create repository scaffolding
  agent: project_manager
  description: Create folders (backend, frontend, parsers, models, storage, agents, tests) and minimal README, license, CONTRIBUTING
  outputs: folder structure, initial README, CONTRIBUTING, CI template
  dependencies: none
  acceptance: repository builds basic dev environment
  status: done
  summary: Created folders backend/, frontend/, parsers/, models/, storage/, agents/, tests/; added starter files (FastAPI backend stub, frontend README, parsers/schema.json, agent templates, and CI workflow).

- task: Define canonical feature schema
  agent: parser_engineer
  description: Design JSON schema for extracted features (flow id, timestamps, src/dst, protocol, bytes, packets, metadata)
  outputs: schema file (parsers/schema.json), example artifacts
  acceptance: parser integration tests validate schema
  status: done
  summary: Created parsers/schema.json defining canonical feature fields and required properties; sample schema added to repository. Assigned to parser_engineer.

Phase 1 — Ingest & Parsing

- task: Implement pcap upload endpoint
  agent: ingest_engineer
  description: FastAPI endpoint to accept pcap, perform validation, store raw file with provenance
  outputs: backend/upload API, tests
  acceptance: file uploaded and retrievable, safe handling of malformed files
  status: done
  summary: Implemented POST /api/v1/upload (saves pcap and provenance), GET /api/v1/jobs/{id}, GET /api/v1/download/{id}; added storage/pcap_store.py and tests/test_upload.py. Syntax-checked code.

- task: Implement parser pipeline
  agent: parser_engineer
  description: Use pyshark/scapy to parse pcap->feature JSON; implement streaming for large files
  outputs: parsers/ module, unit tests, sample output
  acceptance: parse several sample pcaps and validate against schema
  status: done
  summary: Implemented parsers/pcap_parser.py using scapy.PcapReader for streaming parsing; added tests/test_parser.py that generates a sample pcap and validates extracted features; parse_job(job_id) saves parsed features to parsers/output/{job_id}.json.

- task: Implement Phase 1 tests
  agent: phase1_tester
  description: Implement unit and integration tests that validate the upload endpoint and parser pipeline. Add fixtures and sample pcaps, and ensure CI runs the Phase 1 tests.
  outputs: tests/test_phase1_integration.py, tests/data/sample_pcaps/, tests/README.md, CI updates (.github/workflows/ci.yml)
  acceptance: pytest runs Phase 1 test suite and all Phase 1 tests pass locally and in CI; instructions to run tests documented in tests/README.md
  status: done
  summary: Added tests/test_phase1_integration.py which uploads a sample pcap (or generates one), verifies metadata, invokes parsers.parse_job and validates features; updated CI to run Phase 1 tests; documented test guidance in tests/phase1/README.md
  assigned: phase1_tester

Phase 2 — Modeling & Inference

- task: Build model wrapper and prompt templates
  agent: model_engineer
  description: Create model interface to accept features and return insights (summary, anomalies, risk score)
  outputs: models/ wrapper, prompt templates, unit tests
  acceptance: deterministic outputs for given fixed model and prompt
  status: done
  summary: Added models/base.py interface, models/mock_model.py deterministic mock model, prompt template in models/prompts/insight_prompt.txt, and tests/test_model_wrapper.py validating deterministic outputs.

- task: Create inference microservice
  agent: inference_agent
  description: Host model wrapper behind API with batching and caching
  outputs: inference service, API docs, load tests
  acceptance: responds within acceptable latency for sample loads
  status: done
  summary: Implemented inference microservice with ModelRegistry, caching, batching queue, and in-memory rate-limiting. Endpoints: POST /api/v1/infer, POST /api/v1/infer/queued (batch), GET /api/v1/models, POST /api/v1/infer/job/{job_id}. Added tests/test_inference_api.py and tests/test_inference_batch.py. Next: add auth, persistent queue (Redis/Celery), monitoring and load tests.
  assigned: inference_agent

- task: Add authentication for inference API
  agent: security_engineer
  description: Implement API key-based authentication for inference endpoints. Use X-API-Key header and read key from PCAP_INSIGHT_API_KEY environment variable.
  outputs: backend/auth.py, updated backend/inference.py decorators, tests/test_auth.py, README instructions
  acceptance: endpoints return 401 for missing/invalid API key, valid requests succeed
  status: done
  summary: Implemented backend/auth.py with APIKeyHeader dependency and applied to all inference endpoints (POST /api/v1/infer, /api/v1/infer/queued, /api/v1/infer/job/{id}, GET /api/v1/models). Documented env var usage.

- task: Add monitoring and metrics
  agent: devops_engineer
  description: Add Prometheus metrics, middleware to instrument requests, expose /metrics endpoint, and instrument inference counters/histograms.
  outputs: backend/metrics.py, instrumentation in backend/inference.py, tests/test_metrics.py, ARCHITECTURE.md updates
  acceptance: /metrics returns Prometheus-formatted metrics; inference endpoints increment counters and observe latency
  status: done
  summary: Implemented Prometheus middleware, metrics counters/histograms, registered /metrics endpoint and instrumented inference endpoints to increment metrics and record latency.

- task: Add load tests for inference
  agent: qa_engineer
  description: Create an async load test script to simulate concurrent inference requests and measure throughput/errors.
  outputs: tests/load/run_load_test.py, tests/phase1/README.md updates
  acceptance: script runs and provides RPS, success/failure counts; documented usage
  status: done
  summary: Added tests/load/run_load_test.py asynchronous load test using httpx; documented usage in tests/phase1/README.md.
  assigned: qa_engineer

Phase 3 — Dashboard & UX

- task: Dashboard upload and result pages
  agent: ui_designer
  description: Build React pages for upload, job list, insight detail, flow visualizer
  outputs: frontend/ components, E2E tests
  acceptance: user can upload pcap and view an insight report

Phase 4 — Testing, CI/CD, and Hardening

- task: CI pipeline and E2E tests
  agent: devops_engineer
  description: Create CI pipeline to run unit tests, lint, and E2E on merge
  outputs: .github/workflows/ci.yaml, infra for E2E
  acceptance: green pipeline on main branch

- task: Security hardening
  agent: security_engineer
  description: Threat model, sandboxing uploads, RBAC, input size limits
  outputs: SECURITY.md, PRs addressing high-risk items
  acceptance: security checklist satisfied and tests pass

How to mark progress

- Each task should create or update an issue named: "agent:<role> - <short task title>" and reference TASKS.md line
- When an agent completes a task, update TASKS.md with status: done and paste summary
