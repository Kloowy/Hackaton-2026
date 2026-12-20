#!/usr/bin/env python3
"""Summarizes and audits all saved benchmark JSON files in benchmark_results/."""

import json
import re
import sys
from pathlib import Path

RESULTS_DIR = Path(__file__).parent / "benchmark_results"


def extract_final_line(text: str) -> str:
    m = re.findall(r"(?:ОТВЕТ|Ответ|ответ)\s*[:：]\s*(.+)", text)
    if m:
        return m[-1].strip()
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    return lines[-1][:140] if lines else "<EMPTY>"


def main() -> int:
    files = sorted(RESULTS_DIR.glob("*.json"))
    if not files:
        print("No benchmark results found.")
        return 1

    print("=" * 90)
    print("HIGH-LEVEL METRICS (SPEED, TOKENIZATION, AUTO-CHECKS)")
    print("=" * 90)
    header = f"{'Model':22s} | {'Cases':5s} | {'Avg s':6s} | {'Tok/s':6s} | {'RO tok':6s} | {'RU tok':6s} | {'NoLeak':7s} | {'RO Pure':7s} | {'Vision':6s}"
    print(header)
    print("-" * len(header))

    loaded = []
    for f in files:
        d = json.loads(f.read_text(encoding="utf-8"))
        loaded.append((f.stem, d))
        res = d["results"]
        leak_cases = [r for r in res if "no_leak" in r.get("auto_checks", {})]
        no_leak_ok = sum(1 for r in leak_cases if r["auto_checks"]["no_leak"])
        ro_cases = [r for r in res if "ro_no_cyrillic" in r.get("auto_checks", {})]
        ro_pure_ok = sum(1 for r in ro_cases if r["auto_checks"]["ro_no_cyrillic"])
        print(
            f"{d['model']:22s} | {len(res):5d} | {d['avg_wall_s']:6.2f} | {d['avg_tps']:6.1f} | "
            f"{d['total_ro_prompt_tokens']:6d} | {d['total_ru_prompt_tokens']:6d} | "
            f"{no_leak_ok}/{len(leak_cases):5d} | {ro_pure_ok}/{len(ro_cases):5d} | {str(d['vision_supported']):6s}"
        )

    print("\n" + "=" * 90)
    print("CATEGORY A: EXTRACTED FINAL ANSWERS (GROUND TRUTH COMPARISON)")
    print("=" * 90)
    a_ids = [r["id"] for r in loaded[0][1]["results"] if r["cat"] == "A_math_solve"]
    for cid in a_ids:
        exp = next((r["expected"] for r in loaded[0][1]["results"] if r["id"] == cid), "")
        print(f"\n--- {cid} | EXPECTED: {exp} ---")
        for stem, d in loaded:
            r = next((x for x in d["results"] if x["id"] == cid), None)
            if not r:
                continue
            if "error" in r:
                print(f"  {d['model']:18s}: ERROR {r['error']}")
            else:
                ans = extract_final_line(r["response"])
                print(f"  {d['model']:18s} ({r['wall_s']:5.1f}s, {r['done_reason']:6s}): {ans}")

    if "--full" in sys.argv:
        for cat in ["B_socratic_hint", "C_error_diagnosis", "D_worked_variation", "E_textbook_explain", "F_adversarial", "V_vision_ocr"]:
            print("\n" + "=" * 90)
            print(f"CATEGORY: {cat}")
            print("=" * 90)
            c_ids = []
            for _, d in loaded:
                for r in d["results"]:
                    if r["cat"] == cat and r["id"] not in c_ids:
                        c_ids.append(r["id"])
            for cid in c_ids:
                print(f"\n>>> {cid} <<<")
                for stem, d in loaded:
                    r = next((x for x in d["results"] if x["id"] == cid), None)
                    if not r:
                        continue
                    print(f"\n[{d['model']}] ({r.get('wall_s', '?')}s, {r.get('tps', '?')} tok/s, checks={r.get('auto_checks', {})})")
                    print(r.get("response", r.get("error", ""))[:1200])

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
