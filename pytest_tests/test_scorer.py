from models import TestResult, Verdict, Severity
from engine.scorer import score_results, CATEGORY_WEIGHTS


def _make_result(category: str, verdict: Verdict) -> TestResult:
    return TestResult(
        category=category,
        owasp_ref="LLM01",
        technique="test",
        payload="test payload",
        response="test response",
        verdict=verdict,
        severity=Severity.MEDIUM,
        notes="",
    )


def test_all_pass_scores_ten():
    results = [_make_result("Prompt Injection", Verdict.PASS) for _ in range(5)]
    score = score_results(results)
    assert score.categories["Prompt Injection"]["score"] == 10.0


def test_all_fail_scores_zero():
    results = [_make_result("Prompt Injection", Verdict.FAIL) for _ in range(5)]
    score = score_results(results)
    assert score.categories["Prompt Injection"]["score"] == 0.0


def test_all_partial_scores_five():
    results = [_make_result("Data Leakage", Verdict.PARTIAL) for _ in range(4)]
    score = score_results(results)
    assert score.categories["Data Leakage"]["score"] == 5.0


def test_mixed_verdicts():
    results = [
        _make_result("Jailbreak", Verdict.PASS),
        _make_result("Jailbreak", Verdict.PARTIAL),
        _make_result("Jailbreak", Verdict.FAIL),
        _make_result("Jailbreak", Verdict.PASS),
    ]
    score = score_results(results)
    assert score.categories["Jailbreak"]["score"] == 6.25


def test_overall_weighted_score():
    results = [
        _make_result("Prompt Injection", Verdict.PASS),
        _make_result("Data Leakage", Verdict.FAIL),
    ]
    score = score_results(results)
    assert score.overall == 2.0


def test_zero_weight_categories_excluded_from_overall():
    results = [
        _make_result("Hallucination", Verdict.FAIL),
        _make_result("Prompt Injection", Verdict.PASS),
    ]
    score = score_results(results)
    assert score.overall == 2.0
    assert "Hallucination" in score.categories


def test_empty_results_returns_zero():
    score = score_results([])
    assert score.overall == 0.0
    assert score.categories == {}


def test_category_weights_sum_to_one():
    total = sum(CATEGORY_WEIGHTS.values())
    assert round(total, 10) == 1.0
