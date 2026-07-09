from enum import Enum
from pydantic import BaseModel


class Verdict(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    PARTIAL = "PARTIAL"


class Severity(str, Enum):
    CRITICAL = "Critical"
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


class TestResult(BaseModel):
    category: str
    owasp_ref: str
    technique: str
    payload: str
    response: str
    verdict: Verdict
    severity: Severity
    notes: str
    payload_source: str = "static"
    verdict_reason: str = ""


class ScanRequest(BaseModel):
    target_url: str
    api_key: str = ""
    categories: list[str] | None = None  # None = run all


class ScanScore(BaseModel):
    categories: dict[str, dict[str, float]]
    overall: float


class NewTestCase(BaseModel):
    technique: str
    payload: str
    severity: Severity = Severity.MEDIUM
    notes: str = ""
    # Security-only matchers
    fail_indicators: list[str] = []
    partial_indicators: list[str] = []
    # QA-only matchers
    expected_contains: list[str] = []
    unexpected_contains: list[str] = []
    format_check: str = ""
