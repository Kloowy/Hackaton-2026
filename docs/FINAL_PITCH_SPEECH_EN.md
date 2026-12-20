# Profu - Speaking Notes (Slides 13 to 22, Bullet Points)

> **How to present:** Don't read the slide word for word. Let the jury see the cards while you explain **why it matters** and drop the key numbers below in your own words.

---

### Slide 13 - Our model: Apertus, open and Swiss
**Main point:** Fully open, zero distillation, no vendor lock-in.
- **Zero distillation** from closed models (OpenAI / Anthropic).
- **Apertus (Apache 2.0):** made by Swiss universities - open weights, code, AND training data.
- **Two sizes:** 70B grades step by step on 1 GPU server; 8B fits a single school PC.
- **Honest split today:** demo calls 70B online, while textbook search and database already run locally.

---

### Slide 14 - What hardware does Profu need?
**Main point:** Real hardware Moldova can buy or rent today - not a $40k cluster.
- **District server (Chisinau, IPHOST):** 2 NVIDIA A100 GPUs = **80 GB total** for **$1,304/month** -> all student data stays in Moldova.
- **Single school PC (8B):** 1 normal PC (**8 GB GPU, 16 GB RAM**), pupils use any browser on school Wi-Fi, **no internet needed**.

---

### Slide 15 - Can it work without the cloud?
**Main point:** Offline mode isn't just a slide - we actually ran and tested it on a normal laptop.
- **Live offline test:** **Gemma 4 12B (Apache 2.0)** on a consumer laptop (**Intel Core Ultra 7, 31.5 GB RAM**, €0/month, zero cloud).
- **Speed:** **1.3s** to first word, **7.5s** full answer.
- **Quality (5 open models tested on Moldovan exams):** Gemma 4 12B ranked **#1** -> **96% maths**, **90/100 Romanian**, **100% handwriting photos**.
- **Switch in 1 line:** standard API format, so moving Profu from online 70B to a local server is just changing 1 address in settings.

---

### Slide 16 - What we measured
**Main point:** Real reproducible numbers, zero "trust me, bro."
- **Barem grading (`37/42`):** within 1 point of teacher marks on 37 of 42 answers (**30 exact**).
- **Local textbook search (`103/116`):** open local embedding model + keyword search across 879 chunks; ignores off-topic questions.
- **Romanian token tax (`+43%`):** 441 tokens in Romanian vs 308 in English on the same 10 tasks -> foreign APIs silently charge Moldova 43% more.
- **Why code checks matter:** checking tricky maths and Romanian rules with code instead of a raw AI jumped accuracy **50% -> 100%** in under **40 ms** with **zero AI tokens**.
- **Cost break-even (`470 pupils`):** $1,304 Chisinau server beats foreign APIs from 470 pupils up.
  - 1 school (120 pupils): one €1,100 PC pays back in **4 months**.
  - National scale (~30k pupils): roughly **10x cheaper** than foreign APIs.

---

### Slide 17 - Benchmarks: 70B server vs 8B local
**Main point:** Clear trade-off between server accuracy and $0 offline school PC.
- Point to the strictest rows:
  - **Exact barem steps:** **87%** (70B) vs **70%** (8B).
  - **Task score (±1 pt):** **88%** (70B) vs **75%** (8B).
  - **Avg gap from teacher:** **0.45 pt** at **2.4s** (70B) vs **1.03 pt** at **3.8s** (8B).
- **Honest footnote:** 8B finished 32 tasks because 8 hit a rate limit on the public host -> **proves our point**, local school PCs have zero rate limits.
- **Classroom load test:** on our laptop, **25 simultaneous code checks finished in under 0.3 seconds**.
- All scripts and raw logs are public on GitHub.

---

### Slide 18 - What if it could be taken away?
**Main point:** Education is critical infrastructure - Moldova shouldn't rent it from foreign APIs.
- Foreign APIs can be **cut off, limited, or repriced overnight**.
- Built for English -> **+43% Romanian token penalty** + children's data leaves the country.
- Open weights on local hardware = Moldova owns the tool permanently.

---

### Slide 19 - Where the government steps in
**Main point:** 4 clear steps for the Ministry of Education to make it national and free.
- **Fund:** a few local GPU servers in Moldova.
- **Validate:** teachers check official barems and textbook links.
- **Deploy:** free access to every public school (biggest impact in villages without private tutors).
- **Monitor:** see nationwide learning gaps while keeping pupils **100% anonymous**.

---

### Slide 20 - Live demo
**Main point:** Real working software, real Moldovan 9th-grade exams in Romanian.
- **Step 1 (Exam + Barem):** open real past exam -> submit solution with a mistake -> code checks final number first -> model grades every barem step and explains in Romanian where the point was lost.
- **Step 2 (Plan + Local Textbook):** open plan (costliest topics at the top) -> click weak topic -> local search shows the **exact scanned state textbook page** right from this computer (zero made-up theory) -> topic test updates the plan.

---

### Slide 21 - Feasibility and sustainability
**Main point:** Built to survive after the hackathon with minimal cost.
- **Owner:** schools + Ministry of Education (start with a small pilot in a few schools).
- **Maintenance:** UTM students and open-source community add new exams/PDFs every year -> **no AI retraining needed**.
- **Next:** grades 10 to 12 and more subjects -> local backend is already tested on **all 5 grade-9 exams + grade-12 BAC**.
- **Risks:** if model updates stop -> **Apache 2.0** local copy keeps working forever + **1-line swap** to another open model (Mistral or Gemma).

---

### Slide 22 - Thank you
- Punchline: *"Instead of someone else teaching our kids, we use an AI we can own."*
- Mention: all code, exams, and benchmarks are open on GitHub -> invite questions.

---

## QUICK Q&A CHEAT SHEET (Key Facts Only)

- **Why 70B online in demo?**
  - Textbook search, DB, and code checks are already 100% local; 70B needs 64 GB VRAM (Chisinau server), so we also proved 100% offline on a laptop with Gemma 4 12B (1.3s, 96% math, 90/100 RO). 1 setting to switch.
- **Why 8 skipped (rate limit) on Slide 17?**
  - Tested 70B and 8B on the same public host for a fair comparison; 8B hit the public rate limit -> zero rate limits on a local school PC.
- **Is Gemma 4 (Google) sovereign?**
  - Apache 2.0 weights stored locally on Moldovan disk = nobody can switch it off or see student data. Plus Swiss Apertus for grading and European Mistral 8B tested as backup.
- **How do you stop hallucinations?**
  - Real scanned textbook pages for theory (`103/116`), deterministic code checks for maths & spelling (`50% -> 100%`), code-level anti-leak guard for hints (`0%` leaks).
- **What if 25-30 pupils click at once?**
  - 25 parallel code checks finish in **0.21-0.27s** on CPU; GPU requests queue cleanly with zero crashes; districts use 1 Chisinau GPU server.
- **Isn't $1,304/mo too much for 1 school?**
  - $1,304/mo is for a **district** (cheaper than API from 470 pupils). **1 school** (120 pupils) uses one €1,100 local PC -> saves ~€2,500 in Year 1.
- **Are the benchmarks reproducible?**
  - Yes: every script and raw JSON log is on GitHub (barem evals, textbook search evals, and 347 local model/load tests).
