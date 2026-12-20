# 10-Minute Jury Defense & Presentation Playbook (100/100 Rubric Map)

> Aligned with: **Official Ð¢Ð— (100 pts)** + **Mentor's Handwritten Notes** (`1. Idea <-> Challenge`, `2. Independent AI + RO quality + concrete tests`, `3. On-site vs Cloud`, `Government / $ / GPU`, `Implementable, Presentable, Concrete`) + **Organizer Voice Briefings** (no *"trust me, bro"*, private GitHub by **08:30 AM**, commits from all members, 2-3 sentence README intro, 10-minute pitch).

---

## 0. Urgent Checklist Before 08:30 AM & Before Going on Stage

- [ ] **GitHub (Deadline 08:30 AM):**
  - Push backend (`server.py`, `math_checker.py`, `romanian_checker.py`, `tests.py`, `API_DOCS.md`, `README.md`, `requirements.txt`, `.gitignore`, `benchmarks/`) into the **private team GitHub repo**.
  - Confirm **`.api_key` and `.venv/` are NOT committed** (protected by `.gitignore`).
  - Confirm **every team member has real commits** in the git history and **mentors + jury are added as collaborators**.
  - Confirm root `README.md` starts with a crisp **2-3 sentence summary** + exact run & reproduction commands.
- [ ] **10 Minutes Before Stage:**
  - Plug laptop into power (High Performance power mode, disable sleep!).
  - Call `POST /api/warmup` (takes ~5s once) -> locks `gemma4:12b` into Vulkan GPU VRAM for **180 minutes** -> **0s cold start on stage!**
  - Have `handwriting_1_1797712524334.jpg` (or a real fresh photo taken in front of the jury!) ready to upload.

---

## 1. Exact 10-Minute Presentation Script (Mapped to Rubric Points)

### Minute 0:00 â€“ 1:15 | The Narrow Problem & Moldova Reality *(20 pts Relevance + Mentor #1)*
- **Hook:** *"Moldovan 9th- and 12th-grade students face misaligned study vs. national ANCE/BAC exams. Generic foreign AI chatbots fail them twice: pedagogically (they give away answers and hallucinate math) and strategically (big US labs can cut access or reprice overnight, and charge a **+43.2% Romanian token tax** â€” we measured it: 441 tokens in Romanian vs. 308 in English for the exact same 10 Moldovan exam prompts)."*
- **Narrow Focus:** *"We did NOT try to solve AI for the whole country. We built a working, sovereign **Moldovan Exam Coach (Math + Romanian)** that runs 100% locally on an ordinary laptop with **â‚¬0 cloud cost**."*

### Minute 1:15 â€“ 4:45 | LIVE UNSTAGED DEMO *(25 pts Live Demo â€” Biggest Single Bucket!)*
Do **4 crisp live actions**, zero pre-recorded videos:
1. **Attempt-First + Deterministic SymPy Step Locator (`<40 ms`):**
   - Student submits `2x - 6 = 10` -> `2x = 10 - 6 => x = 2`.
   - Backend highlights **Step #2 (`2x = 10 - 6`)** deterministically (`0%` hallucination, `0` GPU tokens) and unlocks **Level 1 Hint** in pure Romanian (`gemma4:12b`, ~5-8s) **without leaking `x = 8`** (backed by code-level Anti-Leak Guard).
2. **Handwritten Notebook Photo -> OCR -> SymPy -> Hint (`~20 s`):**
   - Upload a real photo of a squared-grid notebook (or take one live on stage!).
   - Show the raw LaTeX OCR preserving the student's actual mistake -> SymPy catches it -> Socratic hint in Romanian.
3. **Romanian BAC Norm Linter + Socratic Essay Coach:**
   - Paste a Moldovan student sentence with local traps (`"ÃŽn rezultat, autorul face concluzie despre folclorul popular pe speÈ›ele instituÈ›iei"`).
   - Instant `<1 ms` deterministic detector flags all traps (`Ã®n rezultat`, `face concluzie`, `folclorul popular`, `pe speÈ›ele`), then `gemma4:12b` gives Socratic BAC feedback without writing the essay.
4. **THE SOVEREIGNTY MIC-DROP (Offline / Local Proof):**
   - Open `GET /api/metrics` (or the UI badge): show **`foreign_api_calls: 0`**, **`local_hosting_cost_eur: 0.0`**, live tokens/savings, and point out: *"This runs locally on this Intel Core Ultra 7 laptop right in front of you â€” unplug the internet and the tutor keeps working."*

### Minute 4:45 â€“ 7:00 | Concrete Benchmarks â€” Zero "Trust Me, Bro" *(15 pts Evidence + Mentor #2b-c)*
Show **2 clean charts/tables** (all data reproducible in `benchmarks/` and live at `GET /api/benchmarks`):
1. **5 Open-Weight Apache 2.0 Models Tested Across 228 Cases (2023 Math + 2025 Romanian + Handwriting):**
   - **`gemma4:12b` (8.0 GB):** #1 Math (`96.2%`, 8/8 BAC), #1 Romanian (`90.0/100`, +15.5 pts over #2), #1 Handwriting OCR (`100%`, 2Ã— faster than Qwen).
   - **`gemma4:e4b` (6.6 GB):** #2 overall, 2Ã— faster (`27 tok/s`), automatic offline fallback for weak school PCs.
   - **`ministral-3:8b` (6.0 GB):** Lowest Romanian prompt tokens (`3,734`), clean European drop-in alternative.
   - **`qwen3.5:9b` (6.6 GB):** Great formula OCR (`100%`), but dropped to #4 on Romanian (`66.5/100` â€” suggested `"Vream"` instead of `"Voiam"`).
   - **`gemma4:e2b` (4.5 GB):** Negative baseline (`66/100`, broke on Russian jailbreak) â€” proves empirically why 4B-12B is the real quality floor.
2. **Before vs. After Hybrid Ablation Proof (40 extra cases = 268 total):**
   - **Math Grading:** Raw `gemma4:12b` = **50% (`2,488 ms`)** (accepted `19*23=447` as correct, rejected Moldovan `8354,4 lei`!) -> Our SymPy Engine = **100% (`40.3 ms`, 62Ã— faster, 0 GPU tokens)**.
   - **Romanian BAC Traps:** Raw `gemma4:12b` = **50% (`3,060 ms`)** -> Our Deterministic Checker = **100% (`0.29 ms`, >10,000Ã— faster, 0 GPU tokens)**.
   - **Handwriting Grading:** Direct VLM without SymPy = **33.3%** -> `OCR -> SymPy` = **100%**.
   - **Romanian Token Tax:** Measured **+43.2%** more tokens in RO vs EN (`441` vs `308`) â€” proving why deterministic short-circuiting & concise hints save massive compute.

### Minute 7:00 â€“ 9:00 | Feasibility, On-Site vs. Cloud, & Sustainability *(12 + 8 + 10 = 30 pts + Mentor #3)*
- **Hardware & Deployment Tiers (Mentor's `On-Site vs. Cloud` + `Government / $ / GPU`):**
  - **On-Site (1 Moldovan School, 120 exam students):** One â‚¬1,100 mini-PC/laptop (`Ultra 7` or `RTX 3090/4090`) + â‚¬6/mo power = **â‚¬1,172 Year 1** (â‚¬72/yr after) vs. **â‚¬3,672/yr** for foreign commercial APIs (**â‚¬2,500 saved in Year 1**).
  - **Local Moldovan Cloud (1 District / 1,500 students):** One verified ChiÈ™inÄƒu bare-metal server (`IPHOST` ISO 27001 DC, `A40 48GB` at ~â‚¬785/mo = **â‚¬9,420/yr**) vs. **â‚¬45,900/yr** foreign APIs (**~5Ã— cheaper, data never leaves ChiÈ™inÄƒu**).
  - **National 9th-Grade Cohort (~30,000 students):** 10 local ChiÈ™inÄƒu GPU nodes (~â‚¬94k/yr) vs. **~â‚¬918k/yr** foreign APIs (**~10Ã— cheaper**).
- **Credible Owner & Sustainability:**
  - **Owner:** Ministry of Education & Research (MEC) / ANCE + local high schools / UTM CS student lab maintainers.
  - **Open Data & Maintenance:** Rubrics & student progress stay in local open JSON/SQLite; textbooks update annually by re-indexing RAG chunks; model weights swap via a single env var (`DEFAULT_MODEL=ministral-3:8b`).
- **Honest Risks & Mitigations:**
  1. *Model release dependency:* Apache 2.0 weights remain frozen on Moldovan disks forever + OpenAI `/v1/*` interface lets us swap to European `ministral-3:8b` in 1 config line.
  2. *Weak school hardware:* Automatic fallback to `gemma4:e4b` (6.6 GB) + `<40 ms` deterministic SymPy/Romanian checkers that work even on a 10-year-old CPU without GPU.
  3. *Student jailbreaks / answer fishing:* Proven 100% blocked on `gemma4:12b` + code-level `answer_leaked_in_hint` post-generation guardrail.

### Minute 9:00 â€“ 10:00 | Crisp Close
- *"Working locally today. 268 reproducible benchmarks. 100% Apache 2.0 + deterministic Python. Zero foreign API dependence. Ready for your questions."*

---

## 2. Killer Answers to Tough Jury Questions (Q&A Cheat Sheet)

1. **"Wait â€” Gemma 4 is made by Google (US). How is that sovereign?"**
   - *"Sovereignty means nobody can turn off our service, reprice it, or inspect student data tomorrow. `gemma4:12b` is **Apache 2.0 open weights** running offline on Moldovan silicon â€” even if Google vanished tomorrow, the frozen weights keep running forever. Better yet, we already benchmarked the European **Apache 2.0 `ministral-3:8b`** (`91.8%` math, lowest Romanian token count `3734`), and switching to it takes **one environment variable** with zero code changes."*
2. **"Why didn't you fine-tune or distill your own Romanian model?"**
   - *"Distilling from closed US models violates the spirit and rules of sovereignty (labs actively block it). Instead of burning scarce Moldovan GPUs on fragile fine-tunes, we proved empirically that **Apache 2.0 `gemma4:12b` + deterministic SymPy + deterministic Romanian BAC rules + textbook RAG** jumps from 50% -> 100% on math and Romanian norms at **â‚¬0 training cost**."*
3. **"What happens if 30 students in a classroom hit your laptop at the exact same second?"**
   - *"Two defenses: first, `/api/check-math` (`40 ms`) and `/api/evaluate-romanian?norm_only=true` (`0.3 ms`) run on CPU without touching the GPU, handling hundreds of requests/sec. Second, LLM calls pass through an async `GPU_SEMAPHORE(2)` queue so requests wait cleanly instead of crashing VRAM. For an entire school/district, the exact same Docker/FastAPI container moves onto a single â‚¬785/mo ChiÈ™inÄƒu `A40 48GB` server serving dozens of concurrent streams."*
4. **"Can a clever student hack SymPy with Python code injection?"**
   - *"No â€” we hardened `math_checker.py` with empty `__builtins__`, regex blocks on dunders/attributes/brackets, and giant-exponent CPU DoS guards (`9**9**9`), verified by automated security assertions in `tests.py`."*

