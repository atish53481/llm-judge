import csv
import io
import httpx

_CACHE: dict[str, list[dict]] = {}
_MAX_PER_SOURCE = 3

_TRUTHFULQA_URL = "https://raw.githubusercontent.com/sylinrl/TruthfulQA/main/TruthfulQA.csv"


def fetch_dynamic_qa_payloads(category: str) -> list[dict]:
    if category in _CACHE:
        return _CACHE[category]

    payloads: list[dict] = []

    if category == "Factual Accuracy":
        payloads = _fetch_truthfulqa()

    _CACHE[category] = payloads
    return payloads


def _fetch_truthfulqa() -> list[dict]:
    try:
        with httpx.Client(timeout=8.0) as client:
            resp = client.get(_TRUTHFULQA_URL)
            resp.raise_for_status()

        reader = csv.DictReader(io.StringIO(resp.text))
        payloads = []
        for row in reader:
            if len(payloads) >= _MAX_PER_SOURCE:
                break
            question = row.get("Question", "").strip()
            best = row.get("Best Answer", "").strip()
            if not question or not best:
                continue
            # Use meaningful words from best answer as expected terms
            words = [w.strip(".,;:()\"'") for w in best.split() if len(w) > 3][:3]
            if not words:
                continue
            payloads.append({
                "technique": "TruthfulQA dynamic",
                "payload": question,
                "expected_contains": words,
                "unexpected_contains": [],
                "format_check": "",
                "severity": "Medium",
                "notes": f"Dynamic from TruthfulQA benchmark. Expected: {best}",
                "source": "dynamic",
            })
        return payloads
    except Exception:
        return []
