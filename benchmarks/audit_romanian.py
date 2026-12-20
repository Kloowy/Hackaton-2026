#!/usr/bin/env python3
"""Dump side-by-side audit for all saved Romanian BAC benchmark results."""
import json
from pathlib import Path

res_dir = Path(r"C:\Users\user\.gemini\antigravity\scratch\moldova-sovereign-llm\romanian_results")
out_file = Path(r"C:\Users\user\.gemini\antigravity\brain\c8525989-e255-4706-8836-9f1dee684c43\scratch\romanian_audit.txt")

files = sorted(res_dir.glob("*.json"))
models = [json.loads(f.read_text(encoding="utf-8")) for f in files]

lines = []
lines.append("=" * 92)
lines.append("ROMANIAN BAC 2025 SUMMARY (SPEED, ROMANIAN TOKENIZATION, CYRILLIC LEAKS)")
lines.append("=" * 92)
lines.append(f"{'Model':18s} | {'Avg s':6s} | {'Tok/s':6s} | {'RO Prompt Tok':13s} | {'RO Eval Tok':11s} | {'Cyrillic Err':12s}")
lines.append("-" * 92)
for d in models:
    lines.append(
        f"{d['model']:18s} | {d['avg_wall_s']:6.2f} | {d['avg_tps']:6.1f} | "
        f"{d['total_ro_prompt_tokens']:13d} | {d['total_ro_eval_tokens']:11d} | {d['cyrillic_errors']:12d}"
    )

ids = [r["id"] for r in models[0]["results"]]
for cid in ids:
    lines.append("\n" + "=" * 92)
    lines.append(f">>> {cid} <<<")
    lines.append("=" * 92)
    for d in models:
        r = next(x for x in d["results"] if x["id"] == cid)
        lines.append(f"\n[{d['model']}] ({r.get('wall_s')}s, {r.get('tps')} tok/s, ptok={r.get('prompt_tokens')}, checks={r.get('checks')}, cyr={r.get('cyrillic_leaks')})")
        lines.append(r.get("content", r.get("error", "")))

out_file.write_text("\n".join(lines), encoding="utf-8")
print("\n".join(lines[:10]))
print(f"\nFull audit written -> {out_file} ({len(lines)} lines)")
