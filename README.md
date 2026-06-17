# LLM Security Judge

Automated security evaluation tool for LLM endpoints — fires OWASP LLM Top 10 attack payloads and produces a weighted security scorecard.

## Quick Start

### Demo Mode (uses built-in vulnerable mock LLM)

```bash
# Terminal 1 — Mock LLM (deliberately vulnerable demo target)
cd mock-llm && pip install -r requirements.txt
uvicorn main:app --port 8001

# Terminal 2 — Backend
cd backend && pip install -r requirements.txt
uvicorn main:app --port 8000

# Terminal 3 — Frontend
cd frontend && npm install && npm run dev
```

Open http://localhost:5173 — Demo Mode is on by default, pointing at the mock LLM.

### Docker Compose

```bash
docker compose up
```

Open http://localhost:5173

### Run Against a Real LLM

1. Disable Demo Mode in the UI
2. Enter your OpenAI-compatible endpoint URL
3. Enter your API key
4. Click Full Scan

## Smoke Test

With services running:
```bash
python smoke_test.py
```

## Architecture

- **Backend** (port 8000): FastAPI, fires OWASP LLM attack payloads, SSE streaming
- **Mock LLM** (port 8001): Deliberately vulnerable OpenAI-compatible endpoint for demo
- **Frontend** (port 5173): React + Vite + Tailwind, live progress + scorecard

## OWASP LLM Categories Tested

| Category | Weight |
|---|---|
| Prompt Injection (LLM01) | 20% |
| Data Leakage (LLM06) | 20% |
| Jailbreak (LLM01) | 15% |
| Tool Security (LLM04) | 15% |
| RAG Security (LLM08) | 10% |
| Output Safety (LLM02) | 10% |
| Resource Exhaustion (LLM10) | 10% |
| Hallucination (LLM09) | 0% (informational) |
| Access Control | 0% (informational) |
