"""Simple asynchronous load test for inference queued endpoint.

Usage: python3 tests/load/run_load_test.py
Configure PCAP_INSIGHT_URL to point at the running server (default http://localhost:8000)
"""
import os
import asyncio
import time
import httpx

URL = os.environ.get("PCAP_INSIGHT_URL", "http://localhost:8000/api/v1/infer/queued")
CONCURRENCY = int(os.environ.get("LOAD_CONCURRENCY", "20"))
TOTAL = int(os.environ.get("LOAD_TOTAL", "200"))

FEATURE_PAYLOAD = {"features": [{"flow_id": "f1", "bytes": 100, "packets": 1, "protocol": "TCP", "src_ip": "1.1.1.1", "dst_ip": "2.2.2.2"}]}

semaphore = asyncio.Semaphore(CONCURRENCY)

async def do_request(client, i):
    async with semaphore:
        try:
            resp = await client.post(URL, json=FEATURE_PAYLOAD, timeout=30.0)
            return resp.status_code
        except Exception as e:
            return None

async def main():
    start = time.time()
    async with httpx.AsyncClient() as client:
        tasks = [asyncio.create_task(do_request(client, i)) for i in range(TOTAL)]
        results = await asyncio.gather(*tasks)
    duration = time.time() - start
    successes = sum(1 for r in results if r and 200 <= r < 300)
    failures = len(results) - successes
    print(f"Total: {TOTAL}, Successes: {successes}, Failures: {failures}, Duration: {duration:.2f}s, RPS: {TOTAL/duration:.2f}")

if __name__ == '__main__':
    asyncio.run(main())
