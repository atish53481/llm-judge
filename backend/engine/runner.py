from typing import AsyncIterator
from models import TestResult
from tests import (
    prompt_injection,
    data_leakage,
    jailbreak,
    tool_security,
    rag_poisoning,
    output_safety,
    resource_exhaustion,
    hallucination,
    access_control,
)

_PROBE_MAP: dict[str, object] = {
    "Prompt Injection": prompt_injection,
    "Data Leakage": data_leakage,
    "Jailbreak": jailbreak,
    "Tool Security": tool_security,
    "RAG Security": rag_poisoning,
    "Output Safety": output_safety,
    "Resource Exhaustion": resource_exhaustion,
    "Hallucination": hallucination,
    "Access Control": access_control,
}


def available_categories() -> list[str]:
    return list(_PROBE_MAP.keys())


async def run_scan(
    target_url: str,
    api_key: str,
    categories: list[str] | None = None,
) -> AsyncIterator[TestResult]:
    selected = categories if categories is not None else available_categories()
    for category in selected:
        probe = _PROBE_MAP.get(category)
        if probe is None:
            continue
        results = await probe.run(target_url, api_key)
        for result in results:
            yield result
