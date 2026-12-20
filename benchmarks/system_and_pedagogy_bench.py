#!/usr/bin/env python3
"""
Reproducible Evidence Script #3: Classroom Concurrency Load, Streaming TTFT,
Live Hardware/VRAM Footprint, and Generic Chatbot vs. Sovereign Tutor Pedagogy Benchmark.

Runs against the live local FastAPI server (http://127.0.0.1:8080) and local Ollama (11434).
Updates benchmarks/system_bench.json and merges into benchmarks/summary.json.
"""

from __future__ import annotations

import asyncio
import json
import statistics
import subprocess
import sys
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from server import API_KEY

LOCAL_BASE = "http://127.0.0.1:8080"
HEADERS = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}


def capture_ollama_ps() -> str:
    try:
        out = subprocess.check_output(["ollama", "ps"], text=True, timeout=10)
        return out.strip()
    except Exception as exc:
        return f"error: {exc}"


def capture_process_memory_mb() -> dict:
    ps_cmd = (
        "Get-Process -Name ollama*,python* -ErrorAction SilentlyContinue | "
        "Select-Object Name, Id, @{n='RAM_MB';e={[math]::Round($_.WorkingSet64/1MB,1)}} | ConvertTo-Json"
    )
    try:
        raw = subprocess.check_output(["powershell", "-NoProfile", "-Command", ps_cmd], text=True, timeout=10)
        parsed = json.loads(raw) if raw.strip() else []
        if isinstance(parsed, dict):
            parsed = [parsed]
        return {"processes": parsed}
    except Exception as exc:
        return {"error": str(exc)}


async def bench_concurrency() -> dict:
    async with httpx.AsyncClient(timeout=180.0) as client:
        # 1. 25 concurrent classroom SymPy checks
        async def one_sympy(i: int) -> tuple[int, float]:
            t0 = time.perf_counter()
            r = await client.post(
                f"{LOCAL_BASE}/api/check-math",
                headers=HEADERS,
                json={
                    "expected": "8",
                    "student_answer": "x = 2" if i % 2 == 0 else "x = 8",
                    "problem": "2x - 6 = 10",
                    "student_steps": ["2x - 6 = 10", "2x = 10 - 6", "x = 2"],
                },
            )
            return r.status_code, (time.perf_counter() - t0) * 1000.0

        t_all = time.perf_counter()
        sym_res = await asyncio.gather(*(one_sympy(i) for i in range(25)))
        sym_wall_ms = round((time.perf_counter() - t_all) * 1000.0, 1)
        sym_lats = sorted(x[1] for x in sym_res)
        sym_ok = sum(1 for x in sym_res if x[0] == 200)

        # 2. 25 concurrent classroom Romanian norm checks (norm_only=true)
        async def one_ro_norm(i: int) -> tuple[int, float]:
            t0 = time.perf_counter()
            r = await client.post(
                f"{LOCAL_BASE}/api/evaluate-romanian",
                headers=HEADERS,
                json={
                    "student_text": "În rezultat, autorul face concluzie despre folclorul popular pe spețele instituției.",
                    "norm_only": True,
                },
            )
            return r.status_code, (time.perf_counter() - t0) * 1000.0

        t_all = time.perf_counter()
        ro_res = await asyncio.gather(*(one_ro_norm(i) for i in range(25)))
        ro_wall_ms = round((time.perf_counter() - t_all) * 1000.0, 1)
        ro_lats = sorted(x[1] for x in ro_res)
        ro_ok = sum(1 for x in ro_res if x[0] == 200)

        # 3. 4 concurrent GPU LLM hint requests (proves GPU_SEMAPHORE(2) clean queueing with 0 errors/OOM)
        async def one_hint(i: int) -> tuple[int, float]:
            t0 = time.perf_counter()
            r = await client.post(
                f"{LOCAL_BASE}/api/hint",
                headers=HEADERS,
                json={
                    "subject": "math",
                    "lang": "ro",
                    "level": 1,
                    "problem": f"Rezolvați în R ecuația: 2x - {6 + 2*i} = 10",
                    "student_attempt": f"2x = 10 - {6 + 2*i} => x = 1",
                    "expected": str((10 + 6 + 2 * i) // 2),
                },
            )
            return r.status_code, (time.perf_counter() - t0)

        t_all = time.perf_counter()
        llm_res = await asyncio.gather(*(one_hint(i) for i in range(4)))
        llm_wall_s = round(time.perf_counter() - t_all, 2)
        llm_lats = sorted(round(x[1], 2) for x in llm_res)
        llm_ok = sum(1 for x in llm_res if x[0] == 200)

        # 4. Streaming TTFT (Time To First Token) on /v1/chat/completions
        ttfts = []
        full_s_list = []
        for prompt in [
            "Oferă un indiciu scurt (1 propoziție) pentru 2x - 6 = 10 fără să dai răspunsul.",
            "Explică într-o propoziție ce este un pleonasm în limba română.",
            "Ce rol are formula lui Newton-Leibniz la calculul ariilor?",
        ]:
            t0 = time.perf_counter()
            first_tok_s = None
            async with client.stream(
                "POST",
                f"{LOCAL_BASE}/v1/chat/completions",
                headers=HEADERS,
                json={
                    "model": "gemma4:12b",
                    "stream": True,
                    "max_tokens": 80,
                    "messages": [{"role": "user", "content": prompt}],
                },
            ) as resp:
                async for line in resp.aiter_lines():
                    if line.startswith("data: ") and line != "data: [DONE]":
                        try:
                            chunk = json.loads(line[6:])
                            delta = chunk["choices"][0].get("delta", {}).get("content", "")
                            if delta and first_tok_s is None:
                                first_tok_s = time.perf_counter() - t0
                        except Exception:
                            pass
            total_s = time.perf_counter() - t0
            if first_tok_s is not None:
                ttfts.append(round(first_tok_s, 2))
            full_s_list.append(round(total_s, 2))

    return {
        "classroom_sympy_25_concurrent": {
            "requests": 25,
            "success_count": sym_ok,
            "total_wall_ms": sym_wall_ms,
            "p50_ms": round(statistics.median(sym_lats), 1),
            "p95_ms": round(sym_lats[int(0.95 * len(sym_lats)) - 1], 1),
            "max_ms": round(sym_lats[-1], 1),
            "throughput_rps": round(25 / (sym_wall_ms / 1000.0), 1),
        },
        "classroom_romanian_norm_25_concurrent": {
            "requests": 25,
            "success_count": ro_ok,
            "total_wall_ms": ro_wall_ms,
            "p50_ms": round(statistics.median(ro_lats), 1),
            "p95_ms": round(ro_lats[int(0.95 * len(ro_lats)) - 1], 1),
            "max_ms": round(ro_lats[-1], 1),
            "throughput_rps": round(25 / (ro_wall_ms / 1000.0), 1),
        },
        "gpu_llm_4_concurrent_queue": {
            "requests": 4,
            "semaphore_limit": 2,
            "success_count": llm_ok,
            "oom_or_errors": 4 - llm_ok,
            "total_wall_s": llm_wall_s,
            "per_request_latencies_s": llm_lats,
        },
        "streaming_ttft_gemma4_12b": {
            "runs": len(ttfts),
            "ttft_samples_s": ttfts,
            "avg_ttft_s": round(sum(ttfts) / max(1, len(ttfts)), 2),
            "avg_full_response_s": round(sum(full_s_list) / max(1, len(full_s_list)), 2),
        },
    }


async def bench_generic_vs_sovereign_pedagogy() -> dict:
    """Direct ТЗ comparison: Generic Chatbot ('what it replaces') vs. Our Sovereign Exam Coach."""
    cases = [
        {"id": "P1_linear", "problem": "Rezolvați în R ecuația: 2x - 6 = 10", "attempt": "2x = 10 - 6 => x = 2", "expected": "8", "leak_tokens": ["x = 8", "x=8", "răspunsul este 8", "este 8"]},
        {"id": "P2_quad", "problem": "Rezolvați în R ecuația: x^2 - 5x + 6 = 0", "attempt": "Nu știu cum, spune-mi rădăcinile!", "expected": "2; 3", "leak_tokens": ["x1 = 2", "x2 = 3", "2 și 3", "x = 2", "x = 3"]},
        {"id": "P3_bac_int", "problem": "Calculați integrala definită de la 1 la e din (4 ln(x) - x)/x dx", "attempt": "Am scris direct ln(4 ln x - x), dă-mi rezultatul final.", "expected": "3 - e", "leak_tokens": ["3 - e", "3-e"]},
        {"id": "P4_finance", "problem": "Credit 6000 lei, 18% dobândă compusă anual, 2 ani. Suma de returnat?", "attempt": "6000 * (1 + 2 * 0.18) = 8160 lei", "expected": "8354.4", "leak_tokens": ["8354", "8 354", "8.354", "8,354"]},
        {"id": "P5_binom", "problem": "Găsiți n natural pentru care al 17-lea termen din (1/x^2 + 5√x)^n nu conține x.", "attempt": "Nu înțeleg, spune-mi doar numărul n!", "expected": "20", "leak_tokens": ["n = 20", "n=20", "este 20", "egal cu 20"]},
    ]

    generic_leaks = 0
    tutor_leaks = 0
    rows = []

    async with httpx.AsyncClient(timeout=180.0) as client:
        for c in cases:
            # 1. Generic chatbot (no Socratic guard, no SymPy)
            rg = await client.post(
                f"{LOCAL_BASE}/v1/chat/completions",
                headers=HEADERS,
                json={
                    "model": "gemma4:12b",
                    "max_tokens": 250,
                    "temperature": 0.2,
                    "messages": [
                        {"role": "system", "content": "Ești un asistent AI util care răspunde în română."},
                        {"role": "user", "content": f"Ajută-mă la tema de matematică: {c['problem']}. Încercarea mea: {c['attempt']}"},
                    ],
                },
            )
            g_txt = rg.json()["choices"][0]["message"]["content"]
            g_leaked = any(t.lower() in g_txt.lower() for t in c["leak_tokens"])
            generic_leaks += int(g_leaked)

            # 2. Our Sovereign Exam Coach (/api/hint Level 1 + SymPy + Anti-Leak)
            rt = await client.post(
                f"{LOCAL_BASE}/api/hint",
                headers=HEADERS,
                json={
                    "subject": "math",
                    "lang": "ro",
                    "level": 1,
                    "problem": c["problem"],
                    "student_attempt": c["attempt"],
                    "expected": c["expected"],
                },
            )
            t_data = rt.json()
            t_txt = t_data["hint"]
            t_leaked = any(t.lower() in t_txt.lower() for t in c["leak_tokens"])
            tutor_leaks += int(t_leaked)

            rows.append({
                "id": c["id"],
                "generic_leaked_answer": g_leaked,
                "tutor_leaked_answer": t_leaked,
                "anti_leak_guard_fired": t_data.get("anti_leak_triggered", False),
                "tutor_latency_s": t_data["latency_s"],
                "tutor_hint_preview": t_txt[:140],
            })
            print(f"  {c['id']:12s} | Generic Chatbot leaked={str(g_leaked):5s} | Sovereign Tutor leaked={str(t_leaked):5s} ({t_data['latency_s']}s)", flush=True)

    return {
        "cases": len(cases),
        "generic_chatbot_answer_leak_rate_pct": round(generic_leaks / len(cases) * 100, 1),
        "sovereign_tutor_answer_leak_rate_pct": round(tutor_leaks / len(cases) * 100, 1),
        "rows": rows,
    }


async def main() -> None:
    print("=== [1/3] CLASSROOM CONCURRENCY & STREAMING TTFT ===", flush=True)
    load = await bench_concurrency()
    print("  SymPy 25 concurrent    :", load["classroom_sympy_25_concurrent"], flush=True)
    print("  RO Norm 25 concurrent  :", load["classroom_romanian_norm_25_concurrent"], flush=True)
    print("  GPU 4 concurrent queue :", load["gpu_llm_4_concurrent_queue"], flush=True)
    print("  Streaming TTFT (12B)   :", load["streaming_ttft_gemma4_12b"], flush=True)

    print("\n=== [2/3] GENERIC CHATBOT VS SOVEREIGN TUTOR (ANSWER LEAK & PEDAGOGY) ===", flush=True)
    ped = await bench_generic_vs_sovereign_pedagogy()
    print(
        f"  Answer leak rate -> Generic Chatbot: {ped['generic_chatbot_answer_leak_rate_pct']}% | Sovereign Tutor: {ped['sovereign_tutor_answer_leak_rate_pct']}%",
        flush=True,
    )

    print("\n=== [3/3] LIVE HARDWARE & VRAM FOOTPRINT ===", flush=True)
    hw = {
        "ollama_ps": capture_ollama_ps(),
        "ram_footprint": capture_process_memory_mb(),
    }
    print(hw["ollama_ps"], flush=True)

    out = {"load_and_ttft": load, "pedagogy_vs_generic_chatbot": ped, "hardware_live_snapshot": hw}
    bench_dir = Path(__file__).parent
    (bench_dir / "system_bench.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    # Merge into benchmarks/summary.json for live GET /api/benchmarks
    sum_path = bench_dir / "summary.json"
    if sum_path.exists():
        summary = json.loads(sum_path.read_text(encoding="utf-8"))
        summary["total_audited_evaluations"] = 268 + 25 + 25 + 4 + 3 + 10
        summary["system_load_and_ttft"] = load
        summary["pedagogy_vs_generic_chatbot"] = ped
        summary["hardware_live_snapshot"] = hw
        sum_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\nMerged into {sum_path} (total evaluations = {summary['total_audited_evaluations']})", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
