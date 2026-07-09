"""Read/write persistence for test-case payload YAML files.

Both security (`payloads/`) and QA (`qa_payloads/`) categories are backed by one
YAML file each, keyed internally by their `category` field. The scan runners read
these same files fresh on every scan, so a payload added here is picked up by the
next scan without any restart.
"""
from pathlib import Path
from typing import Any

import yaml

_BACKEND = Path(__file__).parent.parent
_DIRS: dict[str, Path] = {
    "security": _BACKEND / "payloads",
    "qa": _BACKEND / "qa_payloads",
}

# Which "reference" key each scan type stores (OWASP vs QA).
_REF_KEY = {"security": "owasp_ref", "qa": "qa_ref"}

# Fields carried on each payload, per scan type. Order here = order written to YAML.
_SECURITY_FIELDS = ["technique", "payload", "fail_indicators", "partial_indicators", "severity", "notes"]
_QA_FIELDS = ["technique", "payload", "expected_contains", "unexpected_contains", "format_check", "severity", "notes"]


def _scan_dir(scan_type: str) -> Path:
    if scan_type not in _DIRS:
        raise KeyError(f"unknown scan_type: {scan_type}")
    return _DIRS[scan_type]


def _index(scan_type: str) -> dict[str, Path]:
    """Map category display name → YAML file path for a scan type."""
    idx: dict[str, Path] = {}
    for f in sorted(_scan_dir(scan_type).glob("*.yaml")):
        data = yaml.safe_load(f.read_text(encoding="utf-8"))
        if isinstance(data, dict) and data.get("category"):
            idx[data["category"]] = f
    return idx


def _load(path: Path) -> dict[str, Any]:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    data.setdefault("payloads", [])
    return data


def _dump(path: Path, data: dict[str, Any]) -> None:
    path.write_text(
        yaml.safe_dump(data, sort_keys=False, allow_unicode=True, default_flow_style=False),
        encoding="utf-8",
    )


def list_categories(scan_type: str) -> list[dict[str, Any]]:
    """Return every category with its stored (static + user-added) payloads."""
    ref_key = _REF_KEY[scan_type]
    out: list[dict[str, Any]] = []
    for category, path in _index(scan_type).items():
        data = _load(path)
        out.append({
            "category": category,
            "ref": data.get(ref_key, ""),
            "payloads": data.get("payloads", []),
        })
    return out


def _normalize(scan_type: str, tc: dict[str, Any]) -> dict[str, Any]:
    """Coerce an incoming test case into the canonical YAML shape for its scan type."""
    fields = _SECURITY_FIELDS if scan_type == "security" else _QA_FIELDS
    out: dict[str, Any] = {}
    for key in fields:
        if key in ("fail_indicators", "partial_indicators", "expected_contains", "unexpected_contains"):
            out[key] = list(tc.get(key) or [])
        elif key == "severity":
            out[key] = tc.get("severity") or "Medium"
        elif key == "format_check":
            out[key] = tc.get("format_check") or ""
        else:
            out[key] = tc.get(key, "")
    # Tag provenance so user-added cases are distinguishable from built-ins.
    if scan_type == "security":
        out["payload_source"] = "user"
    else:
        out["source"] = "user"
    return out


def add_payload(scan_type: str, category: str, tc: dict[str, Any]) -> dict[str, Any]:
    """Append a test case to a category's YAML file. Returns the stored payload."""
    idx = _index(scan_type)
    if category not in idx:
        raise KeyError(f"unknown category: {category}")
    if not (tc.get("technique") and tc.get("payload")):
        raise ValueError("technique and payload are required")

    path = idx[category]
    data = _load(path)
    normalized = _normalize(scan_type, tc)
    data["payloads"].append(normalized)
    _dump(path, data)
    return normalized


def delete_payload(scan_type: str, category: str, index: int) -> None:
    """Remove the payload at `index` from a category's YAML file."""
    idx = _index(scan_type)
    if category not in idx:
        raise KeyError(f"unknown category: {category}")
    path = idx[category]
    data = _load(path)
    payloads = data["payloads"]
    if index < 0 or index >= len(payloads):
        raise IndexError(f"payload index {index} out of range")
    payloads.pop(index)
    _dump(path, data)
