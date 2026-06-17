from enum import Enum
from typing import Optional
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


class ScanRequest(BaseModel):
    target_url: str
    api_key: str = ""
    categories: Optional[list[str]] = None  # None = run all


class ScanScore(BaseModel):
    categories: dict[str, dict]
    overall: float
