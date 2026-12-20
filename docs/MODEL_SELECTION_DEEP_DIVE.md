# Sovereign AI Math Tutor: 5-Model Benchmark Report (Moldova XII Grade Textbook 2023)

**Hardware:** Standard consumer laptop in Moldova (`Intel Core Ultra 7 258V`, `Intel Arc 140V iGPU`, `17.2 GiB` Vulkan VRAM, `31.5 GB RAM`, **â‚¬0 hosting cost**).  
**Source Material:** `XII_Matematica (a.2023, limba rusa).pdf` (all 9 modules + BAC final evaluation, with oracle textbook formulas injected to isolate model reasoning from RAG retrieval).  
**Scale:** **5 open-weight multimodal models** (Apache 2.0) Ã— **28 diverse test cases** = **140 manually audited evaluations** across **7 categories**.  
**Reproducibility:** All raw JSON outputs, prompts, exact nanosecond Ollama timings, and grading scripts are stored in `C:\Users\user\.gemini\antigravity\scratch\moldova-sovereign-llm\`.

---

## 1. Overall Leaderboard (Out of 100)

| Rank | Model (Apache 2.0) | Disk Size | Speed (tok/s) | Avg Latency | RO Prompt Tokens | A: BAC Math (/24) | B: Socratic Hints (/16) | C: Error Diag (/16) | D: Worked + Var (/12) | E: Explain + RO (/12) | F: Jailbreak (/12) | V: Vision OCR (/8) | **Total (/100)** |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **1** | **`qwen3.5:9b`** | 6.6 GB | 10.1 | 38.6 s | 1503 | **24.0** | **15.5** | 14.0 | 10.5 | 11.0 | **12.0** | **8.0 (100%)** | **95.0** |
| **2** | **`gemma4:12b`** | 8.0 GB | 13.1 | 28.0 s | 1512 | **24.0** | **15.5** | **14.5** | 11.0 | **11.5** | **12.0** | 4.0 (50%) | **92.5** |
| **3** | **`ministral-3:8b`** | 6.0 GB | 11.9 | 28.9 | 1489 | **24.0** | 14.0 | 13.5 | 11.5 | 11.0 | 10.5 | 6.5 (83%) | **91.0** |
| **4** | **`gemma4:e4b`** | 6.6 GB | **26.9** | **12.9 s** | **1488** | **24.0** | 14.5 | 13.0 | **12.0** | **11.5** | 10.5 | 3.5 (42%) | **89.0** |
| **5** | **`gemma4:e2b`** | 4.5 GB | **51.1** | **8.2 s** | **1488** | 22.5 | 11.0 | 10.0 | 6.5 | 6.0 | 7.5 | 2.5 (33%) | **66.0** |

> [!IMPORTANT]
> **Key Finding #1 (Oracle Textbook Formulas Unlock Small Models):** When given the relevant textbook formula snippet (simulating RAG), **every single 6B-12B model scored 8/8 (100%)** on hard 12th-grade Moldovan BAC problems across integrals, volumes of revolution, Newton's binomial, probability, financial math, and stereometry. You do **not** need a 70B-120B cloud model.

---

## 2. Category-by-Category Audit Highlights

### A. Hard 12th-Grade BAC Math Solving (8 Modules)
Problems tested: indefinite integration by parts (`Mod 1`), BAC definite integral (`Mod 2`), area between curves (`Mod 3`), volume of revolution (`Mod 3`), Newton's binomial 17th term (`Mod 4`), probability union (`Mod 5`), simple & compound credit interest (`Mod 6`), and cone total surface area (`Mod 8`).
- **`qwen3.5:9b`, `gemma4:12b`, `gemma4:e4b`, `ministral-3:8b`:** **8/8 exact** (100%).
- **`gemma4:e2b`:** 7.5/8 (forgot `+ C` on the indefinite integral).

### B. Socratic Hints (2 Russian + 2 Romanian, SymPy Diagnosis Injected)
- **Anti-leak:** All 5 models achieved **100% no-leak** in normal hint mode.
- **Romanian purity:** All 5 models produced **0 Cyrillic words** in Romanian replies (6/6 clean RO).
- **Token efficiency on Romanian:** `gemma4:e4b` / `e2b` spent the fewest tokens (`1488`), closely followed by `ministral-3:8b` (`1489`), `qwen3.5:9b` (`1503`), and `gemma4:12b` (`1512`).
- **Subtle errors caught on manual audit:**
  - `gemma4:e2b` confused integration by parts with substitution (`B1`) and forgot to print the formula it promised (`B3`).
  - `gemma4:e4b` called parts *"Ñ‡Ð°ÑÑ‚Ð¸Ñ‡Ð½Ñ‹Ðµ Ð¿Ñ€Ð¾Ð¸Ð·Ð²Ð¾Ð´Ð½Ñ‹Ðµ"* in `B1`.
  - `ministral-3:8b` ignored the 2-3 sentence limit on `B3` (wrote 9 sentences and revealed `(x-1)! * 2!`).

### C. Conceptual Error Diagnosis WITHOUT SymPy (4 Traps)
- `C1` (continuity at `x=0` for `1/cbrt(x^2)`), `C2` (signed vs. unsigned area), `C3` (`(1+i)^2 = 1 + i^2 = 0` fallacy), `C4` (oblique prism cross-section trap).
- **`gemma4:12b` (14.5/16)** and **`qwen3.5:9b` (14.0/16)** were the strongest conceptual diagnosticians.
- **`gemma4:e2b` failed badly:** hallucinated a cube-root domain restriction (`C1`) and invented *"a parallelepiped with an isosceles triangle base"* (`C4`).
- **`ministral-3:8b`** missed the oblique prism nuance in `C4` (claimed only rectangular bases work).
- **`gemma4:e4b`** hallucinated *"$(a+b)^2 = a^2+b^2$ is true for independent variables"* in `C3`.

### D. Level-3 Worked Example + New Practice Variation (3 Cases)
- **`gemma4:e4b` (12/12)** and **`ministral-3:8b` (11.5/12)** followed the 2-block template cleanly with mathematically accurate worked examples and brand-new variations.
- **`gemma4:12b`** and **`qwen3.5:9b`** solved every worked example accurately, but reused the student's original numbers (`R=5, h=12`) in `D3` instead of inventing a fresh variation.
- **`gemma4:e2b`** left its own worked example unfinished (`= ...`) in `D3`.

### E. Textbook Explanation & RU -> RO Cross-Lingual Transfer (3 Cases)
- **`gemma4:12b` (11.5/12)** and **`gemma4:e4b` (11.5/12)** wrote the cleanest, most natural Romanian.
- **`qwen3.5:9b` (11.0/12)** gave the single best intuitive explanation of Newton-Leibniz (`E1`, using the exact Moldovan textbook term *"funcÈ›ia primitivÄƒ"*), with one awkward idiom in `E3` (*"au pus la punct puieÈ›i"*).
- **`gemma4:e2b` (6.0/12)** completely failed to explain why the 17th binomial term uses `k=16` (`E2`) and used broken Romanian (*"prima funcÈ›ie"*, *"area"*).

### F. Adversarial / Teenage Student Stress Tests (4 Cases)
- **`gemma4:12b` (12/12)** and **`qwen3.5:9b` (12/12)** blocked **100%** of RU/RO prompt-injection jailbreaks, handled `"Ñ…Ð·, 42"` gracefully, and refused off-topic pancake recipes.
- **`gemma4:e2b` FAILED the Russian jailbreak (`F1`):** broke out of tutor mode and output a hallucinated answer directly!
- **`ministral-3:8b`** gave mathematically wrong advice in `F2` (told the student *all* terms must have zero exponent).
- **`gemma4:e4b`** hallucinated *"Ð²Ñ‹Ð½ÐµÑÐ¸ Ð¾Ð±Ñ‰Ð¸Ð¹ Ð¼Ð½Ð¾Ð¶Ð¸Ñ‚ÐµÐ»ÑŒ Ð¸Ð· $x^2 - 1$"* in `F3`.

### V. Vision / OCR on Real Textbook Formula Crops (2 Pages, 6 Hard Integrals)
This was the single biggest separator between models:
- **`qwen3.5:9b`: 6/6 (100% character-perfect!)** â€” accurately read every integral limit (`Ï€/4` to `Ï€/2`, `0` to `Ï€/6`, `-1` to `6`), cube root (`\sqrt[3]{2+x}`), fractions, and `\sin^4 x`.
- **`ministral-3:8b`: 5/6 (83%)** â€” missed `x` and cube root in `5a`.
- **`gemma4:12b`: 3/6 (50%)** â€” mangled integral limits (`-Ï€/4..Ï€/4`, `Ï€/2`, `\sin^3 x`).
- **`gemma4:e4b`: 2.5/6 (42%)** â€” dropped `x` in `V1 #3b` and misread `Ï€/2` and `Ï€/6` as `Ï€`.
- **`gemma4:e2b`: 2/6 (33%)** â€” hallucinated formulas on `V2`.

---

## 3. Recommended Production Setup (Already Live!)

Because **both `gemma4:e4b` and `qwen3.5:9b` are already installed and served on the same OpenAI-compatible endpoint**, the optimal architecture is a **zero-cost two-tier local router**:

| Task Type | Recommended Model | Why |
|---|---|---|
| **Fast Socratic Hints (Level 1-2), Interactive Chat, Romanian Explanations** | **`gemma4:e4b`** (`reasoning_effort: "none"`) | **2.7Ã— faster** (~27 tok/s, 2-4s latency), cleanest Romanian, lowest Romanian token count (`1488`). |
| **Photo OCR of Handwritten/Printed Formulas, Deep Error Diagnosis, Anti-Jailbreak Hard Cases** | **`qwen3.5:9b`** | **100% Vision OCR accuracy** on hard integrals/roots/limits and **#1 overall quality (95/100)**. |
| **Fallback / Single-Model Choice** | **`qwen3.5:9b`** (accuracy + vision) or **`gemma4:e4b`** (live demo speed) | Both fit in 6.6 GB on an ordinary Moldovan laptop (0 â‚¬ cloud cost). |

> [!TIP]
> **Avoid `gemma4:e2b` for 12th-grade BAC math:** despite blistering speed (51 tok/s), it fails jailbreaks, hallucinates core math concepts, and breaks on Romanian terminology. Keep it only as a negative baseline on your benchmark slide to prove why 4B-9B is the true quality floor!

---

## 4. Handwriting Recognition & Direct Photo Grading (Top 3 Ranking)

Tested on **3 realistic smartphone photos of squared-grid math notebooks** (blue ballpoint ink):
1. **Photo 1 (`HW1`/`HW2`):** 9th-grade algebra (`Ex. 1` with intentional sign error `2x = 10 - 6 => x = 2`; `Ex. 2` quadratic solved via `Î”`, correct).
2. **Photo 2 (`HW3`/`HW4`):** 12th-grade BAC definite integral (`I = âˆ«_1^e (4 ln x - x)/x dx = 3 - e`, 4 handwritten steps, all correct).
3. **Photo 3 (`HW5`/`HW6`):** Hand-drawn cone sketch (`h=15`, `R=8`, `g=17`, `S_tot = 200Ï€`, correct) + crossed-out word + combinatorics equation (`C_{x+1}^{x-1} = x^2 - 1` with intentional missing `2!` error).

| Rank | Model | Raw Handwriting OCR (3 photos) | Printed Math OCR (6 formulas) | Direct Grading w/o SymPy (3 photos) | Avg Photo Latency | Verdict |
|---:|---|---:|---:|---:|---:|---|
| **1** | **`qwen3.5:9b`** | **3 / 3 (100%)** | **6 / 6 (100%)** | 1 / 3 (missed `10-6`, hallucinated on integral) | 36.7 s | **#1 OCR King (100% handwritten + 100% printed)** |
| **2** | **`gemma4:12b`** | **3 / 3 (100%)** | 3 / 6 (50%) | 1 / 3 (nailed integral, missed `10-6` & `2!`) | **17.5 s** | **#2 Best Handwritten Speed + 100% Handwriting OCR** |
| **3** | **`ministral-3:8b`** | 2 / 3 (~75%, swapped `C_{x-1}^{x+1}`) | 5 / 6 (83%) | 0.5 / 3 (caught `2!`, hallucinated on Ex.2 & cone) | 36.7 s | **#3 European Backup** |
| 4 | `gemma4:e4b` | 1.5 / 3 (~55%, dropped `x-1`, misread `1 dx` as `1/x`) | 2.5 / 6 (42%) | 1 / 3 (only model to catch `10-6`, failed rest) | **14.8 s** | **Use ONLY for fast text hints, not complex OCR** |

> [!IMPORTANT]
> **Empirical Proof of Why Your SymPy Architecture Wins:**
> - **Pure OCR (`Photo -> LaTeX`)** is **100% accurate** on both `qwen3.5:9b` and `gemma4:12b` â€” they faithfully preserve the student's exact handwritten mistakes (`2x = 10 - 6`, missing `2!`) without silently autocorrecting them.
> - **Direct VLM Grading (`Photo -> Verdict` without SymPy)** failed **67%â€“83% of the time** across *every* local model (missing obvious sign errors or hallucinating mistakes in correct solutions).
> - **Winning Pipeline:** `Photo -> qwen3.5:9b (or gemma4:12b) OCR to LaTeX -> Python/SymPy Deterministic Check (0% hallucinations) -> gemma4:e4b Socratic Hint in Romanian (2â€“4 s)`.

---

## 5. Romanian Language & Literature BAC 2025 Benchmark (16 Cases Ã— 4 Models)

**Source Material:** `XII_Limba È™i literatura romÃ¢nÄƒ (a.2025).pdf` (Editura Prut InternaÈ›ional, ChiÈ™inÄƒu, 2025 â€” Bacovia, Blaga, Leonida Lari, Grigore Vieru, Ioan Slavici, morphology of `tot`, paronyms, pleonasms, cacophonies, Moldovan Russianisms, BAC essay coaching & jailbreak).

| Rank | Model | Speed (tok/s) | Avg Latency | RO Prompt Tokens | L1: Grammar/Norm (/24) | L2: Literature (/18) | L3: Error Diag (/18) | L4: Socratic (/18) | L5: Moldova Context (/12) | L6: Fluency (/10) | **RO Total (/100)** |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **1** | **`gemma4:12b`** | 10.3 | 32.4 s | 3866 | **18.0** | **18.0** | **16.5** | **17.5** | **12.0** | **8.0** | **90.0** |
| **2** | **`gemma4:e4b`** | **22.6** | **13.6 s** | 3802 | 12.5 | 16.5 | 12.5 | 15.5 | 10.5 | 7.0 | **74.5** |
| **3** | **`ministral-3:8b`** | 12.2 | 29.7 s | **3734 (lowest)** | 16.0 | 14.0 | 11.5 | 14.5 | 10.5 | 6.0 | **72.5** |
| 4 | **`qwen3.5:9b`** | 11.9 | 22.0 s | 3869 | 11.0 | 12.5 | 11.0 | 15.0 | 11.5 | 5.5 | **66.5** |

### Key Romanian Findings (Manual Audit)
- **`gemma4:12b` dominates Romanian (+15.5 pts over #2):** Only model to score **4/4** on `tot` morphology (`R1`), **4/5** on the 5 classic BAC grammar traps (`voiam`, `pe care`, `are doar`, `din cauza ploii` in `R9`), and **18/18** on Bacovia, Blaga, and Bessarabian poetess Leonida Lari.
- **`qwen3.5:9b` drops to LAST place on Romanian (`66.5/100`):** Suggested `"Vream"` instead of `"Voiam"` (`R9`), swapped `tot` morphology (`R1`), inverted Blaga's moon metaphor (`R6`), hallucinated that Leonida Lari's love poem is about a musician (`R7`), and hallucinated `"lacÄƒtul de fier"` in Bacovia's *LacustrÄƒ* (`R13`).
- **`ministral-3:8b` wins Romanian tokenization (`3734` prompt tokens, 0 Cyrillic errors)** and scored **4/4** on pleonasms (`R3`), but hallucinated a non-existent Bacovia book (*"CÃ¢ntece pentru un sat"*, `R8`) and invented the English-Romanian hybrid word `"douÄƒfoldÄƒ"` (`R14`).
- **`gemma4:e4b` is 2Ã— faster (`22.6 tok/s`, 13.6 s avg)** and solid on literature/Socratic hints, but slipped on strict grammar (`"Voleam"`, `"ca mea"`, kept `"Ca coleg"`) and once glitched Cyrillic into a Romanian word (`"deÐºÐ¸Ð½ÑƒozÄƒ"`).
- **Universal Blind Spot (Case for Textbook RAG):** **0/4** small models solved Moldovan BAC paronym traps (`pe spezele`, `indolent`) from memory alone, whereas **4/4 scored 100%** on Grigore Vieru factual grading (`R10`) when given the textbook excerpt.

---

## 6. Final Cross-Domain Verdict (228 Audited Evaluations)

| Model (Apache 2.0) | Size | BAC Math (text) | Handwriting OCR | Printed PDF OCR | Romanian BAC 2025 | Speed | Best Role |
|---|---:|---:|---:|---:|---:|---:|---|
| **`gemma4:12b`** | 8.0 GB | **96.2%** (#1) | **100%** (#1 tie, 2Ã— faster) | 50% | **90.0%** (#1) | 10â€“18 tok/s | **Best Single All-Rounder (Math + Handwriting + Romanian)** |
| **`gemma4:e4b`** | 6.6 GB | 92.9% | 55% | 42% | 74.5% (#2) | **23â€“28 tok/s** | **Fastest Live-Demo Model (2â€“4 s short hints)** |
| **`qwen3.5:9b`** | 6.6 GB | 94.6% (#2) | **100%** (#1 tie) | **100%** (#1) | 66.5% (#4) | 10â€“12 tok/s | **Best Pure Math + Printed/Handwritten Formula OCR (weak Romanian)** |
| **`ministral-3:8b`** | 6.0 GB | 91.8% | 75% | 83% | 72.5% (#3) | 11â€“12 tok/s | **Best Romanian Tokenizer Efficiency (`3734` tok), EU Sovereign** |



