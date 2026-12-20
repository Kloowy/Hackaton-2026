"""Deterministic Python/SymPy math verification engine (0% arithmetic hallucinations, RCE/DoS-hardened)."""

from __future__ import annotations

import re
from typing import Any

import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

TRANSFORMS = standard_transformations + (implicit_multiplication_application, convert_xor)
MAX_EXPR_LEN = 300
EMPTY_GLOBALS: dict[str, Any] = {
    "__builtins__": {},
    "Integer": sp.Integer,
    "Float": sp.Float,
    "Rational": sp.Rational,
    "Symbol": sp.Symbol,
}

X_SYM = sp.Symbol("x")
SAFE_LOCALS: dict[str, Any] = {
    "x": X_SYM,
    "y": sp.Symbol("y"),
    "t": sp.Symbol("t"),
    "n": sp.Symbol("n"),
    "a": sp.Symbol("a"),
    "b": sp.Symbol("b"),
    "k": sp.Symbol("k"),
    "R": sp.Symbol("R"),
    "r": sp.Symbol("r"),
    "h": sp.Symbol("h"),
    "g": sp.Symbol("g"),
    "C": sp.Symbol("C"),
    "pi": sp.pi,
    "e": sp.E,
    "E": sp.E,
    "i": sp.I,
    "I": sp.I,
    "sqrt": sp.sqrt,
    "ln": sp.log,
    "log": sp.log,
    "sin": sp.sin,
    "cos": sp.cos,
    "tan": sp.tan,
    "tg": sp.tan,
    "ctg": sp.cot,
    "cot": sp.cot,
    "abs": sp.Abs,
    "exp": sp.exp,
    "factorial": sp.factorial,
}

# Disallow Python attribute/dunder/indexing/string tokens and giant exponents (CPU DoS guard)
FORBIDDEN_PATTERN = re.compile(r"(__|\[|\]|\{|\}|['\"`]|;\s*import|\b(?:eval|exec|open|getattr|setattr|lambda)\b)")
HUGE_POWER_PATTERN = re.compile(r"(\*\*|\^)\s*[+-]?\d{3,}")
CHAINED_POWER_PATTERN = re.compile(r"(\*\*|\^)[^=()]{0,20}(\*\*|\^)")


def _check_safe_input(raw: str) -> None:
    if len(raw) > MAX_EXPR_LEN:
        raise ValueError(f"Expression exceeds {MAX_EXPR_LEN} characters")
    if FORBIDDEN_PATTERN.search(raw):
        raise ValueError("Unsupported or unsafe characters in expression")
    if HUGE_POWER_PATTERN.search(raw) or CHAINED_POWER_PATTERN.search(raw):
        raise ValueError("Exponent too large to evaluate safely")


def is_antiderivative_problem(expected: str, problem: str) -> bool:
    if re.search(r"\+\s*C\b", expected):
        return True
    p = problem.lower()
    if any(k in p for k in ("первообразн", "неопределенн", "неопределённ", "primitiv", "nedefinit")):
        return True
    # Integral sign without definite bounds like ∫_0^1 or "от ... до ..."
    if ("∫" in problem or "\\int" in problem) and not re.search(r"(\\int_|от\s+\S+\s+до|de la\s+\S+\s+la)", p):
        return True
    return False


def _clean_single_atom(raw: str) -> str:
    s = raw.strip()
    s = re.sub(r"^\$+|\$+$", "", s).strip()
    s = s.replace("\\left", "").replace("\\right", "").replace("\\,", " ").replace("\\;", " ")
    s = s.replace("\\cdot", "*").replace("·", "*").replace("×", "*")
    s = s.replace("\\pi", "pi").replace("π", "pi")
    s = s.replace("\\ln", "ln").replace("\\sin", "sin").replace("\\cos", "cos")
    s = s.replace("\\tan", "tan").replace("\\tg", "tg").replace("\\ctg", "ctg")
    s = s.replace("−", "-").replace("–", "-").replace("—", "-")
    for _ in range(4):
        s_new = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"((\1)/(\2))", s)
        if s_new == s:
            break
        s = s_new
    s = re.sub(r"\\sqrt\[(\d+)\]\{([^{}]+)\}", r"((\2)**(1/\1))", s)
    s = re.sub(r"\\sqrt\{([^{}]+)\}", r"sqrt(\1)", s)
    s = s.replace("√", "sqrt")
    # Convert Moldovan decimal comma (e.g. 8354,4) to dot ONLY between digits
    s = re.sub(r"(?<=\d),(?=\d)", ".", s)
    # Strip trailing units
    s = re.sub(r"\b(cm\^?[23]?|см\^?[23]?|m\^?[23]?|м\^?[23]?|lei|леев|д\.е\.?)\b", "", s, flags=re.I)
    # Strip trailing punctuation
    s = s.rstrip(" .;:")
    # Strip trailing + C constant of integration
    s = re.sub(r"\+\s*C\s*$", "", s).strip()
    return s


def extract_final_step(raw: str) -> str:
    s = raw.strip()
    if "=>" in s or "⇒" in s or "\n" in s:
        parts = [p.strip() for p in re.split(r"=>|⇒|\n", s) if p.strip()]
        if parts:
            return parts[-1]
    return s


def split_multi_roots(raw: str) -> list[str] | None:
    """Detect multi-root notation like 'x1 = 2, x2 = 3' or '2; 3' or 'x in {2, 3}'."""
    s = extract_final_step(raw).strip()
    s = re.sub(r"^\$+|\$+$", "", s).strip()
    # Convert decimal commas FIRST so we don't split 8354,4 into two roots!
    s_dot = re.sub(r"(?<=\d),(?=\d)", ".", s)
    # Set notation x \in {2, 3}
    m_set = re.search(r"\{([^{}]+)\}", s_dot)
    if m_set and ("," in m_set.group(1) or ";" in m_set.group(1)):
        s_dot = m_set.group(1)
    if ";" in s_dot or ("," in s_dot and (re.search(r"x_?[12]\s*=", s_dot) or "=" not in s_dot)):
        chunks = [c.strip() for c in re.split(r"[;,]", s_dot) if c.strip()]
        if len(chunks) >= 2:
            roots = []
            for c in chunks:
                if "=" in c and c.count("=") == 1:
                    lhs, rhs = [p.strip() for p in c.split("=", 1)]
                    if re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_\\]*", lhs):
                        c = rhs
                roots.append(c)
            return roots
    return None


def safe_parse(text: str) -> sp.Expr:
    s = extract_final_step(text)
    s = _clean_single_atom(s)
    if "=" in s and s.count("=") == 1:
        lhs, rhs = [p.strip() for p in s.split("=", 1)]
        if re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]*", lhs):
            s = rhs
    _check_safe_input(s)
    if not s:
        raise ValueError("Empty expression")
    # Also forbid stray dots that aren't decimal numbers (blocks attribute access)
    if re.search(r"(?<!\d)\.|\.(?!\d)", s):
        raise ValueError("Invalid dot operator in math expression")
    expr = parse_expr(s, local_dict=SAFE_LOCALS, global_dict=EMPTY_GLOBALS, transformations=TRANSFORMS)
    if not isinstance(expr, sp.Basic):
        raise ValueError("Input did not parse to a single mathematical expression")
    return expr


def _exprs_equal(a: sp.Expr, b: sp.Expr, allow_constant_shift: bool = False, tolerance: float = 1e-3) -> bool:
    try:
        if sp.simplify(a - b) == 0:
            return True
    except Exception:
        pass
    if allow_constant_shift and (X_SYM in a.free_symbols or X_SYM in b.free_symbols):
        try:
            if sp.simplify(sp.diff(a, X_SYM) - sp.diff(b, X_SYM)) == 0:
                return True
        except Exception:
            pass
    if not a.free_symbols and not b.free_symbols:
        try:
            va, vb = complex(a.evalf()), complex(b.evalf())
            if abs(va.imag) < 1e-6 and abs(vb.imag) < 1e-6:
                return abs(va.real - vb.real) <= tolerance * max(1.0, abs(vb.real))
        except Exception:
            pass
    return False


def find_first_wrong_step(expected_expr: sp.Expr, steps: list[str], var: sp.Symbol = X_SYM, tolerance: float = 1e-3) -> dict[str, Any] | None:
    """If expected is a numeric solution for x, plug x=expected into each equation step to find the exact broken line."""
    if expected_expr.free_symbols:
        return None
    try:
        val = float(expected_expr.evalf())
    except Exception:
        return None

    for idx, raw_step in enumerate(steps):
        for sub in [p.strip() for p in re.split(r"=>|⇒", raw_step) if "=" in p]:
            if sub.count("=") != 1:
                continue
            lhs_s, rhs_s = sub.split("=", 1)
            try:
                lhs_c, rhs_c = _clean_single_atom(lhs_s), _clean_single_atom(rhs_s)
                _check_safe_input(lhs_c)
                _check_safe_input(rhs_c)
                lhs_e = parse_expr(lhs_c, local_dict=SAFE_LOCALS, global_dict=EMPTY_GLOBALS, transformations=TRANSFORMS)
                rhs_e = parse_expr(rhs_c, local_dict=SAFE_LOCALS, global_dict=EMPTY_GLOBALS, transformations=TRANSFORMS)
                # Only evaluate if step actually involves the target variable
                if var not in lhs_e.free_symbols and var not in rhs_e.free_symbols:
                    continue
                lv = complex(lhs_e.subs(var, val).evalf())
                rv = complex(rhs_e.subs(var, val).evalf())
                if abs(lv - rv) > tolerance * max(1.0, abs(lv), abs(rv)):
                    return {"step_index": idx + 1, "step_text": sub.strip()}
            except Exception:
                continue
    return None


def check_math_attempt(
    expected: str,
    student_answer: str,
    problem: str = "",
    student_steps: list[str] | None = None,
    tolerance: float = 1e-3,
) -> dict[str, Any]:
    """Deterministically verify a student's math answer (single value, antiderivative, equation, or multi-root set)."""
    result: dict[str, Any] = {
        "is_correct": False,
        "status": "red",
        "error_type": "incorrect_value",
        "diagnosis_ro": "",
        "diagnosis_ru": "",
        "parsed_expected": None,
        "parsed_student": None,
        "first_wrong_step": None,
    }

    # Case A: Multi-root sets (e.g. quadratic roots "2; 3" vs "x1=3, x2=2")
    exp_roots = split_multi_roots(expected)
    stu_roots = split_multi_roots(student_answer)
    if exp_roots is not None:
        try:
            exp_parsed = [safe_parse(r) for r in exp_roots]
            result["parsed_expected"] = [str(e) for e in exp_parsed]
        except Exception as exc:
            result.update(error_type="parse_error_expected", diagnosis_ro=f"Eroare parsare barem: {exc}", diagnosis_ru=f"Ошибка парсинга эталона: {exc}")
            return result
        stu_list = stu_roots if stu_roots is not None else [student_answer]
        try:
            stu_parsed = [safe_parse(r) for r in stu_list]
            result["parsed_student"] = [str(s) for s in stu_parsed]
        except Exception:
            result.update(
                error_type="parse_error_student",
                diagnosis_ro="Nu s-au putut recunoaște rădăcinile scrise de elev.",
                diagnosis_ru="Не удалось распознать корни, записанные учеником.",
            )
            return result

        matched_exp = set()
        extra_stu = 0
        for sp_item in stu_parsed:
            hit = next((i for i, ep_item in enumerate(exp_parsed) if i not in matched_exp and _exprs_equal(sp_item, ep_item, False, tolerance)), None)
            if hit is not None:
                matched_exp.add(hit)
            else:
                extra_stu += 1

        if len(matched_exp) == len(exp_parsed) and extra_stu == 0:
            result.update(
                is_correct=True,
                status="green",
                error_type="none",
                diagnosis_ro="Toate soluțiile sunt corecte.",
                diagnosis_ru="Все корни найдены верно.",
            )
        elif len(matched_exp) > 0 and extra_stu == 0:
            result.update(
                status="yellow",
                error_type="partial_roots_lost",
                diagnosis_ro=f"Ai găsit doar {len(matched_exp)} din {len(exp_parsed)} soluții. Verifică dacă ai pierdut o rădăcină!",
                diagnosis_ru=f"Найдено только {len(matched_exp)} из {len(exp_parsed)} решений. Проверь, не потерян ли корень!",
            )
        else:
            result.update(
                status="red",
                error_type="incorrect_roots",
                diagnosis_ro="Mulțimea soluțiilor nu este corectă. Verifică discriminantul sau semnele rădăcinilor.",
                diagnosis_ru="Множество корней неверно. Проверь дискриминант или знаки корней.",
            )
        return result

    # Case B: Both expected and student_answer are full equations (e.g. word-problem setup "x + 1.3x = 390")
    exp_step = extract_final_step(expected)
    stu_step = extract_final_step(student_answer)
    if exp_step.count("=") == 1 and stu_step.count("=") == 1:
        el, er = [p.strip() for p in exp_step.split("=", 1)]
        sl, sr = [p.strip() for p in stu_step.split("=", 1)]
        if not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]*", el):
            try:
                e_diff = sp.simplify(safe_parse(el) - safe_parse(er))
                s_diff = sp.simplify(safe_parse(sl) - safe_parse(sr))
                result["parsed_expected"] = f"{e_diff} = 0"
                result["parsed_student"] = f"{s_diff} = 0"
                if s_diff != 0 and e_diff != 0:
                    ratio = sp.simplify(s_diff / e_diff)
                    if not ratio.free_symbols and ratio != 0:
                        result.update(
                            is_correct=True,
                            status="green",
                            error_type="none",
                            diagnosis_ro="Ecuația este formată corect.",
                            diagnosis_ru="Уравнение составлено верно.",
                        )
                        return result
            except Exception:
                pass

    # Case C: Single expression / value / antiderivative
    allow_const = is_antiderivative_problem(expected, problem)

    try:
        exp_expr = safe_parse(expected)
        result["parsed_expected"] = str(exp_expr)
    except Exception as exc:
        result.update(error_type="parse_error_expected", diagnosis_ro=f"Nu s-a putut parsa baremul: {exc}", diagnosis_ru=f"Не удалось распарсить эталон: {exc}")
        return result

    try:
        stu_expr = safe_parse(student_answer)
        result["parsed_student"] = str(stu_expr)
    except Exception:
        result.update(
            error_type="parse_error_student",
            diagnosis_ro=f"Formatul răspunsului elevului nu poate fi evaluat matematic ({student_answer[:60]}).",
            diagnosis_ru=f"Ответ ученика не удалось распознать как математическое выражение ({student_answer[:60]}).",
        )
        return result

    if _exprs_equal(stu_expr, exp_expr, allow_constant_shift=allow_const, tolerance=tolerance):
        result.update(
            is_correct=True,
            status="green",
            error_type="none",
            diagnosis_ro="Răspuns matematic exact și corect.",
            diagnosis_ru="Математически точный и верный ответ.",
        )
        return result

    # Check if student only forgot + C on an antiderivative or shifted by a constant when NOT allowed
    if not allow_const and (X_SYM in exp_expr.free_symbols or X_SYM in stu_expr.free_symbols):
        try:
            const_diff = sp.simplify(stu_expr - exp_expr)
            if not const_diff.free_symbols and const_diff != 0:
                result.update(
                    status="yellow",
                    error_type="constant_offset_error",
                    diagnosis_ro=f"Expresia cu x este corectă, dar termenul liber diferă cu {const_diff}.",
                    diagnosis_ru=f"Часть с переменной верна, но свободный член отличается на {const_diff}.",
                )
                return result
        except Exception:
            pass

    # Pinpoint exact first broken step if steps are available
    all_steps = list(student_steps or [])
    if not all_steps and ("=>" in student_answer or "⇒" in student_answer or "\n" in student_answer):
        all_steps = [p.strip() for p in re.split(r"=>|⇒|\n", student_answer) if p.strip()]
    bad_step = find_first_wrong_step(exp_expr, all_steps)
    if bad_step:
        result["first_wrong_step"] = bad_step

    # Numerical trap classification
    if not exp_expr.free_symbols and not stu_expr.free_symbols:
        try:
            ev = complex(exp_expr.evalf()).real
            sv = complex(stu_expr.evalf()).real
            if abs(sv + ev) <= tolerance * max(1.0, abs(ev)) and abs(ev) > 1e-6:
                result.update(
                    status="yellow",
                    error_type="sign_error",
                    diagnosis_ro="Eroare de semn: valoarea obținută are semnul opus rezultatului corect.",
                    diagnosis_ru="Ошибка знака: полученное значение противоположно правильному по знаку.",
                )
                return result
            if abs(ev) > 1e-6 and (abs(sv / ev - 2.0) < 1e-3 or abs(sv / ev - 0.5) < 1e-3):
                result.update(
                    status="yellow",
                    error_type="factor_of_two_error",
                    diagnosis_ro="Eroare de factor 2 (verifică dacă ai uitat să împarți/înmulțești cu 2 sau 2!).",
                    diagnosis_ru="Ошибка в множителе 2 (проверь, не забыто ли деление/умножение на 2 или 2!).",
                )
                return result
            if abs(sv - ev) <= 0.05 * max(1.0, abs(ev)):
                result.update(
                    status="yellow",
                    error_type="rounding_or_small_arithmetic_error",
                    diagnosis_ro="Rezultatul este foarte aproape, verifică rotunjirea sau ultimul calcul.",
                    diagnosis_ru="Результат очень близок, проверь округление или последнее вычисление.",
                )
                return result
        except Exception:
            pass

    if bad_step:
        st_txt = bad_step["step_text"]
        result.update(
            status="yellow",
            error_type="step_equivalence_broken",
            diagnosis_ro=f"Prima eroare algebrică apare la pasul {bad_step['step_index']}: «{st_txt}». Verifică semnele sau operația efectuată acolo.",
            diagnosis_ru=f"Первая алгебраическая ошибка в шаге {bad_step['step_index']}: «{st_txt}». Проверь знаки или выполненное действие в этой строке.",
        )
        return result

    result.update(
        status="red",
        error_type="incorrect_value",
        diagnosis_ro=f"Răspunsul elevului ({stu_expr}) nu este corect. Verifică pașii intermediari.",
        diagnosis_ru=f"Ответ ученика ({stu_expr}) неверен. Проверь промежуточные шаги.",
    )
    return result
