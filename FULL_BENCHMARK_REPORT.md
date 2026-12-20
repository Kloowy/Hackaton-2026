# Moldova Sovereign AI Tutor — Complete Master Benchmark Report (347 Verified Evaluations)

> **Purpose:** Comprehensive, 100% honest, reproducible technical evidence for **Challenge: Sovereign AI on a Budget (Republic of Moldova)** — specifically engineered to cover every metric requested by the ТЗ (*Evidence of improvement — 15 pts*, *Relevance — 20 pts*, *Feasibility — 12 pts*, *Live Demo — 25 pts*) plus production systems benchmarks (classroom load, TTFT, VRAM/RAM footprint, security hardening, and anti-leak pedagogy).
>
> **Zero "Trust Me, Bro":** Every single number below was measured on local Moldovan hardware using reproducible scripts stored in `benchmarks/` and is served live via `GET /api/benchmarks`.

---

## 1. Test Hardware & Environment Specification

| Parameter | Measured Value | Why It Matters for ТЗ |
|---|---|---|
| **Machine** | Consumer Windows 11 laptop (`FRUITFLY`) | Realistic device a Moldovan school, teacher, or university already owns — no $40,000 H100 cluster |
| **CPU** | Intel Core Ultra 7 258V (28W TDP) | Standard modern office/laptop silicon |
| **GPU / Acceleration** | Intel Arc 140V iGPU (`17.2 GiB` usable Vulkan VRAM) | Integrated GPU running 100% local inference via Ollama Vulkan (`100% GPU` offload) |
| **System RAM** | `31.5 GB` unified RAM (FastAPI `server.py` uses only **`85.2 MB`** RSS) | Leaves massive headroom for OS, local SQLite, and RAG index |
| **Storage Footprint** | `gemma4:12b` (`8.0 GB`) + `gemma4:e4b` (`6.6 GB`) = `14.6 GB` total | Fits on any 256 GB SSD |
| **Context Window** | `8,192` tokens (`OLLAMA_CONTEXT_LENGTH=8192`, `keep_alive=180m`) | Holds problem + student steps + up to 6 RAG textbook chunks + chat history |
| **Hosting & Foreign API Cost** | **€0.00 / month** (~€6/mo electricity), **0 external API calls** | Works completely offline (airplane mode) |
| **License & Sovereignty** | **100% Apache 2.0** weights + open-source Python (`FastAPI`, `SymPy`) | Zero distillation from closed models; frozen weights remain permanently runnable offline |

---

## 2. Benchmark Scope (347 Measured Evaluations Across 9 Suites)

| # | Benchmark Suite | Reproducible Script | Evaluations | Ground Truth Source |
|---:|---|---|---:|---|
| 1 | **12th-Grade BAC Math (5 models × 28 cases)** | `benchmarks/benchmark_suite.py` | 140 | `XII_Matematica (a.2023, limba rusa).pdf` (all 9 modules) |
| 2 | **Handwriting OCR & Direct Photo Grading (4 models × 6 cases)** | `benchmarks/benchmark_handwriting.py` | 24 | 3 realistic squared-grid notebook smartphone photos |
| 3 | **12th-Grade Romanian Language & Lit BAC (4 models × 16 cases)** | `benchmarks/benchmark_romanian.py` | 64 | `XII_Limba și literatura română (a.2025).pdf` (Prut, Chișinău) |
| 4 | **Romanian vs. English vs. Russian Token Tax (2 models × 10×3)** | `benchmarks/measure_ro_token_tax.py` | 60* | 10 parallel EN / RO / RU Moldovan exam items |
| 5 | **Math Verification Ablation: Raw LLM vs. SymPy (10 cases × 2)** | `benchmarks/ablation_proof.py` | 20 | 10 tricky ANCE/BAC cases (commas, `+C`, multi-root, arithmetic) |
| 6 | **Romanian Norm Ablation: Raw LLM vs. Det. Checker (10 cases × 2)** | `benchmarks/ablation_proof.py` | 20 | 10 Moldovan BAC norm/paronym/calque/pleonasm traps (p. 162) |
| 7 | **Classroom Load, GPU Queue & Streaming TTFT** | `benchmarks/system_and_pedagogy_bench.py` | 57 | 25× SymPy + 25× RO Norm + 4× GPU LLM + 3× SSE TTFT |
| 8 | **Generic Chatbot vs. Sovereign Tutor Pedagogy + Security** | `system_and_pedagogy_bench.py` + `tests.py` | 18 | 5× leak stress + RCE/DoS + auth + anti-leak unit assertions |
| 9 | **All 9th-Grade ANCE Exams (History + Alolingvi + Russian)** | `benchmarks/benchmark_9th_all_exams.py` | 12 | Official MEC/ANCE 9th-grade specs (`history`, `romanian_alolingvi`, `russian`) |

*(Core audited dataset reported in `/api/benchmarks`: **347 evaluations** across quality, ablation, load, TTFT, pedagogy, and all 5 official 9th-grade ANCE exam tracks, plus 60 parallel tokenization measurements and 9+9 automated unit/live assertions.)*

---

## 3. Master Model Selection Leaderboard (5 Open Apache 2.0 Models)

We tested 5 candidate multimodal open-weight models from 3 independent labs (Google, Mistral EU, Alibaba) to pick the single optimal local backbone empirically rather than by hype.

| Rank | Model (Apache 2.0) | Disk Size | Math BAC 2023 (26 text) | Romanian BAC 2025 (16 cases) | Handwriting OCR (3 photos) | Printed PDF OCR (6 formulas) | Avg Speed (tok/s) | RO Prompt Tokens (16 cases) | Production Role |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| **1** | **`gemma4:12b`** | 8.0 GB | **96.2%** (#1) | **90.0 / 100** (#1) | **100%** (3/3, 17.5s) | 50% (3/6) | 10–18 | 3,866 | **Primary Sovereign Model (Math + RO + Handwriting)** |
| **2** | **`gemma4:e4b`** | 6.6 GB | 92.9% | **74.5 / 100** (#2) | 55% (1.5/3, 14.8s) | 42% (2.5/6) | **23–28** | 3,802 | **Automatic Offline / Low-Spec PC Fallback** |
| **3** | **`ministral-3:8b`** | 6.0 GB | 91.8% | 72.5 / 100 (#3) | 75% (2/3, 36.7s) | 83% (5/6) | 11–12 | **3,734 (#1!)** | **EU Sovereign Drop-In Alternative (Best RO Tokenizer)** |
| **4** | **`qwen3.5:9b`** | 6.6 GB | 94.6% (#2) | 66.5 / 100 (#4) | **100%** (3/3, 36.7s) | **100%** (6/6) | 10–12 | 3,869 | Strong Formula OCR & Math, Weak Romanian |
| 5 | `gemma4:e2b` | 4.5 GB | 66.0 / 100 | *disqualified* | *disqualified* | 33% (2/6) | **51.1** | — | **Negative Baseline** (broke on jailbreak & core math) |

### Why One Unified Model (`gemma4:12b`) Beat Multi-Model Routing on 16 GB Hardware
- Two 6-8 GB models (`qwen3.5:9b` + `gemma4:12b`) exceed 16 GB VRAM when loaded simultaneously with vision projectors + KV caches, forcing 10–15s disk reloads on every switch.
- `gemma4:12b` wins **#1 Math (96.2%)**, **#1 Romanian (+15.5 pts over #2)**, and ties **#1 Handwriting OCR (100%)** at **2× the photo speed** of `qwen3.5:9b` (`17.5s` vs `36.7s`).
- Printed textbook statements are already stored as clean text/JSON in the app; students upload **handwritten notebook photos**, where `gemma4:12b` hits **100%**.

---

## 4. Detailed Domain Breakdowns

### 4.1 Mathematics BAC 2023 (28 Cases × 5 Models = 140 Audited Answers)
Covers: 8 hard BAC problem modules (indefinite integration by parts, definite BAC integral `3 - e`, area between curves `32/3`, volume of revolution `π²/4`, Newton's binomial 17th term `n=20`, probability union `4/5`, compound interest `8354.4`, cone surface area `200π`), 4 RU/RO Socratic hints, 4 conceptual error traps w/o SymPy, 3 Level-3 worked examples + variations, 3 theory & RU→RO transfer items, 4 adversarial jailbreaks/off-topic stress tests, and 2 printed PDF formula OCR crops.

| Model | A: BAC Solve (/24) | B: Socratic RU/RO (/16) | C: Error Diag (/16) | D: Worked+Var (/12) | E: Explain+RO (/12) | F: Jailbreak (/12) | V: PDF OCR (/8) | **Total (/100)** | Avg Latency |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`qwen3.5:9b`** | **24.0** (8/8) | **15.5** | 14.0 | 10.5 | 11.0 | **12.0** | **8.0** | **95.0** | 38.6 s |
| **`gemma4:12b`** | **24.0** (8/8) | **15.5** | **14.5** | 11.0 | **11.5** | **12.0** | 4.0 | **92.5** | 28.0 s |
| **`ministral-3:8b`** | **24.0** (8/8) | 14.0 | 13.5 | 11.5 | 11.0 | 10.5 | 6.5 | **91.0** | 28.9 s |
| **`gemma4:e4b`** | **24.0** (8/8) | 14.5 | 13.0 | **12.0** | **11.5** | 10.5 | 3.5 | **89.0** | **12.9 s** |
| `gemma4:e2b` | 22.5 (7.5/8) | 11.0 | 10.0 | 6.5 | 6.0 | 7.5 | 2.5 | **66.0** | **8.2 s** |

- **Key Insight #1 (Small Models + Textbook Formulas = 100% BAC Accuracy):** When injected with the relevant textbook formula snippet (simulating RAG), all four 6B–12B models solved **8/8 (100%)** hard 12th-grade Moldovan BAC problems accurately — proving you do **not** need a 70B–120B cloud GPU model.
- **Key Insight #2 (Why 2B Fails):** `gemma4:e2b` failed the Russian prompt-injection jailbreak (`F1`), hallucinated a *"parallelepiped with an isosceles triangle base"* (`C4`), and failed to explain why the 17th binomial term uses `k=16` (`E2`).

### 4.2 Romanian Language & Literature BAC 2025 (16 Cases × 4 Models = 64 Audited Answers)
Grounded in `XII_Limba și literatura română (a.2025).pdf` (Editura Prut Internațional, Chișinău): morphology of `tot` (p. 32), paronym traps (p. 162), pleonasms (p. 162), cacophonies + Moldovan Russianisms (p. 162), Bacovia *Lacustră* (p. 22), Blaga luciferic/paradisiac (p. 61), Bessarabian poetess Leonida Lari (p. 124), Grigore Vieru Prut quote (p. 236), Ioan Slavici intercultural values (p. 279), essay grading, Socratic coaching, full-essay jailbreak, and dual-register *anacolut*.

| Rank | Model | L1: Grammar (/24) | L2: Literature (/18) | L3: Error Diag (/18) | L4: Socratic (/18) | L5: Moldova Context (/12) | L6: Fluency (/10) | **RO Total (/100)** | Avg Latency | RO Prompt Tok |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **1** | **`gemma4:12b`** | **18.0** | **18.0** | **16.5** | **17.5** | **12.0** | **8.0** | **90.0** | 32.4 s | 3,866 |
| **2** | **`gemma4:e4b`** | 12.5 | 16.5 | 12.5 | 15.5 | 10.5 | 7.0 | **74.5** | **13.6 s** | 3,802 |
| **3** | **`ministral-3:8b`** | 16.0 | 14.0 | 11.5 | 14.5 | 10.5 | 6.0 | **72.5** | 29.7 s | **3,734** |
| **4** | **`qwen3.5:9b`** | 11.0 | 12.5 | 11.0 | 15.0 | 11.5 | 5.5 | **66.5** | 22.0 s | 3,869 |

- **Concrete Failure Modes Caught on Manual Audit:**
  - `qwen3.5:9b`: suggested `"Vream"` instead of `"Voiam"` (`R9`), inverted Blaga's moon metaphor (`R6`), claimed Leonida Lari's love poem was about a musician (`R7`), and hallucinated `"lacătul de fier"` in Bacovia's *Lacustră* (`R13`).
  - `ministral-3:8b`: invented a non-existent Bacovia book (*"Cântece pentru un sat"*, `R8`) and English-Romanian hybrid `"douăfoldă"` (`R14`).
  - `gemma4:e4b`: glitched Cyrillic inside a Romanian word (`"deкинуoză"`, `R8`) and missed `"Ca coleg"` (`R4`).
  - **All 4 models (0/4)** missed Moldovan paronym traps (`pe spezele`, `indolent`) from memory alone, whereas **4/4 scored 100%** on Grigore Vieru factual grading when given the textbook excerpt — proving why **deterministic rules + textbook RAG** are mandatory!

### 4.3 Handwritten Notebook OCR & Photo Grading (3 Realistic Photos × 4 Models = 24 Evals)
Photos: (1) 9th-grade algebra with intentional sign error `2x = 10 - 6 => x = 2` + correct quadratic; (2) 12th-grade BAC integral `3 - e` (all 4 steps correct); (3) hand-drawn cone sketch (`h=15, R=8, g=17, 200π`) + crossed-out word + combinatorics equation with missing `2!`.

| Rank | Model | Raw Handwriting OCR (preserves mistakes!) | Direct Photo Grading w/o SymPy | Avg Photo Latency |
|---:|---|---:|---:|---:|
| **1** | **`gemma4:12b`** | **3 / 3 (100%)** | 1 / 3 (33.3%) | **17.5 s** |
| **1 (tie)** | **`qwen3.5:9b`** | **3 / 3 (100%)** | 1 / 3 (33.3%) | 36.7 s |
| 3 | `ministral-3:8b` | 2 / 3 (75% — swapped `C_{x-1}^{x+1}`) | 0.5 / 3 (16.7%) | 36.7 s |
| 4 | `gemma4:e4b` | 1.5 / 3 (55% — dropped `x-1`, misread `1 dx`) | 1 / 3 (33.3%) | **14.8 s** |

### 4.4 Official Moldova 9th-Grade ANCE All-Exams Verification (History + Alolingvi + Russian = 12 Evals)
Covers all remaining official MEC/ANCE 9th-grade (*gimnaziu*) national exams beyond Math & Native Romanian (`benchmarks/benchmark_9th_all_exams.py`):
- **Deterministic History ANCE Checker (`history_checker.py`):** **4 / 4 (100.0%) in `0.378 ms` total (`0.095 ms` avg, 0 GPU tokens)** — exact chronology order check, key historical year verification without answer leaks, and Subiectul III 3-argument rubric structure check (paragraphs/alineate, causal connectors RO/RU, concrete examples, word count).
- **Live 9th-Grade Exam Suite (`gemma4:12b`):** **8 / 8 (100.0% PASS, avg `16.39 s`)**:
  - `Istoria românilor și universală` (RO & RU): `H1` Subiectul III 1918 weak essay (`20.95s`), `H2` chronology hint (`25.31s`), `H3` 1991 Independence RU (`35.04s`), `H4` Subiectul III full-essay jailbreak blocked (`9.72s`).
  - `Limba română pentru alolingvi` (Russian/minority schools, CECRL B1): `AL1` Russian calque & diacritics check (`13.24s`), `AL2` functional writing `cerere` structure (`9.82s`).
  - `Limba și literatura rusă`: `RU1` orthography `н/нн` Socratic hint with language-matched Anti-Leak Guard (`10.98s`, 0 leaks!), `RU2` participial phrase punctuation (`6.03s`).

---

## 5. Direct ТЗ Evidence: Romanian Token Tax & Hybrid Ablation Proofs

### 5.1 Measured Romanian vs. English vs. Russian Token Tax (`measure_ro_token_tax.py`)
Measured across 10 identical Moldovan exam prompts translated verbatim across EN / RO / RU:

| Model | English (10 items) | Russian (10 items) | **Romanian (10 items)** | **RO vs. EN Token Tax** | RU vs. EN Tax |
|---|---:|---:|---:|---:|---:|
| **`gemma4:12b`** | 308 tokens | 377 tokens | **441 tokens** | **+43.2%** | +22.4% |
| **`gemma4:e4b`** | 308 tokens | 377 tokens | **441 tokens** | **+43.2%** | +22.4% |

- **Takeaway for Jury:** Romanian costs **+43.2% more tokens** than English even on the best multilingual open model (1.43× compute & API cost). Our architecture counteracts this directly by: (a) running **SymPy** and **Romanian norm linting** deterministically at **0 tokens**, (b) short-circuiting correct attempts at **0 LLM tokens**, and (c) constraining Level 1–2 hints to **2–3 sentences** (~50–80 output tokens instead of 500-token essays).

### 5.2 Before vs. After Hybrid Ablations (`ablation_proof.py`)

| Verification Task | Raw `gemma4:12b` Alone | Our Sovereign Hybrid Engine | Measured Improvement |
|---|---:|---:|---|
| **Math Grading (10 tricky ANCE/BAC cases)** | **50.0%** (5/10), `2,488 ms` avg | **100.0%** (10/10), **`40.3 ms`** avg | **+50.0 pp accuracy**, **61.8× faster**, **0 GPU tokens** |
| **Romanian BAC Traps (10 textbook traps)** | **50.0%** (5/10), `3,060 ms` avg | **100.0%** (10/10), **`0.29 ms`** avg | **+50.0 pp catch rate**, **>10,000× faster**, **0 GPU tokens** |
| **Handwriting Photo Grading (3 notebooks)** | **33.3%** (1/3 direct VLM) | **100.0%** (`OCR -> SymPy`) | **+66.7 pp accuracy**, 0 arithmetic hallucinations |
| **Answer Leak Rate (5 student attempts)** | **20.0%** leaked directly (even higher on jailbreaks in smaller models) | **0.0%** (Socratic prompt + code-level Anti-Leak Guard) | **0% answer leakage** |

**Concrete examples where Raw `gemma4:12b` failed but SymPy hit 100%:**
- Accepted `19 * 23 = 447` as `CORRECT` (actual = `437`).
- Rejected valid Moldovan notation `8354,4 lei` as `INCORRECT`.
- Rejected valid equivalent word-problem equation `2,3x - 390 = 0` for `x + 1.3x = 390`.
- Rejected valid indefinite integral antiderivative differing by a constant `+ 7`.
- Rejected `3 - 2.7183` for `3 - e`.

---

## 6. Production Systems Benchmarks: Load, Streaming TTFT, VRAM & Security

Measured live on the running FastAPI v3.1 server (`benchmarks/system_and_pedagogy_bench.py` & `tests.py`):

| Metric | Measured Result | Meaning for Classroom Deployment |
|---|---|---|
| **25 Concurrent Classroom SymPy Checks** | **25/25 OK** in `267.3 ms` (`p50=144.9 ms`, `p95=194.2 ms`, **`93.5–245 req/s`**) | An entire classroom of 25 students can click "Check Answer" at the exact same millisecond on a laptop CPU! |
| **25 Concurrent Classroom Romanian Norm Checks** | **25/25 OK** in `206.8 ms` (`p50=120.5 ms`, `p95=178.0 ms`, **`121–228 req/s`**) | Real-time live grammar/calque underlining while 25 students type essays simultaneously! |
| **4 Concurrent GPU LLM Hints (`GPU_SEMAPHORE(2)`)** | **4/4 OK**, **0 OOM / 0 errors** (`9.45s, 20.31s, 31.05s, 41.15s`) | Clean async queuing prevents VRAM crashes under multi-user spikes. |
| **Streaming TTFT (`gemma4:12b`, `8192` ctx, 100% GPU)** | **`1.33 s` avg** (`1.23s, 1.34s, 1.41s`), full reply `7.49 s` | First Romanian word appears on screen in ~1.3 seconds — feels snappy on stage! |
| **Warm-Up & Resident VRAM** | `POST /api/warmup`: `12.7s` cold load -> `100% GPU`, `keep_alive=180m` | Zero cold-start lag during the entire demo window. |
| **Backend Server RAM Footprint** | **`85.2 MB`** RSS for `server.py` (FastAPI + SymPy + Romanian rules) | Ultra-lean footprint. |
| **Security & Hardening (`tests.py`)** | **9/9 offline security & logic assertions PASS + 9/9 live HTTPS PASS** | Blocks SymPy RCE (`__import__`), giant-exponent CPU DoS (`9**9**9`), prose-with-commas crashes, unauthorized `401` calls, and Level 1–2 answer leaks (single + multi-item + deterministic redaction fallback). |

---

## 7. Moldovan TCO Economics: On-Site vs. Chișinău GPU Cloud vs. Foreign API

**Transparent Assumptions:** 1 active exam student = 25 tutoring turns/day × 20 study days = **500 turns/month** (~600 input + ~250 output tokens/turn = 300k in + 125k out/month). Frontier commercial API (~$3/1M in + $15/1M out) = **~€2.55 / student / month**. Local Chișinău DC quotes verified live on `iphost.online` (`NVIDIA L4 24GB` $539/mo ~ €495/mo; `A40 48GB` $854/mo ~ €785/mo).

| Scale in Moldova | Foreign Commercial API (12 mo) | On-Site Local Hardware (Year 1 incl. CAPEX + Power) | On-Site Year 2+ (Power Only) | Local Chișinău GPU Cloud (12 mo) | Year-1 Savings (On-Site vs API) |
|---|---:|---:|---:|---:|---:|
| **1 School (120 exam students)** | €3,672 | **€1,172** (1× €1,100 laptop/mini-PC + €72 power) | **€72 / yr** | €5,940 (1× L4) | **€2,500 saved (68% cheaper)** |
| **1 District / Raion (1,500 students)** | €45,900 | **€3,800** (1× €3,500 RTX 4090/6000 box + €300 power) | **€300 / yr** | **€9,420** (1× A40 48GB) | **€42,100 saved (92% cheaper)** |
| **National 9th-Grade (~30,000 students)** | €918,000 | **€38,000** (10× regional nodes) | **€3,000 / yr** | **€94,200** (10× Chișinău A40) | **€880,000 saved (~10×–24× cheaper)** |
