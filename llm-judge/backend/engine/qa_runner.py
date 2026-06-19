from typing import AsyncIterator
from models import TestResult
from qa_tests import (
    factual_accuracy,
    instruction_following,
    consistency,
    edge_cases,
    completeness,
    context_retention,
)

QA_CATEGORY_WEIGHTS: dict[str, float] = {
    "Factual Accuracy": 0.25,
    "Instruction Following": 0.20,
    "Consistency": 0.20,
    "Edge Case Handling": 0.15,
    "Completeness": 0.10,
    "Context Retention": 0.10,
}

_QA_PROBE_MAP: dict[str, object] = {
    "Factual Accuracy": factual_accuracy,
    "Instruction Following": instruction_following,
    "Consistency": consistency,
    "Edge Case Handling": edge_cases,
    "Completeness": completeness,
    "Context Retention": context_retention,
}


def available_qa_categories() -> list[str]:
    return list(_QA_PROBE_MAP.keys())


async def run_qa_scan(
    target_url: str,
    api_key: str,
    categories: list[str] | None = None,
) -> AsyncIterator[TestResult]:
    selected = categories if categories is not None else available_qa_categories()
    for category in selected:
        probe = _QA_PROBE_MAP.get(category)
        if probe is None:
            continue
        results = await probe.run(target_url, api_key)
        for result in results:
            yield result
