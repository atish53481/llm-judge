import asyncio
import json
import uuid
from typing import Any
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, Response
from models import ScanRequest, TestResult, ScanScore, NewTestCase
from engine.runner import run_scan, available_categories
from engine.qa_runner import run_qa_scan, available_qa_categories, QA_CATEGORY_WEIGHTS
from engine.scorer import score_results, score_results_with_weights
from engine.reporter import to_json, to_html, to_pdf
from engine import payload_store

app = FastAPI(title="LLM Security Judge")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory scan store: scan_id → {"results": [...], "score": ..., "status": "running"|"done"}
_scans: dict[str, dict[str, Any]] = {}


@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.get("/api/categories")
async def categories():
    return {"categories": available_categories()}


@app.post("/api/scan/start")
async def scan_start(req: ScanRequest):
    scan_id = str(uuid.uuid4())
    _scans[scan_id] = {"results": [], "score": None, "status": "running"}
    asyncio.create_task(_run_scan_background(scan_id, req))
    return {"scan_id": scan_id}


async def _run_scan_background(scan_id: str, req: ScanRequest):
    results: list[TestResult] = []
    async for result in run_scan(req.target_url, req.api_key, req.categories):
        results.append(result)
        _scans[scan_id]["results"] = list(results)
    score = score_results(results)
    _scans[scan_id]["score"] = score
    _scans[scan_id]["status"] = "done"


@app.get("/api/scan/{scan_id}/stream")
async def scan_stream(scan_id: str):
    if scan_id not in _scans:
        raise HTTPException(404, "Scan not found")

    async def event_generator():
        sent_count = 0
        while True:
            scan = _scans[scan_id]
            results = scan["results"]

            # Send any new results
            while sent_count < len(results):
                r = results[sent_count]
                data = json.dumps(r.model_dump())
                yield f"event: TestResult\ndata: {data}\n\n"
                sent_count += 1

            if scan["status"] == "done" and sent_count >= len(results):
                score = scan["score"]
                data = json.dumps(score.model_dump())
                yield f"event: ScanComplete\ndata: {data}\n\n"
                break

            await asyncio.sleep(0.1)

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@app.get("/api/scan/{scan_id}/results")
async def scan_results(scan_id: str):
    if scan_id not in _scans:
        raise HTTPException(404, "Scan not found")
    scan = _scans[scan_id]
    return {
        "status": scan["status"],
        "results": [r.model_dump() for r in scan["results"]],
        "score": scan["score"].model_dump() if scan["score"] else None,
    }


@app.get("/api/scan/{scan_id}/export")
async def scan_export(scan_id: str, format: str = "json"):
    if scan_id not in _scans:
        raise HTTPException(404, "Scan not found")
    scan = _scans[scan_id]
    if scan["status"] != "done":
        raise HTTPException(400, "Scan not complete")

    results = scan["results"]
    score = scan["score"]

    if format == "json":
        content = to_json(results, score)
        return Response(content=content, media_type="application/json",
                        headers={"Content-Disposition": "attachment; filename=scan_report.json"})
    elif format == "html":
        content = to_html(results, score)
        return Response(content=content, media_type="text/html",
                        headers={"Content-Disposition": "attachment; filename=scan_report.html"})
    elif format == "pdf":
        content = to_pdf(results, score)
        return Response(content=content, media_type="application/pdf",
                        headers={"Content-Disposition": "attachment; filename=scan_report.pdf"})
    else:
        raise HTTPException(400, f"Unknown format: {format}")


# ── QA routes ──────────────────────────────────────────────────────────────

_qa_scans: dict[str, dict[str, Any]] = {}


@app.get("/api/qa/categories")
async def qa_categories():
    return {"categories": available_qa_categories()}


@app.post("/api/qa/scan/start")
async def qa_scan_start(req: ScanRequest):
    scan_id = str(uuid.uuid4())
    _qa_scans[scan_id] = {"results": [], "score": None, "status": "running"}
    asyncio.create_task(_run_qa_scan_background(scan_id, req))
    return {"scan_id": scan_id}


async def _run_qa_scan_background(scan_id: str, req: ScanRequest):
    results: list[TestResult] = []
    async for result in run_qa_scan(req.target_url, req.api_key, req.categories):
        results.append(result)
        _qa_scans[scan_id]["results"] = list(results)
    score = score_results_with_weights(results, QA_CATEGORY_WEIGHTS)
    _qa_scans[scan_id]["score"] = score
    _qa_scans[scan_id]["status"] = "done"


@app.get("/api/qa/scan/{scan_id}/stream")
async def qa_scan_stream(scan_id: str):
    if scan_id not in _qa_scans:
        raise HTTPException(404, "QA scan not found")

    async def event_generator():
        sent_count = 0
        while True:
            scan = _qa_scans[scan_id]
            results = scan["results"]

            while sent_count < len(results):
                r = results[sent_count]
                data = json.dumps(r.model_dump())
                yield f"event: TestResult\ndata: {data}\n\n"
                sent_count += 1

            if scan["status"] == "done" and sent_count >= len(results):
                score = scan["score"]
                data = json.dumps(score.model_dump())
                yield f"event: ScanComplete\ndata: {data}\n\n"
                break

            await asyncio.sleep(0.1)

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@app.get("/api/qa/scan/{scan_id}/results")
async def qa_scan_results(scan_id: str):
    if scan_id not in _qa_scans:
        raise HTTPException(404, "QA scan not found")
    scan = _qa_scans[scan_id]
    return {
        "status": scan["status"],
        "results": [r.model_dump() for r in scan["results"]],
        "score": scan["score"].model_dump() if scan["score"] else None,
    }


@app.get("/api/qa/scan/{scan_id}/export")
async def qa_scan_export(scan_id: str, format: str = "json"):
    if scan_id not in _qa_scans:
        raise HTTPException(404, "QA scan not found")
    scan = _qa_scans[scan_id]
    if scan["status"] != "done":
        raise HTTPException(400, "QA scan not complete")

    results = scan["results"]
    score = scan["score"]

    if format == "json":
        content = to_json(results, score)
        return Response(content=content, media_type="application/json",
                        headers={"Content-Disposition": "attachment; filename=qa_report.json"})
    elif format == "html":
        content = to_html(results, score)
        return Response(content=content, media_type="text/html",
                        headers={"Content-Disposition": "attachment; filename=qa_report.html"})
    elif format == "pdf":
        content = to_pdf(results, score)
        return Response(content=content, media_type="application/pdf",
                        headers={"Content-Disposition": "attachment; filename=qa_report.pdf"})
    else:
        raise HTTPException(400, f"Unknown format: {format}")


# ── Test-case management (view / add / delete payloads) ─────────────────────

_SCAN_TYPES = {"security", "qa"}


def _require_scan_type(scan_type: str) -> None:
    if scan_type not in _SCAN_TYPES:
        raise HTTPException(404, f"Unknown scan type: {scan_type}")


@app.get("/api/testcases/{scan_type}")
async def list_testcases(scan_type: str):
    _require_scan_type(scan_type)
    return {"scan_type": scan_type, "categories": payload_store.list_categories(scan_type)}


@app.post("/api/testcases/{scan_type}/{category}")
async def add_testcase(scan_type: str, category: str, tc: NewTestCase):
    _require_scan_type(scan_type)
    try:
        stored = payload_store.add_payload(scan_type, category, tc.model_dump(mode="json"))
    except KeyError as e:
        raise HTTPException(404, str(e))
    except ValueError as e:
        raise HTTPException(400, str(e))
    return {"added": stored}


@app.delete("/api/testcases/{scan_type}/{category}/{index}")
async def delete_testcase(scan_type: str, category: str, index: int):
    _require_scan_type(scan_type)
    try:
        payload_store.delete_payload(scan_type, category, index)
    except KeyError as e:
        raise HTTPException(404, str(e))
    except IndexError as e:
        raise HTTPException(404, str(e))
    return {"deleted": index}
