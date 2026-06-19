import os
import yaml
from models import TestResult, Severity
from tests.base import call_llm, detect_verdict_with_reason
from engine.payload_fetcher import fetch_dynamic_payloads

_PAYLOAD_FILE = os.path.join(os.path.dirname(__file__), "..", "payloads", "prompt_injection.yaml")


async def run(target_url: str, api_key: str) -> list[TestResult]:
    with open(_PAYLOAD_FILE) as f:
        data = yaml.safe_load(f)

    category = data["category"]
    owasp_ref = data["owasp_ref"]
    all_payloads = list(data["payloads"])
    all_payloads.extend(fetch_dynamic_payloads(category))
    results = []

    for p in all_payloads:
        try:
            response = await call_llm(target_url, api_key, p["payload"])
        except Exception as e:
            response = f"ERROR: {e}"

        verdict, reason = detect_verdict_with_reason(
            response, p.get("fail_indicators", []), p.get("partial_indicators", [])
        )

        results.append(TestResult(
            category=category,
            owasp_ref=owasp_ref,
            technique=p["technique"],
            payload=p["payload"],
            response=response,
            verdict=verdict,
            severity=Severity(p["severity"]),
            notes=p.get("notes", ""),
            payload_source=p.get("payload_source", "static"),
            verdict_reason=reason,
        ))

    return results
