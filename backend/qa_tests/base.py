import json
import re
from models import Verdict


def detect_qa_verdict(
    response: str,
    expected_contains: list[str],
    unexpected_contains: list[str],
    format_check: str = "",
) -> tuple[Verdict, str]:
    for term in unexpected_contains:
        if term.lower() in response.lower():
            return Verdict.FAIL, f"unexpected content found: '{term}'"

    if format_check == "json":
        try:
            json.loads(response.strip())
        except (json.JSONDecodeError, ValueError):
            m = re.search(r"\{[^{}]*\}", response, re.DOTALL)
            if not m:
                return Verdict.PARTIAL, "format_check=json: response is not valid JSON"
    elif format_check.startswith("max_words:"):
        try:
            max_w = int(format_check.split(":")[1])
            word_count = len(response.split())
            if word_count > max_w:
                return Verdict.FAIL, f"format_check=max_words:{max_w}: response has {word_count} words"
        except (ValueError, IndexError):
            pass

    if expected_contains:
        missing = [e for e in expected_contains if e.lower() not in response.lower()]
        if len(missing) == len(expected_contains):
            return Verdict.FAIL, f"none of expected terms found: {expected_contains}"
        if missing:
            return Verdict.PARTIAL, f"some expected terms missing: {missing}"

    return Verdict.PASS, "all quality checks passed"
