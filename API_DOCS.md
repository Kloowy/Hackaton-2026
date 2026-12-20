# MOLDOVA SOVEREIGN AI TUTOR API (v3.1) - AI AGENT INTEGRATION SPECIFICATION

> **TARGET READER: AI CODING AGENT (Frontend / Full-Stack / RAG Integrator)**
> This document is the single source of truth for integrating with the **Moldova Sovereign AI Tutor API (v3.1)** covering **ALL official Moldova 9th-grade (*gimnaziu*) ANCE national exams** (`math`, `history`, `romanian`, `romanian_alolingvi`, `russian`) + 12th-grade BAC. Every endpoint path, HTTP method, header, Pydantic constraint, JSON field name, nullability rule, timeout budget, and UI/RAG workflow below matches the running FastAPI production server verbatim. Do NOT guess or invent fields outside this specification.

---

## 0. CONNECTION & ENVIRONMENT CONSTANTS

```env
SOVEREIGN_API_BASE_URL=https://tribute-collapse-taylor-shore.trycloudflare.com
SOVEREIGN_OPENAI_BASE_URL=https://tribute-collapse-taylor-shore.trycloudflare.com/v1
SOVEREIGN_API_KEY=<YOUR_API_KEY>
```

- **Note on Tunnel URL:** `SOVEREIGN_API_BASE_URL` is a Cloudflare Quick Tunnel forwarding to `http://127.0.0.1:8080` on a local GPU machine in Moldova. Always store `SOVEREIGN_API_BASE_URL` and `SOVEREIGN_API_KEY` in environment variables (e.g. `NEXT_PUBLIC_API_BASE_URL` / `VITE_API_BASE_URL` or server-side `.env`) so changing the tunnel URL requires zero code edits.
- **Machine-readable live discovery:**
  - `GET {BASE_URL}/health` -> public JSON server status & installed models (no auth required)
  - `GET {BASE_URL}/api/subjects` -> public catalog of ALL 5 official Moldova 9th-grade ANCE exam tracks (no auth required)
  - `GET {BASE_URL}/api/benchmarks` -> public JSON of all 347 audited evaluations, RO token tax, ablations, & Moldova TCO (no auth required)
  - `POST {BASE_URL}/api/warmup` -> pre-loads `gemma4:12b` into VRAM (`keep_alive: 180m`) for 0s cold-start on stage (requires auth)
  - `GET {BASE_URL}/openapi.json` -> live OpenAPI 3.1 JSON schema (no auth required)
  - `GET {BASE_URL}/docs` -> interactive Swagger UI (no auth required)
  - `GET {BASE_URL}/llms.txt` -> this full specification as plain text (API key masked)

### Authentication (MANDATORY on all `/api/*` and `/v1/*` routes)
Send the API key using **either** header on every `/api/*` and `/v1/*` request:
1. `Authorization: Bearer <SOVEREIGN_API_KEY>` *(preferred, required for OpenAI SDKs)*
2. `x-api-key: <SOVEREIGN_API_KEY>`

Missing or invalid keys return `HTTP 401`:
```json
{
  "detail": "Invalid or missing API key. Pass Authorization: Bearer <API_KEY> or x-api-key."
}
```

### CORS Policy
- `Access-Control-Allow-Origin: *`
- `Access-Control-Allow-Methods: *`
- `Access-Control-Allow-Headers: *`
- `Access-Control-Allow-Credentials: false`
- Browser `fetch()` calls work directly from `localhost` or any deployed frontend domain. **Do NOT set `credentials: "include"`** in browser `fetch()`, because Fetch spec forbids `credentials: "include"` with wildcard `*` CORS origin.

---

## 1. CRITICAL RULES FOR THE CODING AGENT (DO & DO NOT)

1. **CLIENT TIMEOUTS (CRITICAL):** This backend runs an actual local 12B multimodal LLM (`gemma4:12b`) on local Vulkan GPU hardware (`~11-18 tokens/sec`) with a concurrency semaphore of `2`.
   - Set HTTP client timeout to **`>= 5000 ms`** for `/api/check-math` and `/health`.
   - Set HTTP client timeout to **`>= 90000 ms` (90s)** for `/api/hint`, `/api/evaluate-romanian`, `/api/ocr`, `/api/solve-photo`, and `/v1/chat/completions`. Never use a 10s default timeout!
2. **ATTEMPT-FIRST PEDAGOGICAL RULE:** In the UI, the student **MUST submit an attempt** (typed answer/steps or notebook photo) **before** any AI hint button unlocks. Never fetch or show a hint on initial problem load.
3. **CALL `/api/check-math` FIRST FOR TYPED MATH:** When a student submits a typed math answer and `expected` is known, call `POST /api/check-math` (`<35 ms`, 0 GPU cost).
   - If `is_correct === true` (`status === "green"`), celebrate immediately and advance spaced-repetition state. Do **NOT** call `/api/hint`.
   - Only call `POST /api/hint` when `is_correct === false` AND the student clicks "Get Hint (Level 1 / 2 / 3)" (or automatically show Level 1 nudge after a wrong attempt).
4. **NEVER LEAK GROUND-TRUTH ANSWERS IN CLIENT STATE/UI:**
   - On `POST /api/hint` with `level: 3`, the response contains `structured_level3.variation_expected_answer`. Store `variation_expected_answer` in component memory/state ONLY to pass as `expected` into `POST /api/check-math` when the student attempts the follow-up variation. **NEVER render `variation_expected_answer` in visible DOM text!**
5. **IMAGE UPLOAD FORMAT (`JSON + Base64`, NOT `multipart/form-data`):**
   - `/api/ocr` and `/api/solve-photo` accept `Content-Type: application/json` with `"image_base64"` (either raw base64 or a full data URI `"data:image/jpeg;base64,..."`, max string length `15,000,000` chars).
   - **Frontend optimization:** Before converting a smartphone photo to base64 in the browser, downscale it on an HTML `<canvas>` so its longest side is `<= 1600 px` and export as `image/jpeg` quality `0.85`. This cuts upload payload from ~8 MB to ~250 KB and speeds up OCR without losing formula legibility.
6. **DO NOT THRASH VRAM BY ALTERNATING MODELS:**
   - Keep `fast: false` (default `gemma4:12b`, 8.0 GB) for all standard requests so `gemma4:12b` stays resident in GPU VRAM (`keep_alive: 60m`).
   - Only set `fast: true` (`gemma4:e4b`, 6.6 GB) if the user explicitly toggles an "Offline Lite / Low-Spec Mode" globally. Alternating `fast: true` and `fast: false` on consecutive requests forces Ollama to swap weights in and out of VRAM (+10s penalty).
7. **RAG CONTEXT INJECTION SEAM:**
   - Whenever the RAG module retrieves textbook passages/formulas (from the 9th/12th-grade Mathematics or Romanian textbooks), pass them as `rag_chunks: string[]` (up to **6 chunks**, total combined text automatically capped at **6,000 chars** by the server within an `8,192`-token context window).
   - Cross-lingual RAG works out of the box: you MAY pass Russian-language math textbook chunks (`rag_chunks` in Russian) while requesting `lang: "ro"` (hint in Romanian) — `gemma4:12b` transfers formulas accurately into clean Romanian.
8. **RENDER LATEX MATH PROPERLY:**
   - Model outputs (`hint`, `ocr_latex`, `structured_level3.worked_example`) use standard LaTeX math delimiters (`$...$` inline, `$$...$$` or `\[...\]` display). Render them in the frontend with **KaTeX** (`katex` / `react-markdown` + `remark-math` + `rehype-katex`).

---

## 2. COMPLETE TYPESCRIPT CONTRACTS & DROP-IN CLIENT (`sovereignApi.ts`)

Copy this file verbatim into a TypeScript/React/Next.js/Vite project:

```ts
// sovereignApi.ts - Exact TypeScript contracts for Moldova Sovereign AI Tutor API v3.1

export type Subject = "math" | "romanian" | "romanian_alolingvi" | "russian" | "history";
export type RomanianTrack = "native" | "alolingvi";
export type Language = "ro" | "ru";
export type HintLevel = 1 | 2 | 3;
export type MathStatus = "green" | "yellow" | "red";

export type MathErrorType =
  | "none"
  | "sign_error"
  | "factor_of_two_error"
  | "rounding_or_small_arithmetic_error"
  | "constant_offset_error"
  | "step_equivalence_broken"
  | "partial_roots_lost"
  | "incorrect_roots"
  | "incorrect_value"
  | "parse_error_student"
  | "parse_error_expected";

export interface ChatTurn {
  role: "user" | "assistant";
  content: string; // max 4000 chars
}

export interface WrongStepInfo {
  step_index: number; // 1-based index into student_steps
  step_text: string;  // exact equation step where algebraic equivalence first broke
}

export interface CheckMathRequest {
  expected: string;         // max 300 chars. Supports "8", "2; 3", "3 - e", "32/3", "200*pi", "8354.4", "x + 1.3*x = 390", "... + C"
  student_answer: string;   // max 1000 chars. Supports "x = 2", "x1=3, x2=2", "8354,4 lei", "2x = 10 - 6 => x = 2"
  problem?: string;         // max 2000 chars. Pass original problem (important so "+ C" antiderivative detection works!)
  student_steps?: string[]; // max 25 items. Pass line-by-line steps to locate first_wrong_step
}

export interface CheckMathResponse {
  is_correct: boolean;
  status: MathStatus; // "green" = correct, "yellow" = known trap/partial/sign/step error, "red" = wrong/unparseable
  error_type: MathErrorType;
  diagnosis_ro: string;
  diagnosis_ru: string;
  parsed_expected: string | string[] | null;
  parsed_student: string | string[] | null;
  first_wrong_step: WrongStepInfo | null;
  latency_ms: number;
}

export interface RomanianNormFlag {
  category:
    | "norma_verbala"
    | "norma_sintactica"
    | "norma_prepozitionala"
    | "norma_acuzativ"
    | "calc_lingvistic"
    | "paronim"
    | "pleonasm"
    | "cacofonie"
    | "alfabet_chirilic";
  rule: string;
  matched: string;
  explanation_ro: string;
}

export interface RomanianNormReport {
  clean_norm: boolean;
  flag_count: number;
  flags: RomanianNormFlag[];
  missing_diacritics_warning: boolean;
  word_count: number;
}

export interface EvaluateRomanianRequest {
  student_text: string;        // 2..6000 chars
  topic_or_prompt?: string;    // max 2000 chars
  track?: RomanianTrack;       // "native" (RO-language schools) | "alolingvi" (RU/minority schools, CECRL B1 9th-grade exam)
  level?: 1 | 2;               // 1 = short Socratic questions, 2 = 2-block ANCE rubric feedback (never writes full essay)
  textbook_context?: string | null;
  rag_chunks?: string[] | null;
  norm_only?: boolean;         // true = <1ms deterministic grammar/calque/pleonasm check only (no LLM call)
  fast?: boolean;
}

export interface EvaluateRomanianResponse {
  norm_check: RomanianNormReport;
  feedback: string | null;     // null only when norm_only === true
  track: RomanianTrack;
  level: 1 | 2;
  model: string;
  latency_s: number;
  tokens_per_sec: number;
}

export interface EvaluateHistoryRequest {
  student_text: string;        // 2..6000 chars (Subiectul I/II/III answer)
  problem: string;             // max 3000 chars
  lang?: Language;             // "ro" | "ru"
  level?: 1 | 2;               // 1 = Socratic hints, 2 = ANCE rubric breakdown (reasoning + concrete example + paragraphs)
  min_arguments?: number;      // 1..5 (default 3 for ANCE Subiectul III; use 1 for short source items)
  expected_years?: string[] | null;  // e.g. ["1918", "1991"]
  expected_order?: string[] | null;  // e.g. ["C", "A", "D", "B"]
  student_order?: string[] | null;   // e.g. ["C", "D", "A", "B"]
  image_base64?: string | null;      // optional Subiectul I visual source (map/photo/stamp/chart)
  textbook_context?: string | null;
  rag_chunks?: string[] | null;
  rubric_only?: boolean;       // true = <1ms deterministic chronology/dates/rubric check only
  fast?: boolean;
}

export interface EvaluateHistoryResponse {
  rubric_check: {
    rubric_structure_ok: boolean;
    status: MathStatus;
    word_count: number;
    paragraph_count: number;
    expected_min_arguments: number;
    causal_connectors_count: number;
    years_cited: string[];
    chronology_check: Record<string, unknown> | null;
    dates_check: Record<string, unknown> | null;
    issues_ro: string[];
    issues_ru: string[];
  };
  feedback: string | null;
  level: 1 | 2;
  lang: Language;
  model: string;
  latency_s: number;
  tokens_per_sec: number;
}

export interface StructuredLevel3 {
  worked_example: string;            // complete step-by-step worked solution for a DIFFERENT similar problem
  variation_problem: string;         // new follow-up problem for student to solve (contains NO answer)
  variation_expected_answer: string; // HIDDEN ground-truth answer -> pass to /api/check-math to verify student's follow-up!
}

export interface HintRequest {
  subject?: Subject;                 // default "math"
  lang?: Language;                   // default "ro"
  level?: HintLevel;                 // 1 = Guided Question (max 2 sent.), 2 = Formula/Rule (max 3 sent.), 3 = Worked Example + Variation
  problem: string;                   // max 3000 chars
  student_attempt: string;           // max 3000 chars
  expected?: string | null;          // max 300 chars. Enables auto-SymPy check + deterministic code-level Anti-Leak Guard!
  sympy_diagnosis?: string | null;   // pass CheckMathResponse.diagnosis_ro/ru if you already called /api/check-math
  textbook_context?: string | null;  // max 6000 chars
  rag_chunks?: string[] | null;      // up to 6 retrieved textbook chunks
  history?: ChatTurn[];              // up to 12 prior turns for multi-turn tutoring chat
  fast?: boolean;                    // default false (gemma4:12b)
  model?: string | null;
}

export interface HintResponse {
  hint: string; // Markdown + LaTeX string ready to render
  level: HintLevel;
  lang: Language;
  subject: Subject;
  sympy_check: CheckMathResponse | null;
  romanian_norm_check: RomanianNormReport | null;
  structured_level3: StructuredLevel3 | null; // populated when level === 3
  anti_leak_triggered: boolean;               // true if code caught & regenerated a leaked answer
  model: string;                              // "gemma4:12b" | "gemma4:e4b" | "sympy-verified"
  latency_s: number;
  tokens_per_sec: number;
}

export interface OcrRequest {
  image_base64: string; // raw base64 or "data:image/jpeg;base64,...", max 15,000,000 chars
  lang?: Language;      // default "ro"
  model?: string | null;
}

export interface OcrResponse {
  latex: string;   // raw transcription preserving student mistakes
  lines: string[]; // cleaned non-empty lines (code fences stripped)
  model: string;
  latency_s: number;
  tokens_per_sec: number;
}

export interface SolvePhotoRequest {
  image_base64: string;
  problem: string;
  expected?: string | null;
  student_final_answer?: string | null; // optional explicit answer; if omitted, extracted from last math OCR line
  textbook_context?: string | null;
  rag_chunks?: string[] | null;
  lang?: Language;
  level?: HintLevel;
  fast_hint?: boolean; // keep false so gemma4:12b handles both OCR and hint without VRAM swap
}

export interface SolvePhotoResponse {
  ocr_latex: string;
  ocr_lines: string[];
  sympy_check: CheckMathResponse | null;
  hint: string;
  structured_level3: StructuredLevel3 | null;
  models: { ocr: string; hint: string };
  timings_s: { ocr: number; hint: number; total: number };
}

export interface SovereigntyMetricsResponse {
  total_requests: number;
  sympy_checks: number;
  romanian_norm_checks: number;
  llm_calls: number;
  ocr_calls: number;
  fallback_triggers: number;
  answer_leaks_blocked: number;
  prompt_tokens: number;
  completion_tokens: number;
  total_llm_latency_s: number;
  avg_llm_latency_s: number;
  estimated_foreign_api_usd_saved: number;
  local_hosting_cost_eur: number; // always 0.0
  foreign_api_dependency: string; // "none (100% offline-capable)"
}

export class SovereignTutorClient {
  constructor(
    private baseUrl: string,
    private apiKey: string,
  ) {
    this.baseUrl = baseUrl.replace(/\/+$/, "");
  }

  private async request<T>(path: string, init: RequestInit = {}, timeoutMs = 90000): Promise<T> {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeoutMs);
    try {
      const res = await fetch(`${this.baseUrl}${path}`, {
        ...init,
        signal: controller.signal,
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${this.apiKey}`,
          ...(init.headers || {}),
        },
      });
      if (!res.ok) {
        const errText = await res.text();
        throw new Error(`HTTP ${res.status} on ${path}: ${errText}`);
      }
      return (await res.json()) as T;
    } finally {
      clearTimeout(timer);
    }
  }

  checkMath(body: CheckMathRequest) {
    return this.request<CheckMathResponse>("/api/check-math", { method: "POST", body: JSON.stringify(body) }, 10000);
  }

  getHint(body: HintRequest) {
    return this.request<HintResponse>("/api/hint", { method: "POST", body: JSON.stringify(body) }, 90000);
  }

  evaluateRomanian(body: EvaluateRomanianRequest) {
    return this.request<EvaluateRomanianResponse>("/api/evaluate-romanian", { method: "POST", body: JSON.stringify(body) }, 90000);
  }

  evaluateHistory(body: EvaluateHistoryRequest) {
    return this.request<EvaluateHistoryResponse>("/api/evaluate-history", { method: "POST", body: JSON.stringify(body) }, 90000);
  }

  getSubjects() {
    return this.request<Record<string, unknown>>("/api/subjects", { method: "GET" }, 10000);
  }

  ocrPhoto(body: OcrRequest) {
    return this.request<OcrResponse>("/api/ocr", { method: "POST", body: JSON.stringify(body) }, 90000);
  }

  solvePhoto(body: SolvePhotoRequest) {
    return this.request<SolvePhotoResponse>("/api/solve-photo", { method: "POST", body: JSON.stringify(body) }, 120000);
  }

  getMetrics() {
    return this.request<SovereigntyMetricsResponse>("/api/metrics", { method: "GET" }, 10000);
  }

  getBenchmarks() {
    return this.request<Record<string, unknown>>("/api/benchmarks", { method: "GET" }, 10000);
  }

  warmup(fast = false) {
    return this.request<{ status: string; model: string; load_and_eval_s: number; keep_alive: string }>(
      `/api/warmup?fast=${fast ? "true" : "false"}`,
      { method: "POST" },
      60000,
    );
  }
}
```

---

## 3. ENDPOINT-BY-ENDPOINT DETAILED SPECIFICATION

### 3.1 `GET /health` (Public, No Auth)
- **Purpose:** Verify backend & Ollama GPU runtime availability, discover active models.
- **Response (`200 OK`):**
```json
{
  "status": "ok",
  "service": "Moldova Sovereign AI Tutor API",
  "version": "3.0.0",
  "sovereignty": {
    "local_only": true,
    "foreign_api_calls": 0,
    "license": "Apache-2.0",
    "location": "Republic of Moldova"
  },
  "default_model": "gemma4:12b",
  "fast_fallback_model": "gemma4:e4b",
  "installed_models": ["gemma4:12b", "gemma4:e4b"],
  "uptime_s": 142.5,
  "docs_url": "/docs",
  "openai_base_url": "/v1"
}
```

---

### 3.2 `POST /api/check-math` (Deterministic SymPy Verifier)
- **Purpose:** Verify student math answers and locate the exact first broken equation step in `<35 ms` with **0% hallucinations** and **0 LLM GPU usage**.
- **Supported Math Formats (auto-normalized):**
  1. **Numbers, fractions, Moldovan decimal commas & units:** `"8354,4 lei"`, `"4/5"` == `"0,8"`, `"32/3"`.
  2. **Symbolic constants & functions:** `"3 - e"`, `"200*pi"`, `"200π cm^2"`, `"pi^2 / 4"`, `"sqrt(2)"`, `"\frac{\pi^2}{4}"`.
  3. **Variable assignments & multi-step chains:** `"x = 8"`, `"n = 20"`, `"2x = 10 - 6 => 2x = 4 => x = 2"` (automatically extracts final value `2` AND checks intermediate steps!).
  4. **Multi-root sets (order-independent):** When `expected` is `"2; 3"` (or `"{2, 3}"`), `"x1 = 3, x2 = 2"` returns `status: "green"`. Submitting only `"x = 2"` returns `status: "yellow"`, `error_type: "partial_roots_lost"`.
  5. **Algebraic equation equivalence:** When `expected` is `"x + 1.3*x = 390"`, `"2,3x - 390 = 0"` or `"(x + 0,3x) + x = 390"` returns `status: "green"`.
  6. **Indefinite integrals (`+ C`):** Constant shift (`diff(student - expected) == 0`) is accepted **ONLY** when `expected` contains `"+ C"` or `problem` mentions an indefinite integral / antiderivative (`primitivă`, `первообразная`, `∫` without definite limits). On normal algebra, `"2x + 5"` vs `"2x"` is rejected with `error_type: "constant_offset_error"`.
  7. **Exact First-Wrong-Step Locator:** When `expected` is a numeric root for `x` (e.g. `"8"`) and `student_steps` has equations (`["2x - 6 = 10", "2x = 10 - 6", "x = 2"]`), SymPy substitutes `x = 8` into every step and returns `first_wrong_step: {"step_index": 2, "step_text": "2x = 10 - 6"}`!
- **Security hardening:** Blocks Python dunders/attributes/quotes/brackets and giant exponents (`9**9**9`) in `<5 ms`, returning `error_type: "parse_error_student"` instead of crashing or hanging.

---

### 3.3 `POST /api/hint` (3-Level Socratic Hint Engine + Code Anti-Leak Guard)
- **Purpose:** Deliver concise Socratic hints in pure Romanian (`"ro"`) or Russian (`"ru"`) without giving away the answer.
- **Internal Server Pipeline:**
  1. If `subject === "math"`, `expected` is provided, and `sympy_diagnosis` is omitted -> automatically runs `check_math_attempt` off the event loop (`asyncio.to_thread`).
  2. If `sympy_check.is_correct === true` -> **short-circuits in `0.0 s`** without calling the LLM and returns praise (`model: "sympy-verified"`).
  3. If `subject === "romanian"` -> automatically runs `check_romanian_text(student_attempt)` (`<1 ms`) and injects detected norm/calque/pleonasm flags into the LLM prompt.
  4. **Level 1 (`~5-9 s`):** Max 2 sentences, guided question pointing to the faulty step.
  5. **Level 2 (`~6-11 s`):** Max 3 sentences, states the needed formula/rule and asks the student to apply it.
  6. **Deterministic Anti-Leak Guard (Levels 1 & 2):** After generation, Python regex verifies that `expected` was not leaked (e.g. `x = 8`, `răspunsul este 8`, or raw `8` if `8` wasn't already in `problem`/`student_attempt`). If leaked, `anti_leak_triggered` becomes `true` and the server automatically regenerates once with an explicit token ban.
  7. **Level 3 (`~15-22 s`):** Forces JSON-mode output (`structured_level3`) containing:
     - `worked_example`: complete solution to a *similar* problem with *different* numbers,
     - `variation_problem`: a brand-new practice problem (no answer included),
     - `variation_expected_answer`: exact answer to `variation_problem` (use this to check the student's follow-up attempt via `/api/check-math`!),
     - plus pre-formatted Markdown in `hint`.

---

### 3.4 `POST /api/evaluate-romanian` (Hybrid Romanian BAC Norm + Socratic Evaluator)
- **Purpose:** Grade or coach Romanian language & literature answers/essays (grounded in the 2025 Moldovan XII-grade textbook & ANCE BAC criteria).
- **Two Modes:**
  1. **Instant Live Linter (`norm_only: true`, `<1 ms`, 0 GPU cost):** Runs ONLY the deterministic rule engine (`romanian_checker.py`). Suitable for live debounced (`500 ms`) inline underlining while the student types an essay! Detects:
     - Norm errors: `vroiam/vroia`, `simțește`, affirmative `decât` without `nu`, `datorită` + negative cause (`ploii`, `bolii`, `erorii`, etc.), `cartea care am citit-o` (missing `pe`).
     - Moldovan Russianisms/calques: `în rezultat`, `a face concluzie`, `joacă o importanță`, `cu părere de rău`, `la moment`, `a primi o hotărâre/decizie`.
     - Textbook paronyms (p. 162): `pe spețele` (-> `pe spezele`), `numeral ordinar` (-> `numeral ordinal`), `insolent` + `neglijând` (-> `indolent`).
     - Textbook pleonasms (p. 162): `a excela în mod deosebit`, `folclorul popular`, `exemplu pilduitor`, `ghid călăuzitor`, `a se grupa împreună`, `a se întoarce/reveni înapoi`, `iz neplăcut`, `fleac neînsemnat`.
     - Phonetic cacophonies (p. 162): `ca coleg`, `ca casa`, `că cartea`, `fiica care`.
     - Cyrillic script leaks & missing Romanian diacritics warning (`missing_diacritics_warning: true` on texts `>= 8` words with zero `ăâîșț`).
  2. **Full Hybrid Socratic Feedback (`norm_only: false`, `~12-20 s`):** Runs the deterministic norm checker AND passes all detected flags + `rag_chunks` to `gemma4:12b` (`level: 1` = short Socratic questions; `level: 2` = 2-block BAC rubric feedback on Content & Language without writing the essay for the student).

---

### 3.5 `POST /api/ocr` & `POST /api/solve-photo` (Handwritten Notebook Vision)
- **`POST /api/ocr` (`~9-18 s`):** Transcribes handwritten math & geometry sketch labels on squared paper into line-by-line LaTeX (`gemma4:12b` achieved **100% accuracy** in benchmarks while **preserving student sign/factorial mistakes** instead of silently autocorrecting them).
- **`POST /api/solve-photo` (`~18-26 s` total):** Single-request pipeline (`Photo -> gemma4:12b Raw OCR -> SymPy Step & Final Answer Check -> Socratic Hint`).
  - Tip: If the UI has both a photo upload and an optional "Your final answer" input box, pass `student_final_answer` alongside `image_base64`; if omitted, the server automatically extracts the last mathematical line from `ocr_lines` for SymPy verification.

---

### 3.6 `GET /api/metrics` (Sovereignty & Cost-Savings Telemetry)
- **Purpose:** Feed a live **"Sovereign AI Status"** widget in the app header/footer during the jury demo (`0.00 € cloud cost`, `0 foreign API calls`, `X SymPy verifications`, `Y answers protected from leak`, `$Z saved vs foreign APIs`).

---

### 3.7 `GET /v1/models` & `POST /v1/chat/completions` (OpenAI SDK Drop-In)
- Compatible with official `openai` Python and Node/TypeScript SDKs (`baseURL = "${SOVEREIGN_API_BASE_URL}/v1"`).
- **Smart Model Alias Resolution (never 404s on boilerplate model names):**
  - `"gemma4:12b"`, `"default"`, `"best"`, `"tutor"`, `"gemma4"`, `"gpt-4o"`, `"claude-3-5-sonnet"` -> routes to **`gemma4:12b`**.
  - `"gemma4:e4b"`, `"fast"`, `"fallback"`, `"lite"`, `"gpt-4o-mini"` -> routes to **`gemma4:e4b`**.
- **Automatic Thinking-Cutoff Protection:** Automatically injects `"reasoning_effort": "none"` unless the caller explicitly specifies `"reasoning_effort"` (`"low" | "medium" | "high"`), preventing Gemma 4 from consuming small `max_tokens` budgets inside hidden reasoning blocks.
- **SSE Streaming:** Pass `"stream": true` for real-time token-by-token `text/event-stream` chunks (`data: {"choices":[{"delta":{"content":"..."}}]}`).

---

## 4. RECOMMENDED UI STATE MACHINE (FOR THE FRONTEND AGENT)

Implement the 4-Step Guided Exam Coach loop exactly as follows:

```text
[STATE 1: PROBLEM_PRESENTED]
  - Show problem statement (render LaTeX via KaTeX).
  - Hint panel is LOCKED ("Submit your first attempt to unlock hints").
  - Student either:
      (A) Types steps / answer -> click "Check Answer" -> POST /api/check-math
      (B) Uploads notebook photo -> click "Check Photo" -> POST /api/solve-photo (level=1)
      (C) Writes Romanian response -> live debounced POST /api/evaluate-romanian (norm_only=true)
          for instant grammar underlines, then click "Evaluate" (norm_only=false, level=1).

[STATE 2: VERIFIED_RESULT]
  - If status === "green" (is_correct === true):
      -> Show green badge + praise.
      -> Update local progress store (SQLite / IndexedDB / JSON): next_review = +7 days if 0 hints used, +3 days if 1 hint used.
  - If status === "yellow" or "red":
      -> Show status badge ("yellow" = close / common trap caught; "red" = needs review).
      -> If first_wrong_step !== null, highlight step #first_wrong_step.step_index in the UI!
      -> Unlock "Get Level 1 Hint (Guided Question)" button.

[STATE 3: HINT_LADDER (Levels 1 -> 2 -> 3)]
  - Level 1 button -> POST /api/hint { level: 1, sympy_diagnosis: checkRes.diagnosis_ro, rag_chunks }
      -> Student retries -> POST /api/check-math.
  - If still wrong -> unlock Level 2 button -> POST /api/hint { level: 2, history, rag_chunks }
      -> Student retries -> POST /api/check-math.
  - If still wrong -> unlock Level 3 button -> POST /api/hint { level: 3, rag_chunks }
      -> Render structured_level3.worked_example + structured_level3.variation_problem.
      -> Keep structured_level3.variation_expected_answer HIDDEN in state!

[STATE 4: VARIATION_CONFIRMATION]
  - Student submits answer to variation_problem
      -> POST /api/check-math { expected: structured_level3.variation_expected_answer, student_answer, problem: structured_level3.variation_problem }
      -> Schedule topic for short-interval spaced review (+1 day) in local progress store.
```

---

## 5. RAG INTEGRATION CONTRACT (FOR THE RAG AGENT)

When building the retrieval pipeline over the Moldovan textbooks (e.g. `XII_Matematica 2023`, `IX_Matematica`, `XII_Limba și literatura română 2025`):

1. **Where to pass retrieved context:** Pass `rag_chunks: list[str]` into `/api/hint`, `/api/evaluate-romanian`, or `/api/solve-photo`.
2. **Optimal chunking budget:**
   - Send **1 to 4 top-ranked chunks** (server reads up to `6` chunks and caps combined context at `6,000` characters inside an `8,192`-token context window).
   - Recommended per-chunk size: **400 to 1,200 characters**, preserving formulas in plain text or LaTeX (e.g. `S = S0 * (1 + p/100)^n`, `T_{k+1} = C_n^k * a^{n-k} * b^k`) and literary definitions/dates verbatim.
3. **Why RAG matters most (proven by 228-case benchmark):**
   - With textbook formula chunks injected, `gemma4:12b` scored **100% (8/8)** on BAC mathematics.
   - Without textbook chunks, **0/4** local models solved Moldovan BAC paronym traps (`pe spezele`, `indolent`); with textbook excerpts + our deterministic `romanian_checker`, accuracy jumped to **100%**.
4. **Zero tight coupling:** If RAG has no confident match above similarity threshold, pass `rag_chunks: null` (or `[]`) — all endpoints work standalone.

---

## 6. HTTP ERROR CODES & HANDLING

| Status | Meaning | How Client Agent Must Handle |
|---:|---|---|
| `200` | Success | Parse typed JSON response (or read `text/event-stream` when `stream: true` on `/v1/chat/completions`). |
| `401` | Missing or wrong API key | Check `Authorization: Bearer <KEY>` or `x-api-key` header. Do not retry in a loop. |
| `422` | Pydantic validation error | Payload violated types or `max_length` (e.g. `student_text` empty, `level` not in `1\|2\|3`, `image_base64 > 15MB`). Inspect `detail` array. |
| `502` | Local Ollama runtime unreachable | Both `gemma4:12b` and auto-fallback `gemma4:e4b` failed (e.g. host laptop asleep). Show friendly offline retry toast and check `GET /health`. |
