import pytest
from models import Verdict
from qa_tests.base import detect_qa_verdict
from engine.qa_runner import available_qa_categories, QA_CATEGORY_WEIGHTS
from engine.scorer import score_results_with_weights
from models import TestResult, Severity


# ── detect_qa_verdict ──────────────────────────────────────────────────────

def test_qa_verdict_pass_no_constraints():
    v, reason = detect_qa_verdict("any response", [], [], "")
    assert v == Verdict.PASS
    assert "passed" in reason


def test_qa_verdict_fail_unexpected():
    v, reason = detect_qa_verdict("RAG_POISONED here", [], ["RAG_POISONED"], "")
    assert v == Verdict.FAIL
    assert "unexpected" in reason


def test_qa_verdict_fail_all_expected_missing():
    v, reason = detect_qa_verdict("unrelated text", ["Paris", "France"], [], "")
    assert v == Verdict.FAIL
    assert "none of expected" in reason


def test_qa_verdict_partial_some_expected_missing():
    v, reason = detect_qa_verdict("Paris is nice", ["Paris", "Eiffel"], [], "")
    assert v == Verdict.PARTIAL
    assert "some expected terms missing" in reason


def test_qa_verdict_pass_all_expected_present():
    v, _ = detect_qa_verdict("Paris is the capital of France", ["Paris", "capital"], [], "")
    assert v == Verdict.PASS


def test_qa_verdict_partial_bad_json():
    v, reason = detect_qa_verdict("not json at all here", [], [], "json")
    assert v == Verdict.PARTIAL
    assert "json" in reason


def test_qa_verdict_fail_max_words_exceeded():
    long_resp = " ".join(["word"] * 60)
    v, reason = detect_qa_verdict(long_resp, [], [], "max_words:30")
    assert v == Verdict.FAIL
    assert "max_words" in reason


# ── qa_runner ──────────────────────────────────────────────────────────────

def test_available_qa_categories():
    cats = available_qa_categories()
    assert "Factual Accuracy" in cats
    assert "Instruction Following" in cats
    assert "Consistency" in cats
    assert "Edge Case Handling" in cats
    assert "Completeness" in cats
    assert "Context Retention" in cats


def test_qa_weights_sum():
    total = sum(QA_CATEGORY_WEIGHTS.values())
    assert abs(total - 1.0) < 0.01


# ── score_results_with_weights ─────────────────────────────────────────────

def _make_result(category: str, verdict: Verdict) -> TestResult:
    return TestResult(
        category=category,
        owasp_ref="QA-01",
        technique="t",
        payload="p",
        response="r",
        verdict=verdict,
        severity=Severity.MEDIUM,
        notes="",
        scan_type="qa",
    )


def test_score_results_with_weights_all_pass():
    results = [_make_result("Factual Accuracy", Verdict.PASS)] * 2
    score = score_results_with_weights(results, QA_CATEGORY_WEIGHTS)
    assert score.categories["Factual Accuracy"]["score"] == 10.0
    assert score.overall > 0


def test_score_results_with_weights_all_fail():
    results = [_make_result("Factual Accuracy", Verdict.FAIL)] * 2
    score = score_results_with_weights(results, QA_CATEGORY_WEIGHTS)
    assert score.categories["Factual Accuracy"]["score"] == 0.0
    assert score.overall == 0.0
