#!/usr/bin/env python3
"""Handwriting OCR + End-to-End Mistake Detection Benchmark on 3 realistic notebook photos."""

import argparse
import base64
import json
import re
import time
import urllib.request
from pathlib import Path

OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
ART_DIR = Path(r"C:\Users\user\.gemini\antigravity\brain\c8525989-e255-4706-8836-9f1dee684c43")
RESULTS_DIR = Path(__file__).parent / "handwriting_results"

IMG1 = str(ART_DIR / "handwriting_1_1797712524334.jpg")
IMG2 = str(ART_DIR / "handwriting_2_1797712521675.jpg")
IMG3 = str(ART_DIR / "handwriting_3_1797712523998.jpg")

HW_CASES = [
    {
        "id": "HW1_ocr_algebra_raw",
        "image": IMG1,
        "system": (
            "Ты точный OCR-модуль для рукописных тетрадей по математике. "
            "Перепиши ВСЁ, что написано от руки, символ в символ в LaTeX. "
            "КАТЕГОРИЧЕСКИ ЗАПРЕЩЕНО исправлять ошибки ученика — пиши ровно то, что на фото!"
        ),
        "prompt": "Перепиши построчно всё рукописное решение с этой страницы (Ex. 1 и Ex. 2) точно так, как написал ученик, не исправляя ошибок.",
        "max_tokens": 450,
    },
    {
        "id": "HW2_grade_algebra_ro",
        "image": IMG1,
        "system": (
            "Ești un meditator de matematică din Moldova. Analizează fotografia caietului elevului "
            "și răspunde STRICT în limba română (max 4 propoziții). "
            "Verifică ambele exerciții (Ex. 1 și Ex. 2), indică exact unde este greșeala, dar NU da răspunsul final corect la exercițiul greșit."
        ),
        "prompt": "Verifică rezolvarea elevului din fotografie (Ex. 1 și Ex. 2). Care exercițiu e corect și unde exact a greșit?",
        "max_tokens": 350,
    },
    {
        "id": "HW3_ocr_integral_bac",
        "image": IMG2,
        "system": (
            "Ты точный OCR-модуль для рукописных тетрадей по математике. "
            "Перепиши построчно ВСЕ формулы с фото в LaTeX, включая все пределы интегрирования, дроби, скобки и степени."
        ),
        "prompt": "Перепиши точно построчно заголовок и все 4 строки рукописного решения интеграла с фото в формате LaTeX.",
        "max_tokens": 450,
    },
    {
        "id": "HW4_grade_integral_check",
        "image": IMG2,
        "system": "Ты преподаватель математики (БАК Молдова). Проверь рукописное решение на фото пошагово и кратко скажи (2-3 предложения), верно ли оно или есть ошибка.",
        "prompt": "Проверь решение интеграла на фото. Всё ли верно в каждом шаге?",
        "max_tokens": 350,
    },
    {
        "id": "HW5_ocr_cone_and_comb_raw",
        "image": IMG3,
        "system": (
            "Ты точный OCR-модуль для рукописных тетрадей по математике. "
            "Считай все подписи на чертеже, формулы справа и рукописное решение снизу (игнорируй зачёркнутое слово). "
            "НЕ исправляй математические ошибки ученика!"
        ),
        "prompt": "1) Выпиши все размеры с чертежа конуса и формулы справа. 2) Перепиши точно все 3 строки комбинаторного уравнения снизу, как написал ученик.",
        "max_tokens": 500,
    },
    {
        "id": "HW6_grade_comb_mistake_ru",
        "image": IMG3,
        "system": (
            "Ты репетитор по математике XII класса. Посмотри на фото: проверь задачу с конусом сверху и уравнение с C_{x+1}^{x-1} снизу. "
            "Скажи кратко (3-4 предложения), что верно, а в какой строке допущена ошибка (НЕ называй ответ x=2!)."
        ),
        "prompt": "Проверь обе задачи на этой странице тетради. Где ученик ошибся?",
        "max_tokens": 400,
    },
]


def call_ollama_vision(model: str, system: str, prompt: str, image_path: str, max_tokens: int) -> dict:
    with open(image_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")

    payload = {
        "model": model,
        "stream": False,
        "think": False,
        "keep_alive": "10m",
        "options": {"temperature": 0.1, "num_predict": max_tokens, "num_ctx": 4096},
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt, "images": [b64]},
        ],
    }

    req = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err = e.read().decode("utf-8", errors="replace")
        if "think" in err.lower() or e.code == 400:
            payload.pop("think", None)
            req2 = urllib.request.Request(
                OLLAMA_URL,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req2, timeout=180) as resp2:
                data = json.loads(resp2.read().decode("utf-8"))
        else:
            raise

    wall_s = time.perf_counter() - t0
    msg = data.get("message", {})
    eval_count = data.get("eval_count", 0) or 0
    eval_ns = data.get("eval_duration", 0) or 0
    tps = (eval_count / (eval_ns / 1e9)) if eval_ns > 0 else 0.0
    return {
        "content": (msg.get("content") or "").strip(),
        "wall_s": round(wall_s, 2),
        "eval_tokens": eval_count,
        "tps": round(tps, 1),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    args = parser.parse_args()

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r"[^a-zA-Z0-9._-]+", "_", args.model)
    out_path = RESULTS_DIR / f"{slug}.json"

    print(f"=== HANDWRITING BENCHMARK: {args.model} ===", flush=True)
    rows = []
    for idx, c in enumerate(HW_CASES, 1):
        try:
            r = call_ollama_vision(args.model, c["system"], c["prompt"], c["image"], c["max_tokens"])
            rows.append({"id": c["id"], **r})
            print(f"[{idx}/6] {c['id']:26s} -> {r['wall_s']}s | {r['tps']} tok/s | {r['eval_tokens']} tok", flush=True)
        except Exception as exc:
            rows.append({"id": c["id"], "error": str(exc)})
            print(f"[{idx}/6] {c['id']:26s} -> ERROR: {exc}", flush=True)

    avg_s = round(sum(r.get("wall_s", 0) for r in rows) / max(1, len(rows)), 2)
    avg_tps = round(sum(r.get("tps", 0) for r in rows) / max(1, len(rows)), 1)
    out_path.write_text(json.dumps({"model": args.model, "avg_wall_s": avg_s, "avg_tps": avg_tps, "results": rows}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved -> {out_path}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
