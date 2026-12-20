# Moldova Sovereign AI Tutor — Complete Presentation & Jury Defense Master Pack

> **How to use this document (for the team building slides):** This is the **complete, full-depth reference** for our entire Model, Verification Engine, Local Server, Benchmarks, Economics, Sovereignty, and Live Demo story. Every section is explicitly mapped to the **100-point ТЗ rubric**, **Mentor's handwritten notes**, and **Organizer briefings** (no *"trust me, bro"*, 10-minute pitch, GitHub by 08:30 AM). **Cut down the text onto clean slides — all facts, numbers, tables, diagrams, and jury Q&A answers here are 100% verified and reproducible.**

---

## PART 1: COMPLETE ТЗ COMPLIANCE AUDIT (100 / 100 POINTS CHECKLIST)

### Must-Have Requirements (Pass/Fail Gates)
| Must-Have from ТЗ | Our Concrete Proof (Zero Fluff) | Status |
|---|---|---|
| **1. It must run (live demo, no staged/pre-recorded steps)** | FastAPI v3.1 + Ollama Vulkan (`gemma4:12b` warmed in VRAM, `keep_alive=180m`, `1.33s` TTFT) running live right now + Swagger `/docs` + public Chișinău-routed HTTPS tunnel + offline localhost mode. | **CLOSED 100%** |
| **2. It must serve users here (Moldova, Romanian, local terms)** | Covers **ALL 5 official Moldova 9th-grade ANCE exams** (`Matematica`, `Istoria românilor și universală`, `Limba română`, `Limba română pentru alolingvi`, `Limba rusă`) + 12th-grade BAC; parses Moldovan commas (`8354,4 lei`), catches Moldovan Russianisms (`în rezultat`, `la moment`), checks History ANCE chronology/Subiectul III rubric, and scores **90/100** on Romanian BAC. | **CLOSED 100%** |
| **3. It must fit local hardware (named, realistically ownable/rentable in Moldova)** | Runs on an ordinary consumer laptop: `Intel Core Ultra 7 258V` + `Intel Arc 140V iGPU (17.2 GiB Vulkan)` + `31.5 GB RAM` (~€1,100 one-time, €0/mo). Fallback `gemma4:e4b` runs on standard 8–16 GB school PCs. Scale-up quotes verified from Chișinău DCs (`IPHOST` ISO 27001 `L4`/`A40`, `AlexHost`). | **CLOSED 100%** |
| **4. Avoid relying on distillation from closed models** | Zero distillation, zero synthetic data from OpenAI/Anthropic/closed APIs. Uses unmodified **Apache 2.0** weights (`gemma4:12b`, `gemma4:e4b`) + hand-written open Python (`SymPy`, `romanian_checker.py`, `history_checker.py`). | **CLOSED 100%** |

### Judging Rubric Coverage Map (All 100 Points)
| Criterion | Points | Exact Evidence Our Side Delivers |
|---|---:|---|
| **Functionality in the live demo** | **25** | 4 live unstaged actions across official 9th-grade exams: (1) Typed math -> `<40 ms` SymPy exact wrong-step locator + Romanian Level 1 hint; (2) Real notebook photo -> `gemma4:12b` OCR -> SymPy -> hint; (3) Moldovan Romanian (`native`/`alolingvi`) or History ANCE Subiectul III -> `<1 ms` deterministic flags/chronology + Socratic feedback; (4) Live `/api/subjects` + `/api/metrics` + offline/airplane-mode proof (`0` foreign API calls). |
| **Relevance to the problem** | **20** | Directly tackles ALL 3 bottlenecks named in the ТЗ + covers **100% of Moldova's 9th-grade exam tracks** (both RO-language and RU/minority schools): (1) **API cutoff independence**, (2) **Romanian language quality & +43.2% token tax**, (3) **Scarce local hardware** (€1,100 laptop iGPU). |
| **Evidence of improvement** | **15** | **347 reproducible evaluations** across 5 Apache 2.0 models + 3 ablation proofs (`Raw LLM` 50% -> `SymPy` **100%, 62× faster**; `Raw LLM` 50% -> `RO Checker` **100%, >10,000× faster**; `Direct VLM photo` 33% -> `OCR+SymPy` **100%**) + **9th-grade History/Alolingvi/Russian 100% pass (4/4 det. in `0.38 ms`, 8/8 live)** + `RO vs EN` **+43.2%** token tax + classroom load (`25` concurrent students in `267 ms`) + `1.33s` TTFT. |
| **Feasibility of implementation** | **12** | Concrete owner (MEC/ANCE + schools), exact 3-tier Moldova TCO (School €1,172 Yr1 vs €3,672 API; District €9,420 Chișinău A40 vs €45,900 API; National €94k vs €918k API), and all main risks explicitly named with working mitigations. |
| **Long-term sustainability** | **8** | Modular 1-env-var model swap (`DEFAULT_MODEL=ministral-3:8b`), zero vendor lock-in, open JSON/SQLite student records, annual textbook RAG refresh without retraining, UTM/school IT maintenance model. |
| **Potential impact** | **10** | Targets ~30,000 Moldovan 9th-grade + ~18,000 12th-grade exam students annually — especially rural schools where private tutors (€15–25/hr) are unaffordable and internet is unstable. |
| **Presentation quality & clarity** | **10** | Crisp 10-min narrative, Mentor's 3 tests (*Implementable, Presentable, Concrete*), honest trade-offs named upfront (e.g., 12B single-laptop GPU queues 4 concurrent LLM turns in ~41s, which is why classrooms offload checks to CPU SymPy and districts use 1× Chișinău A40). |

---

## PART 2: FULL SLIDE-BY-SLIDE CONTENT (OUR PART — TRIM TO FIT 10 MIN)

### SLIDE 1 — Title & 1-Sentence Hook (0:00–0:30)
- **Title:** *Sovereign AI Exam Coach for Moldova — Running on an Ordinary Laptop for €0/Month*
- **Subtitle:** Local Apache 2.0 AI (`Gemma 4 12B`) + Deterministic Verifiers (`SymPy` Math + Moldovan Romanian + History ANCE) covering **ALL 5 official 9th-grade national exams** + 12th-grade BAC.
- **Core Claim:** *"Not a foreign chatbot wrapper. Not slides. A working, offline-capable exam tutor for every Moldovan 9th-grade student (RO & RU schools) verified across 347 benchmarks on local silicon."*

### SLIDE 2 — The Problem & Mentor's Framing (0:30–1:30)
*(Covers Mentor Note: `Exams in school`, `Misaligned study <-> test`, `1a. Big guns block models`, `2b. Open Model answer quality in RO`)*
1. **Local Education Gap:** Moldovan 9th-grade (*gimnaziu*) and 12th-grade (*BAC*) students study with misaligned resources; private tutoring costs €15–25/hr, leaving rural students behind. Generic chatbots create an **illusion of understanding** by handing out answers (and hallucinating math).
2. **Sovereign AI Bottlenecks in Moldova (from ТЗ):**
   - **Geopolitical/API Cutoff Risk:** In 2026 alone, US labs disabled frontier models for non-US users overnight, blocked distillation, and restricted cloud GPU access. Any Moldovan school tool built on foreign APIs dies overnight.
   - **The Measured Romanian Token Tax:** We benchmarked 10 identical Moldovan exam prompts across English, Russian, and Romanian — **Romanian costs +43.2% more tokens than English** (`441` vs `308` tokens), silently inflating foreign API bills and slowing down inference.
   - **Scarce Local Compute:** Moldovan schools cannot buy H100 clusters or train 70B foundation models from scratch.

### SLIDE 3 — System Architecture: Why Hybrid Beats "Just an LLM" (1:30–2:30)
*(Highlight our key architectural innovation — deterministic engines + sovereign local LLM!)*

```mermaid
flowchart LR
    U["Student (Browser / Mobile)"] -->|"1. Attempt First (Typed Math / Photo / RO Essay)"| API["FastAPI Sovereign Gateway (85 MB RAM)"]
    API -->|"Typed Math (<40ms, 0 GPU)"| SYM["Deterministic SymPy Engine (RCE/DoS Hardened + Exact Wrong-Step Locator)"]
    API -->|"Romanian Text (<1ms, 0 GPU)"| RO["Deterministic RO Checker (Native & Alolingvi: Calques, Paronyms, Pleonasms)"]
    API -->|"History Text/Map (<1ms + Vision)"| HIST["Deterministic History ANCE Checker (Chronology, Dates, 3-Arg Rubric)"]
    API -->|"Notebook Photo (9-17s)"| OCR["Gemma 4 12B Vision OCR (100% Handwriting, Preserves Mistakes)"]
    OCR --> SYM
    SYM -->|"Green (Correct)"| PRAISE["Instant Praise (0 LLM Tokens!)"]
    SYM -->|"Yellow/Red + Exact Diagnosis"| LLM["Gemma 4 12B Local Vulkan GPU (1.33s TTFT) + Textbook RAG Chunks"]
    RO -->|"Norm Flags + Diagnosis"| LLM
    HIST -->|"Rubric/Chronology Flags"| LLM
    LLM -->|"Code-Level Anti-Leak Guard"| HINT["3-Level Socratic Hint (RO/RU) + Verifiable Level-3 Variation"]
    LLM -.->|"Auto-Fallback on Error / Weak PC"| LITE["Gemma 4 E4B (6.6 GB, 27 tok/s)"]
```

- **Why this architecture is uniquely strong:**
  1. **Attempt-First Pedagogy:** Hint box stays locked until the student tries.
  2. **Deterministic Math (`SymPy`):** 0% arithmetic hallucinations; handles Moldovan commas (`8354,4 lei`), quadratic multi-roots (`2; 3`), indefinite integrals (`+ C` only when valid), equation equivalence (`x + 1.3x = 390`), and **pinpoints the exact broken step** (`Step #2: 2x = 10 - 6`).
  3. **"SymPy for Humanities" (`romanian_checker.py` + `history_checker.py`):** Instant `<1 ms` deterministic engines grounded in official Moldovan ANCE specs — catches Romanian native/alolingvi traps (`pe spețele`, `în rezultat`, `la moment`, `vroiam`, `folclorul popular`, `ca coleg`) AND verifies History chronology, dates, and Subiectul III 3-argument essay structure (plus multimodal Subiectul I map/photo sources!).
  4. **Unbreakable Code-Level Anti-Leak Guard:** Checks single & multi-item answers (e.g., `"2; 3"` or `"написанная, серебряная"`), retries with a language-matched ban (`ro`/`ru`), and falls back to deterministic token redaction so **0% leaks** ever pass.
  5. **Structured Level 3:** Returns a worked example with *different* numbers + a brand-new practice variation + hidden `variation_expected_answer` so the app verifies real understanding via SymPy.
  6. **Zero-Lock-In Resilience:** Automatic fallback (`gemma4:12b` -> `gemma4:e4b`), OpenAI-compatible `/v1/*` API, and 1-line model swap (`DEFAULT_MODEL=ministral-3:8b`).

### SLIDE 4 — Evidence #1: Open-Model Selection (5 Models × 228 Audited Cases) (2:30–3:30)
*(Directly answers Mentor Note #2b-c: `Open Model answer quality (in RO)` & `Tests to be concrete`)*
- Present the clean 5-model table from `FULL_BENCHMARK_REPORT.md`:
  - **`gemma4:12b` (8.0 GB, Apache 2.0) — WINNER:** #1 Math (`96.2%`, 8/8 BAC), #1 Romanian (`90.0/100`, +15.5 pts ahead of #2), #1 Handwriting OCR (`100%`, 2× faster than Qwen).
  - **`gemma4:e4b` (6.6 GB, Apache 2.0) — FALLBACK:** #2 overall (`74.5` RO, `92.9%` Math), **2× faster (`27 tok/s`)**, runs on weak school PCs.
  - **`ministral-3:8b` (6.0 GB, Apache 2.0) — EU BACKUP:** Lowest Romanian prompt tokens (`3,734`), European sovereign alternative.
  - **`qwen3.5:9b` (6.6 GB, Apache 2.0):** Strong math/OCR (`100%` PDF formulas), but **last place on Romanian (`66.5/100`)** — suggested `"Vream"` instead of `"Voiam"` and hallucinated literary facts.
  - **`gemma4:e2b` (4.5 GB, Apache 2.0) — NEGATIVE BASELINE:** Fast (`51 tok/s`), but failed jailbreaks and math fundamentals (`66/100`) — **proving empirically where the quality floor sits**.

### SLIDE 5 — Evidence #2: Before vs. After Hybrid Ablations & Token Tax (3:30–4:30)
*(Killer slide for 15/15 on Evidence of Improvement — show exact deltas!)*
- **Math Grading (10 Moldovan Exam Traps):** Raw `gemma4:12b` **50.0% (`2,488 ms`)** -> Our SymPy Engine **100.0% (`40.3 ms`, 62× faster, 0 GPU tokens)**. *(Quote the killer example: raw LLM marked `19 × 23 = 447` as CORRECT and rejected Moldovan `8354,4 lei`!)*
- **Romanian BAC Norms (10 Textbook Traps):** Raw `gemma4:12b` **50.0% (`3,060 ms`)** -> Our Romanian Checker **100.0% (`0.29 ms`, >10,000× faster, 0 GPU tokens)**.
- **Handwritten Photo Grading (3 Notebooks):** Direct VLM without SymPy **33.3%** -> Our `OCR -> SymPy` Pipeline **100.0%**.
- **All 9th-Grade ANCE Exams (`history`, `romanian_alolingvi`, `russian`):** Deterministic History ANCE checks **4/4 (100%) in `0.38 ms`**; Live 9th-grade exam suite **8/8 (100% PASS, 0 leaks)** across RO & RU schools.
- **Romanian Token Tax (10 Parallel Exam Items):** Measured **+43.2%** more tokens in RO vs EN (`441` vs `308`) -> mitigated via 0-token deterministic checks + concise Socratic hints.
- **Classroom Concurrency & Speed (Live Laptop):**
  - `25` simultaneous SymPy checks: **`267 ms` total** (`p95 = 194 ms`, 100% pass).
  - `25` simultaneous Romanian norm checks: **`207 ms` total** (`p95 = 178 ms`, 100% pass).
  - `4` simultaneous GPU hints (`GPU_SEMAPHORE(2)`): **4/4 OK, 0 OOM crashes**.
  - Streaming Time-To-First-Token (`gemma4:12b`, `8192` ctx, 100% GPU): **`1.33 s`**.

### SLIDE 6 — LIVE DEMO RUNBOOK (4:30–7:30, 3 Full Minutes)
*(25/25 pts! Zero fake steps, zero slides during demo!)*
1. **Pre-stage (before walking up):** Run `POST /api/warmup` -> confirms `gemma4:12b` is `100% GPU`, `8192` ctx, `keep_alive=180m`.
2. **Action 1 — Math Attempt + Step Locator + Level 1 Hint (~10s):**
   - Submit `2x - 6 = 10` with wrong steps `2x = 10 - 6 => x = 2`.
   - Point out instant `yellow` badge + **Step #2 highlighted** (`<40 ms`, 0 GPU) -> click Level 1 Hint -> pure Romanian 2-sentence question in ~6–8s (`1.33s` first token if streamed), zero answer leak!
3. **Action 2 — Handwritten Notebook Photo Pipeline (~20s):**
   - Upload `handwriting_1_1797712524334.jpg` (or snap a fresh photo of a handwritten equation live!).
   - Show raw LaTeX preserving `2x = 10 - 6` -> SymPy catches error -> Socratic hint.
4. **Action 3 — Moldovan Romanian BAC Check (~12s):**
   - Paste `"În rezultat, Bacovia este un poet romantic din secolul XVIII care scrie despre folclorul popular pe spețele instituției."`
   - Show instant `<1 ms` norm flags (`în rezultat`, `folclorul popular`, `pe spețele`) + Socratic literary feedback from `gemma4:12b`.
5. **Action 4 — Live Sovereignty & Benchmark Telemetry (`GET /api/metrics` + `GET /api/benchmarks`):**
   - Show live `foreign_api_calls: 0`, `local_hosting_cost_eur: 0.0`, `answer_leaks_blocked`, `estimated_foreign_api_usd_saved`, and `location: Republic of Moldova`.
   - *Optional power move:* If presenting directly from the laptop (`localhost`), toggle Wi-Fi OFF for 10 seconds and run `/api/check-math` + `/api/hint` completely offline!
- **Backup Plan (if Wi-Fi/tunnel hiccups in the venue):** Switch frontend `API_BASE_URL` to `http://127.0.0.1:8080` on the demo laptop — **works 100% offline with zero internet!**

### SLIDE 7 — Feasibility & Deployment: On-Site vs. Local Moldovan Cloud (7:30–8:30)
*(Directly answers Mentor Note #3 `How to run -> on site / on cloud`, `Government`, `$, GPU`, and 12 pts Feasibility)*
- **Hardware & Real Moldova Pricing (Verified Locally):**
  - **Tier 1 — On-Site School (120 exam students):** One €1,100 mini-PC/laptop (`Core Ultra 7` or `RTX 3090/4090`) in the school computer lab -> **€1,172 Year 1** (€72/yr power after) vs **€3,672/yr** foreign APIs (**saves €2,500 in Year 1**).
  - **Tier 2 — District / Raion Server in Chișinău (1,500 students):** Verified `IPHOST` Chișinău ISO 27001 DC bare-metal `NVIDIA A40 48GB` at ~€785/mo (**€9,420/yr**) vs **€45,900/yr** foreign APIs (**~5× cheaper, data stays in Moldova**).
  - **Tier 3 — National 9th-Grade Cohort (~30,000 students):** 10 Chișinău GPU nodes (~€94,200/yr) vs **€918,000/yr** foreign APIs (**~10× cheaper**).
- **Credible Owner & Rollout:**
  - Pilot with 3–5 Moldovan lyceums (Zero CAPEX using existing lab PCs + `gemma4:e4b`/`12b`).
  - Scale via **Ministry of Education & Research (MEC)** / **ANCE** + **Moldova Innovation Technology Park / UTM** as national sovereign education infrastructure.

### SLIDE 8 — Sustainability, Impact & Honest Trade-Offs (8:30–9:45)
*(Covers 8 pts Sustainability + 10 pts Impact + 10 pts Presentation clarity)*
- **Long-Term Sustainability (Prototype -> Lasting Product):**
  - **Zero Vendor Lock-In:** OpenAI-compatible `/v1/*` + Ollama runtime means swapping to European `ministral-3:8b` or future open models (e.g. `Apertus 2.0`, `Gemma 5`, `OpenLLM-Ro`) takes **1 environment variable**.
  - **Annual Curriculum Maintenance:** When ANCE updates 9th/12th-grade exams, teachers update open JSON/Markdown textbooks and re-index RAG chunks — **zero ML retraining required**.
  - **Maintainers:** Open-source core maintained by UTM CS/AI student lab + MEC digital education unit.
- **Potential Impact in Moldova:**
  - Equalizes exam prep across ~30,000 9th-grade and ~18,000 12th-grade students nationwide, especially in rural districts without tutors or reliable fiber internet.
  - Keeps 100% of minors' educational data and handwriting inside Moldova (GDPR / local privacy compliant by design).
- **Honest Risks & Trade-Offs (Jury Loves Honesty!):**
  1. *Single-laptop GPU throughput limit:* A €1,100 laptop serves ~2–4 concurrent LLM requests cleanly (`9–41s` queued), which is great for 1–5 students or a teacher station, while a full school/district needs 1× RTX 4090 or Chișinău `A40 48GB` node.
  2. *Printed tiny-font PDF scans:* `gemma4:12b` gets `100%` on large handwritten photos but `50%` on tiny compressed PDF scans — solved cleanly because textbook statements live in structured text/RAG while OCR is used for student handwriting.
  3. *Open-weight upstream risk:* Even if Google stops releasing Gemma, frozen Apache 2.0 weights keep running offline forever, and `ministral-3:8b` (EU) is already verified as a drop-in backup.

---

## PART 3: COMPLETE JURY Q&A BANK (12 TOUGH QUESTIONS & CRISP ANSWERS)

1. **"Gemma 4 is from Google (US). Isn't that still foreign dependency?"**
   - *Answer:* Sovereignty is about **operational control and cut-off immunity**, not building a 12B foundation model from scratch in 24 hours. `gemma4:12b` is **Apache 2.0 open weights** frozen locally on a Moldovan disk — Google cannot turn it off, reprice it, or see student prompts. And we already benchmarked the European **Apache 2.0 `ministral-3:8b`** (`91.8%` Math, lowest RO tokens `3,734`), switchable via 1 env var (`DEFAULT_MODEL=ministral-3:8b`).
2. **"Why didn't you fine-tune or distill a Romanian model?"**
   - *Answer:* The ТЗ explicitly warns against distilling from closed models because labs ban and block it. Instead of fragile fine-tuning, we proved empirically that **Apache 2.0 `gemma4:12b` + deterministic SymPy + deterministic Moldovan Romanian rules + textbook RAG** raises accuracy from **50% -> 100%** on math & Romanian norms at **€0 training cost**.
3. **"Your PDF originally proposed `Apertus-v1.5-70B` on an RTX 6000 Ada. Why did you pivot to `gemma4:12b`?"**
   - *Answer:* Engineering honesty backed by data! First, `Apertus-v1.5-70B` requires 40+ GB VRAM (expensive in Moldova) and its own authors acknowledged math weaknesses until v2.0. Second, our 5-model benchmark proved that **`gemma4:12b` (8.0 GB)** hits **96.2% on 12th-grade BAC math, 90/100 on 2025 Romanian BAC, and 100% on handwriting OCR** while running on an ordinary **€1,100 laptop** — slashing hardware cost by **5–10×**.
4. **"How do we know your benchmarks aren't cherry-picked or faked?"**
   - *Answer:* Every prompt, raw JSON response from all 5 models, nanosecond Ollama timing, and grading script is right inside `benchmarks/` in our GitHub repo and live at `GET /api/benchmarks`. Anyone on the jury can run `python benchmarks/ablation_proof.py` and `python benchmarks/measure_ro_token_tax.py` on this laptop and reproduce the exact numbers.
5. **"Why did you benchmark 12th-grade BAC textbooks if the original pitch targeted 9th-grade exams?"**
   - *Answer:* Stress-testing on the **harder** 12th-grade Real Profile BAC (integrals, volumes of revolution, Newton's binomial, Bacovia/Blaga/Vieru) proves massive headroom — if `gemma4:12b` + SymPy gets **96.2%–100%** on 12th-grade BAC, 9th-grade *gimnaziu* algebra/geometry is trivial for it, and the same platform naturally covers both national Moldovan exams!
6. **"Why did your generic-vs-tutor test show only 20% generic leak instead of 100%?"**
   - *Answer:* Honest measurement: `gemma4:12b` naturally explains step-by-step and sometimes ran out of the 250-token test cap before printing the final line on harder integrals, while leaking `x = 8` immediately on linear algebra. More importantly, **our Sovereign Tutor leaked 0.0% across all tests** AND has a deterministic **code-level Anti-Leak Guard** that catches and regenerates any slip automatically.
7. **"What happens if a student injects Python code into `/api/check-math`?"**
   - *Answer:* Blocked in `<5 ms`. `math_checker.py` strips `__builtins__`, regex-blocks dunders/attributes/brackets/quotes, blocks CPU-DoS giant exponents (`9**9**9`), validates `isinstance(expr, sp.Basic)` (catching prose-with-commas tuples), and is covered by automated security tests in `tests.py`.
8. **"How fast does it feel for a real student?"**
   - *Answer:* Math checking (`40 ms`) and live Romanian norm underlining (`0.3 ms`) are instantaneous. For AI hints, streaming Time-To-First-Token is **`1.33 seconds`** on this laptop iGPU (`7.5s` full response), and `POST /api/warmup` eliminates cold-start lag.
9. **"What if 30 kids in a classroom hit the server simultaneously?"**
   - *Answer:* We actually load-tested **25 concurrent students**: SymPy handled all 25 in **`267 ms`** (`p95 = 194 ms`) and Romanian norm checks handled all 25 in **`207 ms`** (`p95 = 178 ms`) on CPU. Simultaneous GPU LLM hints pass through an async `GPU_SEMAPHORE(2)` queue (`4/4` OK, `0` OOM). For a whole school/district, the exact same code scales onto a single €785/mo Chișinău `A40 48GB` server.
10. **"What if the primary model crashes or a rural school only has an old 8 GB PC?"**
    - *Answer:* Automatic fallback in `server.py` switches seamlessly to `gemma4:e4b` (6.6 GB, `27 tok/s`), and both deterministic verifiers (`SymPy` + `romanian_checker.py`) run on any CPU with **85 MB RAM** and zero GPU.
11. **"Doesn't the Cloudflare Tunnel depend on a US company?"**
    - *Answer:* Only for convenient hackathon remote access between teammates' laptops! On a school LAN or Chișinău datacenter (`IPHOST`/`AlexHost`), students connect directly to the local IP/domain (`http://192.168.x.x:8080` or `tutor.scoala.md`) with **zero Cloudflare and zero external internet** — it works completely offline.
12. **"How do you prevent hallucinations in Romanian essays if you don't have SymPy for literature?"**
    - *Answer:* Two layers: (1) Deterministic `romanian_checker.py` catches concrete BAC norm, calque, paronym, pleonasm, and cacophony errors at **100% accuracy in `0.3 ms`**; (2) Textbook RAG injects official 2025 MEC textbook passages (`rag_chunks`) so literary dates/facts are grounded (in our benchmark, factual accuracy jumped to **100% across all 4 models** once the textbook snippet was provided).
