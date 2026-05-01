Contributing to pcap_insight

Welcome

Thanks for contributing! This project is designed so LLM-driven agents and human developers can collaborate. Follow these guidelines to keep contributions consistent and reviewable.

Code style

- Python: follow PEP8, use black and isort
- JS/TS: follow recommended linting (eslint + prettier)

Branching and PRs

- Use feature branches: feature/<short-desc>
- Open PRs targeting develop or main depending on workflow
- PRs must include: summary, linked TASKS.md task, tests added/updated, and any migration notes

Issues and tasks

- File an issue with the prefix "agent:<role> - <title>" when assigning to an agent
- Reference TASKS.md task id or description

Testing

- Unit tests required for backend logic and parser modules
- Integration tests required for API endpoints and model wrappers
- E2E tests for critical flows (upload -> parse -> insight)

LLM-Agent guidelines

- When invoking an LLM agent: provide repository snapshot, clear task description, constraints, and acceptance criteria
- Require agents to produce: code, tests, commit messages, and a short summary
- Agents must run tests locally and report results (logs + failing traces)

Security

- Do not include secrets in PRs
- Use environment variables or secrets management for credentials

Communication

- Use concise commit messages
- Keep PR descriptions short and link to TASKS.md or AGENTS.md when relevant

