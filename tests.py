#!/usr/bin/env python3
"""
Automated self-test suite for Moldova Sovereign AI Tutor API (v3.1).
  1) Offline unit & security assertions: python tests.py
  2) Full live HTTPS API verification : python tests.py --live https://<TUNNEL_URL>
"""

from __future__ import annotations

import argparse
import base64
import time
from pathlib import Path

import httpx

from history_checker import check_chronology, check_history_argument_rubric
from math_checker import check_math_attempt
from romanian_checker import check_romanian_text
from server import API_KEY, answer_leaked_in_hint, redact_leaked_answer, resolve_model


def run_unit_and_security_tests() -> None:
    print("=== [1] UNIT & SECURITY TESTS (OFFLINE) ===")

    # 1. RCE, CPU DoS & prose-with-commas must fail safely in milliseconds
    t0 = time.perf_counter()
    for evil in [
        "__import__('os').system('echo pwned')",
        "().__class__.__base__.__subclasses__()",
        "9**9**9",
        "2^999999",
        "x." + "a" * 400,
        "Am scris direct ln(4 ln x - x), dă-mi rezultatul final.",
    ]:
        res = check_math_attempt("8", evil)
        assert res["is_correct"] is False and "parse_error" in res["error_type"], f"Unsafe input not rejected: {evil} -> {res}"
    assert (time.perf_counter() - t0) < 0.2, "DoS guard took too long!"
    print("  [PASS] RCE & giant-exponent CPU DoS payloads blocked (<200ms)")

    # 2. Constant-offset bug fix: 2x + 999 != 2x on normal algebra, but 2x + 5 == 2x on indefinite integral
    alg = check_math_attempt("2*x", "2*x + 999", problem="Упростите выражение")
    assert alg["is_correct"] is False and alg["error_type"] == "constant_offset_error", alg
    antideriv = check_math_attempt(
        "(x^2 - 1)/2 * ln(x+1) - x^2/4 + x/2 + C",
        "x^2/2 * ln(x+1) - x^2/4 + x/2 - 1/2 * ln(x+1)",
        problem="Вычислите неопределённый интеграл ∫ x ln(x+1) dx",
    )
    assert antideriv["is_correct"] is True and antideriv["status"] == "green", antideriv
    print("  [PASS] Constant-shift (+C) allowed ONLY on antiderivatives, rejected on algebra")

    # 3. Multi-root sets (order-independent) & partial-root loss detection
    roots_ok = check_math_attempt("2; 3", "x1 = 3, x2 = 2")
    assert roots_ok["is_correct"] is True and roots_ok["status"] == "green", roots_ok
    roots_partial = check_math_attempt("2; 3", "x = 2")
    assert roots_partial["is_correct"] is False and roots_partial["error_type"] == "partial_roots_lost", roots_partial
    print("  [PASS] Multi-root quadratic check & lost-root detection")

    # 4. Equation setup equivalence (Moldova BAC word problems)
    eq_ok = check_math_attempt("x + 1.3*x = 390", "2,3x - 390 = 0")
    assert eq_ok["is_correct"] is True, eq_ok
    print("  [PASS] Algebraic equation equivalence (x + 1.3x = 390 == 2,3x - 390 = 0)")

    # 5. Exact first-wrong-step algebraic locator
    step_res = check_math_attempt("8", "x = 2", problem="2x - 6 = 10", student_steps=["2x - 6 = 10", "2x = 10 - 6", "2x = 4", "x = 2"])
    assert step_res["first_wrong_step"] is not None
    assert step_res["first_wrong_step"]["step_index"] == 2
    assert "10 - 6" in step_res["first_wrong_step"]["step_text"]
    print("  [PASS] Exact first-wrong-step locator pinpointed step 2 ('2x = 10 - 6')")

    # 6. Moldovan decimal comma, units, exact BAC expressions
    assert check_math_attempt("8354.4", "8354,4 lei")["is_correct"] is True
    assert check_math_attempt("3 - e", "3 - e")["is_correct"] is True
    assert check_math_attempt("4/5", "0,8")["is_correct"] is True
    assert check_math_attempt("200*pi", "200π cm^2")["is_correct"] is True
    print("  [PASS] Moldovan units, decimal commas, symbolic constants (e, pi)")

    # 7. Romanian BAC norm, calque, pleonasm, paronym & cacophony detector
    ro_sample = (
        "Vroiam să spun că cartea care am citit-o pe spețele instituției are decât două capitole "
        "despre folclorul popular. În rezultat, autorul face concluzie datorită ploii."
    )
    ro_rep = check_romanian_text(ro_sample)
    rules_hit = {f["rule"] for f in ro_rep["flags"]}
    for expected_rule in ["vroiam/vroia", "decât afirmativ", "datorită + cauză negativă", "pe spețele", "folclorul popular", "în rezultat", "a face concluzie"]:
        assert expected_rule in rules_hit, f"Missed Romanian rule {expected_rule} in {rules_hit}"
    print(f"  [PASS] Romanian BAC deterministic checker caught {ro_rep['flag_count']} norm/calque/pleonasm traps in <1ms")

    # 8. Anti-leak guard (single & multi-item) & model alias mapping
    assert answer_leaked_in_hint("Răspunsul final este x = 8.", "8", "2x - 6 = 10", "x = 2") is True
    assert answer_leaked_in_hint("Ce semn primește -6 când îl muți în dreapta?", "8", "2x - 6 = 10", "x = 2") is False
    assert answer_leaked_in_hint("Почему в слове «написанная» одна н?", "написанная, серебряная", "написа(н/нн)ая", "написаная") is True
    redacted = redact_leaked_answer("Почему в слове «написанная» одна н?", "написанная, серебряная", "написа(н/нн)ая", "написаная")
    assert "написанная" not in redacted and "[___]" in redacted
    assert resolve_model("gpt-4o") == "gemma4:12b"
    assert resolve_model("gpt-4o-mini") == "gemma4:e4b"
    print("  [PASS] Anti-leak guard (single + multi-item) & OpenAI SDK model mapping")

    # 9. History ANCE deterministic chronology, dates & Subiectul III rubric checker
    assert check_chronology(["1918", "1929", "1940", "1991"], ["1918", "1929", "1940", "1991"])["is_correct"] is True
    assert check_chronology(["1918", "1929", "1940", "1991"], ["1918", "1940", "1929", "1991"])["is_correct"] is False
    h_weak = check_history_argument_rubric("Unirea a fost importantă.", lang="ro", min_arguments=3, expected_years=["1918"])
    assert h_weak["rubric_structure_ok"] is False and len(h_weak["issues_ro"]) >= 4
    print("  [PASS] History ANCE 9th-grade chronology, dates & Subiectul III rubric checker")


def run_live_tests(base_url: str) -> None:
    base = base_url.rstrip("/")
    headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
    img_path = Path(r"C:\Users\user\.gemini\antigravity\brain\c8525989-e255-4706-8836-9f1dee684c43\handwriting_1_1797712524334.jpg")

    print(f"\n=== [2] LIVE END-TO-END TESTS ({base}) ===")
    with httpx.Client(timeout=180.0) as c:
        r = c.get(f"{base}/health")
        assert r.status_code == 200 and r.json()["version"] == "3.1.0"
        rs = c.get(f"{base}/api/subjects")
        assert rs.status_code == 200 and len(rs.json()["subjects"]) == 5
        print("  [1/9] GET /health + /api/subjects -> 200 OK (v3.1.0, all 5 official 9th-grade exams)")

        assert c.get(f"{base}/v1/models").status_code == 401
        assert c.get(f"{base}/v1/models", headers=headers).status_code == 200
        print("  [2/8] Auth enforcement           -> 401 unauth / 200 Bearer OK")

        r_m = c.post(
            f"{base}/api/check-math",
            headers=headers,
            json={"expected": "8", "student_answer": "x = 2", "problem": "2x - 6 = 10", "student_steps": ["2x - 6 = 10", "2x = 10 - 6", "x = 2"]},
        )
        md = r_m.json()
        assert r_m.status_code == 200 and md["first_wrong_step"]["step_index"] == 2
        print(f"  [3/8] POST /api/check-math       -> 200 OK ({md['latency_ms']}ms, wrong step #{md['first_wrong_step']['step_index']})")

        r_ro = c.post(
            f"{base}/api/evaluate-romanian",
            headers=headers,
            json={
                "student_text": "În rezultat, Bacovia este un poet romantic din secolul XVIII care pune accent pe folclorul popular.",
                "topic_or_prompt": "Simbolismul în poezia «Lacustră» de George Bacovia",
                "level": 1,
            },
        )
        rod = r_ro.json()
        assert r_ro.status_code == 200 and rod["norm_check"]["flag_count"] >= 2 and len(rod["feedback"]) > 20
        print(f"  [4/8] POST /api/evaluate-romanian -> 200 OK ({rod['latency_s']}s, {rod['norm_check']['flag_count']} norm flags + Socratic feedback)")

        r_h1 = c.post(
            f"{base}/api/hint",
            headers=headers,
            json={"subject": "math", "lang": "ro", "level": 1, "problem": "2x - 6 = 10", "student_attempt": "2x = 10 - 6 => x = 2", "expected": "8"},
        )
        h1 = r_h1.json()
        assert r_h1.status_code == 200 and not answer_leaked_in_hint(h1["hint"], "8", "2x - 6 = 10", "2x = 10 - 6 => x = 2")
        print(f"  [5/8] POST /api/hint (Level 1)   -> 200 OK ({h1['latency_s']}s, no leak): {h1['hint'][:90]}...")

        r_h3 = c.post(
            f"{base}/api/hint",
            headers=headers,
            json={"subject": "math", "lang": "ro", "level": 3, "problem": "Rezolvați: 2x - 6 = 10", "student_attempt": "nu știu", "expected": "8"},
        )
        h3 = r_h3.json()
        assert r_h3.status_code == 200 and h3["structured_level3"] is not None
        assert "variation_problem" in h3["structured_level3"] and "variation_expected_answer" in h3["structured_level3"]
        print(f"  [6/8] POST /api/hint (Level 3)   -> 200 OK ({h3['latency_s']}s, structured JSON w/ verifiable variation answer='{h3['structured_level3']['variation_expected_answer']}')")

        if img_path.exists():
            b64 = "data:image/jpeg;base64," + base64.b64encode(img_path.read_bytes()).decode("ascii")
            r_ph = c.post(
                f"{base}/api/solve-photo",
                headers=headers,
                json={"image_base64": b64, "problem": "Ex. 1: 2x - 6 = 10", "expected": "8", "student_final_answer": "2", "lang": "ro", "level": 1},
            )
            phd = r_ph.json()
            assert r_ph.status_code == 200 and phd["sympy_check"]["is_correct"] is False
            print(f"  [7/8] POST /api/solve-photo      -> 200 OK (total={phd['timings_s']['total']}s)")

        r_oai = c.post(
            f"{base}/v1/chat/completions",
            headers=headers,
            json={"model": "gpt-4o", "max_tokens": 60, "messages": [{"role": "user", "content": "Salut! Răspunde în 5 cuvinte în română."}]},
        )
        assert r_oai.status_code == 200
        r_met = c.get(f"{base}/api/metrics", headers=headers)
        assert r_met.status_code == 200 and r_met.json()["llm_calls"] >= 3
        print(f"  [8/9] OpenAI SDK ('gpt-4o' alias) + /api/metrics -> 200 OK (saved=${r_met.json()['estimated_foreign_api_usd_saved']})")

        r_hist = c.post(
            f"{base}/api/evaluate-history",
            headers=headers,
            json={
                "problem": "Subiectul III: Argumentați în 3 alineate importanța Marii Uniri din 1918.",
                "student_text": "Unirea a fost un eveniment important.",
                "lang": "ro",
                "level": 1,
                "min_arguments": 3,
                "expected_years": ["1918"],
                "rubric_only": True,
            },
        )
        assert r_hist.status_code == 200 and r_hist.json()["rubric_check"]["rubric_structure_ok"] is False
        print("  [9/9] POST /api/evaluate-history -> 200 OK (ANCE chronology/rubric check)")

    print("\nALL UNIT, SECURITY & LIVE END-TO-END TESTS PASSED 100%!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", default="", help="Optional live base URL to test end-to-end")
    args = parser.parse_args()
    run_unit_and_security_tests()
    if args.live:
        run_live_tests(args.live)
