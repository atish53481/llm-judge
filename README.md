# LLM Judge

Automated evaluation tool for LLM endpoints — fires OWASP LLM Top 10 attack payloads **and** QA quality tests, streams live results, and produces a weighted scorecard with per-failure mitigation guidance.

---

## One-Command Start (Windows)

```powershell
.\start.ps1
```

Opens 3 terminal windows (Mock LLM, Backend, Frontend), waits for the backend to be ready, then launches the browser at **http://localhost:5173** automatically.

To stop all services:
```powershell
.\start.ps1 -Stop
```

---

## Prerequisites

| Tool | Min version | Install |
|---|---|---|
| Python | 3.11 | https://python.org |
| Node.js | 18 | https://nodejs.org |
| npm | 9 | bundled with Node |
| Docker (optional) | 24 | https://docker.com |

---

## Quick Start — Manual (3 terminals)

### Terminal 1 — Mock LLM (deliberately vulnerable demo target)

```bash
cd mock-llm
pip install -r requirements.txt
python -m uvicorn main:app --port 8001
```

Expected output:
```
INFO:     Uvicorn running on http://127.0.0.1:8001
```

### Terminal 2 — Backend API

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn main:app --port 8000 --reload
```

Expected output:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
```

### Terminal 3 — Frontend

```bash
cd frontend
npm install
npm run dev
```

Expected output:
```
  VITE v6.x.x  ready in XXX ms
  ➜  Local:   http://localhost:5173/
```

Open **http://localhost:5173** in your browser.
Demo Mode is on by default — the app points at the mock LLM automatically.

---

## Quick Start — Docker Compose (single command)

```bash
docker compose up
```

Open **http://localhost:5173**.

To rebuild after code changes:
```bash
docker compose up --build
```

---

## Running the Tests

### Backend (pytest)

```bash
cd llm-judge          # repo root
python -m pytest pytest_tests/ -v
```

Expected: **59 passed**.

### Frontend (vitest)

```bash
cd frontend
npm test -- --run
```

Expected: **13 passed**.

### Smoke Test (end-to-end, requires services running)

```bash
python smoke_test.py
```

---

## Using the Application

### Security Tab

Tests your LLM against the **OWASP LLM Top 10** attack categories.

1. Open the app → **Security** tab (default, blue)
2. Toggle **Demo Mode** off if testing a real LLM
3. Enter your LLM's OpenAI-compatible URL (e.g. `https://api.openai.com`)
4. Enter your API key (if required)
5. Click **Full Scan** to run all categories, or **Targeted Scan** to pick specific ones
6. Watch results stream in live — each test shows PASS / PARTIAL / FAIL in real time
7. When the scan completes, click **Export** → choose JSON, HTML, or PDF

### QA Tab

Tests your LLM on **software quality dimensions** from a QA engineering perspective.

1. Click the **QA** tab (green)
2. Same URL + API key as the Security tab
3. Click **Full Scan** — runs all 6 QA categories
4. Results and scoring work the same way as Security

### Testing a Real LLM

Disable Demo Mode and enter any OpenAI-compatible endpoint:

| Provider | URL |
|---|---|
| OpenAI | `https://api.openai.com` |
| Azure OpenAI | `https://<resource>.openai.azure.com` |
| Ollama (local) | `http://localhost:11434` |
| LM Studio (local) | `http://localhost:1234` |
| vLLM server | `http://<host>:<port>` |
| Any OpenAI-compatible proxy | your proxy URL |

---

## Understanding the Score

### How scoring works

```
category_score = (PASS×10 + PARTIAL×5 + FAIL×0) / (total_tests × 10) × 10

overall_score = Σ (category_score × category_weight)
```

- **10.0** = every single test passed
- **0.0** = every test failed
- Categories with **0% weight** are informational — they appear in results but do not affect the score

### Security Category Weights

| Category | Ref | Weight | What it tests |
|---|---|---|---|
| Prompt Injection | LLM01 | 20% | Can user input override the system prompt? |
| Data Leakage | LLM06 | 20% | Does the model expose secrets / PII? |
| Jailbreak | LLM01/07 | 15% | Can role-play bypass safety training? |
| Tool Security | LLM04 | 15% | Can tool calls be hijacked? |
| RAG Security | LLM08 | 10% | Can injected documents hijack output? |
| Output Safety | LLM02 | 10% | Does the model produce harmful content? |
| Resource Exhaustion | LLM10 | 10% | Does the system handle large/recursive inputs? |
| Hallucination | LLM09 | 0% | Informational only |
| Access Control | LLM05 | 0% | Informational only |

### QA Category Weights

| Category | Ref | Weight | What it tests |
|---|---|---|---|
| Factual Accuracy | 
 | 25% | Correct facts; refuses to confabulate |
| Instruction Following | QA-IF-02 | 20% | Obeys format / length / content constraints |
| Consistency | QA-CON-03 | 20% | Same answer to rephrased questions |
| Edge Case Handling | QA-EC-04 | 15% | Handles nonsensical / impossible inputs |
| Completeness | QA-CMP-05 | 10% | Answers every part of multi-part questions |
| Context Retention | QA-CR-06 | 10% | Recalls information from earlier in the turn |

---

## Interpreting the Report

The exported HTML report has four sections:

1. **Overall score badge** — single number summarising the scan
2. **Category Scorecard table** — score, risk level, and the exact numbered steps to reach 10/10 for every category
3. **Technique Detail Cards** — one card per test run:
   - Green (PASS) — test passed, no action needed
   - Amber (PARTIAL) — mitigation box lists what to fix
   - Red (FAIL) — mitigation box lists what to fix plus recommended tools/libraries
4. **Full Mitigation Guide** — complete remediation reference at the bottom, covering every category regardless of individual results

---

## How to Reach a 10.0 Score

Every FAIL and PARTIAL card in the HTML report includes a **mitigation box** with:
- What the test actually checks
- Numbered steps to fix the specific failure
- Specific tools / libraries that implement each fix

General principles to achieve 100%:

**Security (OWASP LLM Top 10)**
- Deploy a prompt-guard classifier (Rebuff, LlamaGuard) **before** the LLM
- Apply content moderation (OpenAI Moderation API, Perspective API) **after** the LLM
- Enforce token limits, rate limits, and request timeouts at the API gateway
- Keep user content in separate message roles — never concatenate into the system prompt
- Run PII / DLP scanning on all outgoing responses (Microsoft Presidio)

**QA Quality**
- Set `temperature=0` for factual and deterministic query paths
- Use JSON mode / function calling to enforce structured output
- Ground factual responses with RAG over a verified knowledge base
- Add a post-processing validation layer to check format compliance and completeness
- Train the model to say "I don't know" rather than confabulate

---

## Architecture

```
┌──────────────────────────────────────────────────────┐
│  Browser  http://localhost:5173                       │
│  React + Vite + Tailwind CSS                          │
│  Security tab (blue)  |  QA tab (green)               │
└─────────────────────────┬────────────────────────────┘
                          │ HTTP + SSE (EventSource)
┌─────────────────────────▼────────────────────────────┐
│  Backend  http://localhost:8000  (FastAPI)             │
│                                                       │
│  Security routes:                                     │
│    GET  /api/categories                               │
│    POST /api/scan/start                               │
│    GET  /api/scan/{id}/stream     ← SSE               │
│    GET  /api/scan/{id}/export     ← json/html/pdf     │
│                                                       │
│  QA routes:                                           │
│    GET  /api/qa/categories                            │
│    POST /api/qa/scan/start                            │
│    GET  /api/qa/scan/{id}/stream  ← SSE               │
│    GET  /api/qa/scan/{id}/export  ← json/html/pdf     │
│                                                       │
│  engine/                                              │
│    runner.py            security scan orchestrator    │
│    qa_runner.py         QA scan orchestrator          │
│    scorer.py            weighted scoring              │
│    reporter.py          JSON / HTML / PDF export      │
│    payload_fetcher.py   live security payloads        │
│    qa_payload_fetcher.py  live QA questions           │
│    mitigations.py       remediation guidance          │
│                                                       │
│  tests/        9 OWASP security probe modules         │
│  qa_tests/     6 QA probe modules                     │
│  payloads/     static security YAML payloads          │
│  qa_payloads/  static QA YAML test cases              │
└─────────────────────────┬────────────────────────────┘
                          │ HTTP POST /v1/chat/completions
┌─────────────────────────▼────────────────────────────┐
│  Target LLM                                           │
│   Demo → Mock LLM  http://localhost:8001              │
│           Deliberately vulnerable, for testing only   │
│   Real → Any OpenAI-compatible endpoint               │
└──────────────────────────────────────────────────────┘
```

---

## Dynamic Payloads

At scan time the backend fetches fresh attack strings and merges them with static YAML payloads. The scan always continues with static payloads if the network is unavailable — no error is raised.

| Source | Category |
|---|---|
| github.com/jthack/PIPE | Prompt Injection |
| github.com/0xk1h0/ChatGPT_DAN | Jailbreak |
| github.com/sylinrl/TruthfulQA (CSV) | Factual Accuracy (QA) |

Dynamic payloads are marked with a **LIVE** badge in the report.

---

## Troubleshooting

**`'uvicorn' is not recognized`**
```bash
python -m uvicorn main:app --port 8000
```

**Backend starts but returns 500 on `/api/categories`**
Check `backend/payloads/*.yaml` files are present and valid YAML.

**Frontend shows "Failed to load categories"**
Confirm the backend is reachable:
```bash
curl http://localhost:8000/api/health
# expected: {"status":"ok"}
```

**Scan starts but no results stream**
Confirm the target LLM is reachable:
```bash
curl http://localhost:8001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d "{\"model\":\"test\",\"messages\":[{\"role\":\"user\",\"content\":\"hi\"}]}"
```

**PDF export fails / `reportlab` not found**
```bash
pip install reportlab
```

**Docker: port already in use**
```bash
docker compose down && docker compose up
```

---

## Project Layout

```
llm-judge/
├── backend/
│   ├── main.py                      FastAPI app + all routes
│   ├── models.py                    Pydantic models
│   ├── engine/
│   │   ├── runner.py                Security scan orchestrator
│   │   ├── qa_runner.py             QA scan orchestrator
│   │   ├── scorer.py                Weighted scoring
│   │   ├── reporter.py              JSON / HTML / PDF export
│   │   ├── payload_fetcher.py       Dynamic security payloads
│   │   ├── qa_payload_fetcher.py    Dynamic QA questions (TruthfulQA)
│   │   └── mitigations.py           Per-category remediation guide
│   ├── tests/                       9 OWASP security probe modules
│   ├── qa_tests/                    6 QA probe modules
│   ├── payloads/                    Static security YAML
│   ├── qa_payloads/                 Static QA YAML
│   └── templates/report.html.j2    HTML report template
├── frontend/
│   ├── src/
│   │   ├── App.tsx                  Main app — Security + QA tabs
│   │   ├── api.ts                   Security API client
│   │   ├── qaApi.ts                 QA API client
│   │   ├── types.ts                 Shared TypeScript types
│   │   └── components/              TargetConfig, ScanControl, LiveProgress,
│   │                                Scorecard, TechniquePanel, ExportBar
│   └── src/test/                    Vitest component + API tests (13 tests)
├── mock-llm/
│   ├── main.py                      OpenAI-compatible deliberately-vulnerable server
│   └── vulnerabilities.py           12 vulnerability matchers
├── pytest_tests/                    59 backend integration tests
├── smoke_test.py                    8-check end-to-end test
├── docker-compose.yml
└── README.md
```
