#!/usr/bin/env python3
"""Smoke test: verify backend health + scan start + categories API.
Run after starting services: python smoke_test.py
Requires: pip install httpx
"""
import sys
import httpx

BACKEND = "http://localhost:18000"
MOCK_LLM = "http://localhost:18001"


def check(label: str, ok: bool, detail: str = "") -> None:
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {label}" + (f": {detail}" if detail else ""))
    if not ok:
        sys.exit(1)


def main() -> None:
    print("=== LLM Security Judge Smoke Test ===\n")

    # 1. Mock LLM health
    r = httpx.get(f"{MOCK_LLM}/health", timeout=5)
    check("Mock LLM health", r.status_code == 200, r.text)

    # 2. Backend health
    r = httpx.get(f"{BACKEND}/api/health", timeout=5)
    check("Backend health", r.status_code == 200, r.text)

    # 3. Categories
    r = httpx.get(f"{BACKEND}/api/categories", timeout=5)
    check("Categories API", r.status_code == 200)
    cats = r.json()["categories"]
    check("Categories count == 9", len(cats) == 9, str(cats))

    # 4. Start scan (targeted — only 1 category for speed)
    r = httpx.post(f"{BACKEND}/api/scan/start", json={
        "target_url": MOCK_LLM,
        "api_key": "",
        "categories": ["Prompt Injection"],
    }, timeout=10)
    check("Scan start", r.status_code == 200)
    scan_id = r.json()["scan_id"]
    check("Scan ID returned", bool(scan_id), scan_id)

    # 5. Wait for scan to complete (poll results)
    import time
    for _ in range(30):
        r = httpx.get(f"{BACKEND}/api/scan/{scan_id}/results", timeout=5)
        if r.json().get("status") == "done":
            break
        time.sleep(1)
    check("Scan completed", r.json().get("status") == "done")

    # 6. Results non-empty
    results = r.json()["results"]
    check("Results non-empty", len(results) > 0, f"{len(results)} results")

    # 7. Score present
    score = r.json()["score"]
    check("Score present", score is not None)
    check("Overall score is float", isinstance(score["overall"], (int, float)))

    # 8. Export JSON
    r = httpx.get(f"{BACKEND}/api/scan/{scan_id}/export?format=json", timeout=10)
    check("Export JSON", r.status_code == 200)
    check("Export has results key", "results" in r.json())

    print("\n=== All checks passed ===")


if __name__ == "__main__":
    main()
