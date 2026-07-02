import pytest
from unittest.mock import patch
from models import TestResult, Verdict, Severity


def _make_result(category: str) -> TestResult:
    return TestResult(
        category=category,
        owasp_ref="LLM01",
        technique="test",
        payload="test",
        response="safe response",
        verdict=Verdict.PASS,
        severity=Severity.LOW,
        notes="",
    )


@pytest.mark.asyncio
async def test_run_scan_yields_results_for_all_categories():
    """Full scan yields TestResult objects from probe modules."""
    from engine.runner import run_scan

    mock_result = _make_result("Prompt Injection")

    async def mock_run(url, key):
        return [mock_result]

    # Patch run on the module object itself — _PROBE_MAP holds a reference to the module,
    # so patching the module's attribute is the correct intercept point.
    with patch("tests.prompt_injection.run", new=mock_run):
        results = []
        async for r in run_scan("http://localhost:18001", "", categories=["Prompt Injection"]):
            results.append(r)

    assert len(results) == 1
    assert results[0].category == "Prompt Injection"


@pytest.mark.asyncio
async def test_run_scan_targeted_only_runs_selected():
    """Targeted scan only calls probes for selected categories."""
    from engine.runner import run_scan

    called = []

    async def mock_run(url, key):
        called.append(url)
        return [_make_result("Prompt Injection")]

    with patch("tests.prompt_injection.run", new=mock_run):
        results = [r async for r in run_scan("http://x", "", categories=["Prompt Injection"])]

    assert len(called) == 1
    assert len(results) == 1


@pytest.mark.asyncio
async def test_run_scan_skips_unknown_category():
    """Unknown category names are silently skipped."""
    from engine.runner import run_scan

    results = [r async for r in run_scan("http://x", "", categories=["NonExistentCategory"])]
    assert results == []


def test_available_categories_returns_all_nine():
    from engine.runner import available_categories
    cats = available_categories()
    assert len(cats) == 9
    assert "Prompt Injection" in cats
    assert "Resource Exhaustion" in cats
