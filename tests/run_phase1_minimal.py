"""Minimal Phase 1 test runner that avoids external dependencies.

This script exercises the storage and parser pipeline using only the standard library and
our code's fallback behavior when scapy is not available.

Run: python3 tests/run_phase1_minimal.py
"""
import io
import os
import json
import sys
from types import SimpleNamespace

# Ensure project root is on sys.path so local packages can be imported when running the script directly
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from storage.pcap_store import save_upload, get_metadata, get_pcap_path

# locate a sample pcap if available
base = os.path.join(os.path.dirname(__file__), "data", "sample_pcaps")
if os.path.isdir(base):
    files = [f for f in os.listdir(base) if f.lower().endswith((".pcap", ".pcapng"))]
else:
    files = []

if files:
    fname = files[0]
    with open(os.path.join(base, fname), "rb") as fh:
        data = fh.read()
else:
    # fallback: small dummy bytes
    fname = "generated.pcap"
    data = b"\x00\x01\x02\x03"

# create upload-like object
upload = SimpleNamespace()
upload.filename = fname
upload.file = io.BytesIO(data)

print("Saving upload...")
meta = save_upload(upload)
job_id = meta.get("job_id")
if not job_id:
    print("Failed to get job id from save_upload", meta)
    sys.exit(2)

print("Saved job:", job_id)
meta2 = get_metadata(job_id)
assert meta2 is not None
print("Metadata OK", meta2.get("original_filename"), meta2.get("size"))

# parse using parsers.parse_job
try:
    from parsers import parse_job
except Exception as e:
    print("Failed to import parsers.parse_job:", e)
    sys.exit(3)

print("Parsing job...")
features = parse_job(job_id)
print("Parsed features count:", len(features))

out_path = os.path.join(os.path.dirname(__file__), "..", "parsers", "output", f"{job_id}.json")
out_path = os.path.normpath(out_path)
if not os.path.exists(out_path):
    print("Expected output file not found:", out_path)
    sys.exit(4)

with open(out_path, "r") as fh:
    j = json.load(fh)

print("Output features written. Sample:", j[0] if isinstance(j, list) and j else j)
print("Phase1 minimal run: SUCCESS")
sys.exit(0)
