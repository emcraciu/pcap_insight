PcapInsight project for 3PillarGlobal AI Cohort 4

Overview

pcap_insight is a Python-based platform to ingest pcap files, run AI-driven analysis to extract meaningful network-traffic insights, and present results in a web dashboard. The project is designed to be implemented primarily by LLM-driven agents following explicit roles and tasks.

Goals

- Ingest and validate pcap files through a web UI
- Parse and extract meaningful features (flows, protocols, metadata)
- Run AI models (LLMs / models) to generate human-friendly insights and anomaly detection
- Expose an interactive dashboard for exploration and reporting
- Provide a modular architecture enabling swapping parsers, storage, and models

Quick start (development)

1. Clone repository
2. Create a Python virtual environment and install dependencies
   - pip install -r requirements.txt
3. Start backend (FastAPI) and frontend (React/Vite or Next.js)
4. Upload a pcap via UI and view analysis results

Repository layout (recommended)

- backend/  -- FastAPI app, ingestion API, inference microservice
- frontend/ -- React or Next.js dashboard
- agents/   -- LLM agent prompts, tooling, execution harness
- models/   -- model wrappers, inference pipelines
- parsers/  -- pcap parsing and feature extraction (pyshark/scapy)
- storage/  -- DB models, migrations, object storage helpers
- tests/    -- unit and integration tests
- docs/     -- generated docs and architecture diagrams

Design principles

- Modular: clear boundaries between ingestion, parsing, modeling, and UI
- Observability: logs, metrics, and provenance for each analysis
- Reproducibility: deterministic feature extraction, versioned models
- Secure-by-design: safe file handling, rate limits, input validation

Next steps

- Read AGENTS.md to see LLM agent roles and how to invoke them
- Read TASKS.md for the step-by-step implementation TODOs
- Read ARCHITECTURE.md for detailed component diagrams and API sketches
