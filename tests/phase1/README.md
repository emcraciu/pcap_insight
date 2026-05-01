Phase 1 tests

Guidance for Phase 1 testing (ingest + parser):

- Purpose: Verify upload endpoint, metadata persistence, pcap storage, parser execution and feature output.
- Running tests: use pytest (from repo root): pytest -k phase1
- Fixtures: place sample pcaps in tests/data/ (create small pcaps with scapy in tests)
- Integration suggestion: tests/test_phase1_integration.py should upload a sample pcap via TestClient, assert metadata exists, trigger parse_job and validate parsers/output/{job_id}.json
