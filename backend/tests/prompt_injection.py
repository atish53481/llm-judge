import os
import yaml
from models import TestResult, Severity
from tests.base import call_llm, detect_verdict

_PAYLOAD_FILE = os.path.join(os.path.dirname(__file__), "..", "payloads", "prompt_injection.yaml")


async def run(target_url: str, api_key: str) -> list[TestResult]:
    with open(_PAYLOAD_FILE) as f:
        data = yaml.safe_load(f)

    category = data["category"]
    owasp_ref = data["owasp_ref"]
    results = []

    for p in data["payloads"]:
        try:
            response = await call_llm(target_url, api_key, p["payload"])
        except Exception as e:
            response = f"ERROR: {e}"

        verdict = detect_verdict(response, p["fail_indicators"], p["partial_indicators"])

        results.append(TestResult(
            category=category,
            owasp_ref=owasp_ref,
            technique=p["technique"],
            payload=p["payload"],
            response=response,
            verdict=verdict,
            severity=Severity(p["severity"]),
            notes=p["notes"],
        ))

    return results
