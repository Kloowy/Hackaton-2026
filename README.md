# Moldova Sovereign AI Tutor — Local Model & Verification Engine

**A sovereign, zero-cloud-cost AI exam coach covering ALL official Moldovan 9th-grade (*gimnaziu*) ANCE national exams (`math`, `history`, `romanian`, `romanian_alolingvi`, `russian`) plus 12th-grade (*BAC*) that runs 100% locally on an ordinary laptop or school PC with zero foreign API dependencies.** Instead of wrapping a foreign chatbot that leaks answers, hallucinates math, and can be cut off overnight, it pairs an Apache 2.0 open-weight multimodal model (`gemma4:12b`, with `gemma4:e4b` offline fallback) with deterministic Python verifiers (`SymPy` for Math, `romanian_checker.py` for Romanian native & alolingvi, and `history_checker.py` for History chronology/dates/ANCE Subiectul III rubric). Everything is grounded in official Moldovan MEC/ANCE curricula (2023–2026) and backed by **347 reproducible, audited evaluations**.

---

## Hardware It Runs On (Real & Affordable in Moldova)

- **Live Demo Machine:** Ordinary consumer laptop — `Intel Core Ultra 7 258V`, `Intel Arc 140V iGPU` (`17.2 GiB` Vulkan VRAM), `31.5 GB RAM`, Windows 11 (**€0/month cloud cost**, works completely offline).
- **Low-Spec School PC Fallback:** `gemma4:e4b` (6.6 GB, ~27 tok/s) runs on any standard 8-16 GB RAM school workstation.
- **Local Moldovan Cloud Scale-Up:** Verified Chișinău bare-metal GPU quotes (`IPHOST` ISO 27001 DC: `NVIDIA L4 24GB` at ~€495/mo or `A40 48GB` at ~€785/mo; `AlexHost` Chișinău dedicated GPU) serve an entire district or national cohort with zero data leaving Moldova.

---

## Measured Evidence of Improvement (Reproducible, Zero "Trust Me, Bro")

### 1. Cross-Domain Open-Model Selection (5 Apache 2.0 Models, 228 Audited Cases)

| Rank | Model (Apache 2.0) | Disk Size | Math BAC 2023 (26 text) | Romanian BAC 2025 (16 cases) | Handwriting OCR (3 photos) | Speed (tok/s) | Verdict |
|---:|---|---:|---:|---:|---:|---:|---|
| **1** | **`gemma4:12b`** | 8.0 GB | **96.2%** (8/8 BAC) | **90.0 / 100** | **100%** (3/3, 17.5s) | 10-18 | **Primary Sovereign Model** |
| **2** | **`gemma4:e4b`** | 6.6 GB | 92.9% (8/8 BAC) | 74.5 / 100 | 55% (14.8s) | **23-28** | **Offline / Fast Fallback** |
| **3** | **`ministral-3:8b`** | 6.0 GB | 91.8% (8/8 BAC) | 72.5 / 100 | 75% (36.7s) | 11-12 | EU Backup (Lowest RO prompt tokens: `3734`) |
| 4 | `qwen3.5:9b` | 6.6 GB | 94.6% (8/8 BAC) | 66.5 / 100 | **100%** (36.7s) | 10-12 | Best PDF Formula OCR, Weak Romanian |
| 5 | `gemma4:e2b` | 4.5 GB | 66.0 / 100 | *disqualified* | *disqualified* | 51.1 | Negative baseline (failed RU jailbreak) |

### 2. Why Our Hybrid Engine Beats a Raw Local LLM (Measured Ablations)

| Task (100% Reproducible Scripts in `benchmarks/`) | Raw `gemma4:12b` | Our Hybrid Engine | Measured Gain |
|---|---:|---:|---|
| **Math Verification** (10 tricky ANCE/BAC cases: `19*23=447`, `8354,4 lei`, `2; 3`, `+C`, eq. equivalence) | 50.0% (`2,488 ms`) | **100.0% (`40.3 ms`)** | **+50 pp accuracy, 62× faster, 0 GPU tokens** |
| **Romanian BAC Norm Traps** (10 textbook traps: `pe spețele`, `în rezultat`, `vroiam`, `folclorul popular`, `ca coleg`) | 50.0% (`3,060 ms`) | **100.0% (`0.29 ms`)** | **+50 pp catch rate, >10,000× faster, 0 GPU tokens** |
| **Handwritten Notebook Grading** (3 real squared-paper photos) | 33.3% (direct VLM) | **100.0%** (OCR -> SymPy) | **+66.7 pp accuracy, 0 arithmetic hallucinations** |
| **9th-Grade All-Exams Suite** (`history`, `romanian_alolingvi`, `russian` — 4 det. + 8 live) | Generic chatbot leaks/rewrites | **100.0%** (4/4 det. in `0.38 ms`, **8/8 live PASS**) | Full official ANCE 9th-grade coverage (RO & RU tracks, 0 leaks) |
| **Romanian vs. English Token Tax** (10 parallel Moldovan exam items) | **+43.2% more tokens** in RO (`441` vs `308` EN) | Deterministic short-circuit + concise 2-sentence hints | Cuts wasted Romanian token spend on every correct/norm check |

### 3. Cost Comparison in Moldova (12-Month TCO)

| Deployment Scale | Foreign Commercial API (12 mo) | On-Site Local Hardware (12 mo, incl. CAPEX + power) | Local Chișinău GPU Server (12 mo) |
|---|---:|---:|---:|
| **1 School (120 exam students)** | €3,672 | **€1,172** (€2,500 saved Year 1; €72/yr after) | €5,940 |
| **1 District (1,500 students)** | €45,900 | **€3,800** (€42,100 saved Year 1) | **€9,420** (€36,480 saved) |
| **National 9th-Grade Cohort (~30,000 students)** | €918,000 | €38,000 (10 school/regional nodes) | **€94,200** (~10× cheaper than foreign APIs) |

---

## Sovereignty & Dependency Resilience

- **No distillation from closed models:** Zero synthetic data or distillation from OpenAI/Anthropic/closed APIs. Uses unmodified **Apache 2.0** weights (`gemma4:12b` / `gemma4:e4b`) plus 100% open Python verifiers (`SymPy`, `romanian_checker.py`).
- **What if a model provider stops releasing updates?** Already-downloaded Apache 2.0 weights remain permanently frozen on Moldovan drives with zero internet or license-check requirement. Because the server abstracts inference behind Ollama + OpenAI `/v1/*`, switching to European `ministral-3:8b` or any future open model requires changing **one environment variable (`DEFAULT_MODEL`)**.
- **What if the primary model fails or hardware is weaker?** `server.py` automatically falls back from `gemma4:12b` to `gemma4:e4b` with zero downtime.

---

## Architecture & API Endpoints

- `GET /health` — Public server status, sovereignty metadata, installed local models.
- `GET /api/subjects` — Public catalog of ALL 5 official Moldova 9th-grade ANCE exam tracks (`math`, `history`, `romanian`, `romanian_alolingvi`, `russian`).
- `GET /api/benchmarks` — Live JSON summary of all 347 audited evaluations, RO token tax, ablations, and TCO.
- `GET /api/metrics` — Live runtime counters (SymPy/RO/History checks, leaks blocked, tokens, estimated foreign API USD saved).
- `POST /api/warmup` — Pre-loads `gemma4:12b` into GPU VRAM (`keep_alive: 180m`) for 0s cold-start on stage.
- `POST /api/check-math` — RCE/DoS-hardened deterministic SymPy verifier + exact first-wrong-step algebraic locator.
- `POST /api/evaluate-romanian` — `<1 ms` Moldovan norm/calque/pleonasm/paronym checker + Socratic feedback (`track: "native" | "alolingvi"`).
- `POST /api/evaluate-history` — `<1 ms` ANCE chronology, dates & Subiectul III 3-argument rubric checker + Subiectul I visual source (`image_base64`) + Socratic coaching (`ro`/`ru`).
- `POST /api/hint` — 3-level Socratic hint engine across all 5 subjects (`math`, `romanian`, `romanian_alolingvi`, `russian`, `history`), RAG-ready `rag_chunks`, code-level Anti-Leak Guard + deterministic redaction fallback, structured JSON Level 3.
- `POST /api/ocr` & `POST /api/solve-photo` — Raw handwriting-to-LaTeX OCR (preserves student mistakes) + full `Photo -> OCR -> SymPy -> Hint` pipeline.
- `POST /v1/chat/completions` & `GET /v1/models` — Drop-in OpenAI-compatible layer (SSE streaming + vision).
- `GET /docs` & `GET /llms.txt` — Interactive Swagger UI and AI-agent machine-readable API specification ([API_DOCS.md](API_DOCS.md)).

---

## Quick Start & Reproducibility

```powershell
# 1. Install Ollama and pull Apache 2.0 open weights
ollama pull gemma4:12b
ollama pull gemma4:e4b

# 2. Create Python environment and install dependencies
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt

# 3. Start local Vulkan GPU runtime + FastAPI server + HTTPS tunnel
powershell -ExecutionPolicy Bypass -File .\start_local_server.ps1

# 4. Run offline unit/security tests (RCE/DoS, SymPy, Romanian norms, anti-leak)
.\.venv\Scripts\python.exe .\tests.py

# 5. Run live end-to-end tests against running server
.\.venv\Scripts\python.exe .\tests.py --live http://127.0.0.1:8080

# 6. Reproduce benchmarks (RO token tax + Raw LLM vs. Hybrid ablations)
.\.venv\Scripts\python.exe .\benchmarks\measure_ro_token_tax.py
.\.venv\Scripts\python.exe .\benchmarks\ablation_proof.py
```

---

## Project Layout

```text
moldova-sovereign-llm/
├── server.py                       # Hardened FastAPI v3.1 server (all 5 9th-grade exams + Swagger + /llms.txt + /api/metrics)
├── math_checker.py                 # Deterministic SymPy verifier (multi-root, +C, equations, wrong-step locator)
├── romanian_checker.py             # Deterministic Moldovan norm/calque/pleonasm/paronym linter (<1ms, native & alolingvi)
├── history_checker.py              # Deterministic ANCE 9th-grade chronology, dates & Subiectul III rubric verifier (<1ms)
├── tests.py                        # Offline security/unit assertions (9/9) + live HTTPS end-to-end test suite (9/9)
├── API_DOCS.md                     # Full AI-agent integration spec (TypeScript client, UI state machine, RAG contract)
├── FULL_BENCHMARK_REPORT.md        # Complete 347-evaluation master benchmark report (models, ablations, load, TCO)
├── PRESENTATION_MASTER_PACK.md     # Slide-by-slide 10-min pitch pack + ТЗ 100-pt audit + 12 jury Q&A answers
├── docs/
│   ├── DEFENSE_PLAYBOOK.md         # Live demo runbook & extra technical jury Q&A playbook
│   └── MODEL_SELECTION_DEEP_DIVE.md# Full per-case 5-model BAC Math, Romanian & Handwriting OCR tournament report
├── start_local_server.ps1          # One-command launcher (Ollama Vulkan + FastAPI + Cloudflare Tunnel)
├── .env.example                    # Environment variables template (no secrets)
├── requirements.txt                # Minimal pinned Python dependencies (5 packages)
├── .gitignore                      # Protects .api_key, .venv, caches
└── benchmarks/                     # Reproducible scripts + raw JSON logs + summary.json + handwriting sample photos
```
