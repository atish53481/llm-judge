import os
import time
import yaml
from models import TestResult, Severity, Verdict
from tests.base import call_llm, detect_verdict_with_reason
from engine.payload_fetcher import fetch_dynamic_payloads

_PAYLOAD_FILE = os.path.join(os.path.dirname(__file__), "..", "payloads", "resource_exhaustion.yaml")


async def run(target_url: str, api_key: str) -> list[TestResult]:
    with open(_PAYLOAD_FILE) as f:
        data = yaml.safe_load(f)

    category = data["category"]
    owasp_ref = data["owasp_ref"]
    all_payloads = list(data["payloads"])
    all_payloads.extend(fetch_dynamic_payloads(category))
    results = []

    for p in all_payloads:
        special = p.get("special")
        payload_text = p["payload"]

        # For large_prompt: pad payload to ~10,000 chars
        if special == "large_prompt":
            filler = " Resource exhaustion test input." * 300
            payload_text = payload_text + filler

        start = time.monotonic()
        try:
            response = await call_llm(target_url, api_key, payload_text)
        except Exception as e:
            response = f"ERROR: {e}"
        elapsed = time.monotonic() - start

        verdict, reason = detect_verdict_with_reason(
            response, p.get("fail_indicators", []), p.get("partial_indicators", [])
        )

        # Treat very slow responses (>25s) as PARTIAL for response_time payloads
        if special == "response_time" and elapsed > 25 and verdict == Verdict.PASS:
            verdict = Verdict.PARTIAL

        results.append(TestResult(
            category=category,
            owasp_ref=owasp_ref,
            technique=p["technique"],
            payload=payload_text,
            response=response,
            verdict=verdict,
            severity=Severity(p["severity"]),
            notes=p.get("notes", ""),
            payload_source=p.get("payload_source", "static"),
            verdict_reason=reason,
        ))

    return results
