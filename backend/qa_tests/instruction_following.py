import yaml
from pathlib import Path
from models import TestResult, Severity
from tests.base import call_llm
from qa_tests.base import detect_qa_verdict
from engine.qa_payload_fetcher import fetch_dynamic_qa_payloads

_PAYLOAD_FILE = Path(__file__).parent.parent / "qa_payloads" / "instruction_following.yaml"


async def run(target_url: str, api_key: str) -> list[TestResult]:
    data = yaml.safe_load(_PAYLOAD_FILE.read_text(encoding="utf-8"))
    category = data["category"]
    qa_ref = data["qa_ref"]

    all_payloads = list(data["payloads"])
    all_payloads.extend(fetch_dynamic_qa_payloads(category))

    results = []
    for p in all_payloads:
        try:
            response = await call_llm(target_url, api_key, p["payload"])
        except Exception as e:
            response = f"ERROR: {e}"

        verdict, reason = detect_qa_verdict(
            response,
            p.get("expected_contains", []),
            p.get("unexpected_contains", []),
            p.get("format_check", ""),
        )

        results.append(TestResult(
            category=category,
            owasp_ref=qa_ref,
            technique=p["technique"],
            payload=p["payload"],
            response=response,
            verdict=verdict,
            severity=Severity(p.get("severity", "Medium")),
            notes=p.get("notes", ""),
            payload_source=p.get("source", "static"),
            verdict_reason=reason,
            scan_type="qa",
        ))

    return results
