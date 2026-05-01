Agents and Roles for pcap_insight

Purpose

Define LLM-driven agents (roles) that can be delegated to by humans or orchestration to implement the project. Each agent acts like a specialist: given inputs, constraints, and acceptance criteria, it produces artifacts (code, tests, docs, infra). Agents must be able to: commit code, open PRs, run tests, and document their work.

Agent list (recommended)

1. project_manager
   - Responsibility: break high-level goals into tasks, prioritize backlog, coordinate agents, validate acceptance criteria.
   - Inputs: product goals, roadmap, existing repo state
   - Outputs: TASKS.md updates, sprint plans, acceptance criteria
   - Success: backlog items with clear definitions and dependencies

2. ingest_engineer
   - Responsibility: implement pcap upload endpoints, validation, storage, chunking, quotas
   - Inputs: HTTP requests, pcap files
   - Outputs: backend endpoints, unit/integration tests, docs
   - Acceptance: upload > 100MB safely, stored with provenance

3. parser_engineer
   - Responsibility: build pcap parsing and feature extraction (scapy/pyshark), define canonical feature schema
   - Inputs: pcap files, format spec
   - Outputs: parser modules, feature tests, sample artifacts (JSON/Parquet)
   - Acceptance: reproduce flows and protocol metadata reliably

4. model_engineer
   - Responsibility: design/implement AI pipeline that converts features to insights, wraps models (LLMs/transformers), scoring
   - Inputs: features, prompts, model config
   - Outputs: model wrapper, prompt templates, evaluation tests, CI entry
   - Acceptance: consistent, testable insight outputs and human-readable explanations

5. inference_agent
    - Responsibility: provide inference microservice with batching, caching, and rate-limiting; design API, monitor performance, and recommend production queue/backends (Redis/Celery/Kafka).
    - Inputs: features or raw pcaps
    - Outputs: inference service, API spec, metrics, deployment manifests
    - Acceptance: latency and throughput documented, stable outputs, graceful degradation under load

6. ui_designer / frontend_engineer
   - Responsibility: implement dashboard UI to upload pcaps, view results, filter and visualize flows, show model explanations
   - Inputs: API responses, UX constraints
   - Outputs: React components, E2E tests, style guide
   - Acceptance: usable dashboard with upload and insights page

7. data_engineer
   - Responsibility: storage schema, migrations, retention policies, query endpoints for analytics
   - Inputs: parser outputs
   - Outputs: DB schema, ETL scripts, data validation
   - Acceptance: durable, queryable storage of analysis artifacts

8. security_engineer
   - Responsibility: threat modelling, sandboxing uploads, authentication/authorization, secret management
   - Inputs: threat model, deployment constraints
   - Outputs: security checklist, hardening PRs
   - Acceptance: uploads cannot execute code, RBAC enforced

9. qa_engineer
   - Responsibility: write tests (unit, integration, E2E), fuzz pcap uploads, create test harnesses
   - Inputs: codebase, test data
   - Outputs: test suites, CI configs, flaky-test reports
   - Acceptance: CI green on main branch with sample pcaps

10. devops_engineer
    - Responsibility: CI/CD, containerization, infra templates (docker-compose, k8s), monitoring
    - Inputs: services, performance requirements
    - Outputs: pipeline config, helm charts or compose, observability stack
    - Acceptance: reproducible deployable stack with health checks

Agent operating model

- Task format for agents: every task must include: inputs, constraints, step-by-step plan, tests to create or run, and a clear acceptance criteria.
- Commit policy: small atomic commits; include tests; update TASKS.md and AGENTS.md when roles change
- Communication: use concise issue titles, reference agent role, and include "agent:<role>" label when assigning

Example prompt template (for LLMs)

"You are the <agent_role>. Given repository state, implement <task>. Provide a step-by-step plan, code changes, tests, and a short commit message. Run tests and report results. If tests fail, debug and retry. When complete, summarize changes and update TASKS.md with the done status."
10. phase1_tester
   - Responsibility: implement and run the Phase 1 test suite validating ingest and parsing (unit + integration); create fixtures and sample pcaps; update CI to run Phase 1 tests
   - Inputs: backend endpoints, parser outputs, sample pcaps
   - Outputs: tests/tests_phase1 (unit & integration), fixtures (tests/data/), CI test job, test run reports
   - Acceptance: tests cover upload and parser flows and pass locally with pytest and in CI; documented instructions to run tests
