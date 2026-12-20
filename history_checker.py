"""Deterministic verifier for Moldova 9th-grade ANCE 'Istoria românilor și universală' (<1ms, 0% hallucinations)."""

from __future__ import annotations

import re
from typing import Any

# Official 9th-grade ANCE Moldova key chronological milestones (20th century Moldovan, Romanian & World History)
CONNECTORS_RO = re.compile(
    r"\b(?:deoarece|pentru\s+că|întrucât|fiindcă|astfel|prin\s+urmare|în\s+consecință|drept\s+urmare|ca\s+urmare|cauz\w+|efect\w+|argument\w+)\b",
    re.I,
)
CONNECTORS_RU = re.compile(
    r"\b(?:потому\s+что|так\s+как|поскольку|вследствие|в\s+результате|поэтому|следовательно|причин\w+|последстви\w+|аргумент\w+)\b",
    re.I,
)
YEAR_RE = re.compile(r"\b(1[4-9]\d{2}|20[0-2]\d)\b")


def check_chronology(expected_order: list[str], student_order: list[str]) -> dict[str, Any]:
    """Deterministically verify chronological ordering of historical events/letters/years."""
    exp = [e.strip().lower() for e in expected_order if e.strip()]
    stu = [s.strip().lower() for s in student_order if s.strip()]
    if not exp:
        return {"is_correct": False, "status": "red", "error_type": "empty_expected", "misplaced_positions": []}

    exact = exp == stu
    if exact:
        return {
            "is_correct": True,
            "status": "green",
            "error_type": "none",
            "matched_positions": len(exp),
            "total_positions": len(exp),
            "misplaced_positions": [],
            "diagnosis_ro": "Ordinea cronologică este complet corectă.",
            "diagnosis_ru": "Хронологическая последовательность полностью верна.",
        }

    misplaced = []
    for idx in range(max(len(exp), len(stu))):
        e_val = exp[idx] if idx < len(exp) else None
        s_val = stu[idx] if idx < len(stu) else None
        if e_val != s_val:
            misplaced.append({"position": idx + 1, "student": s_val})

    matched = len(exp) - len([m for m in misplaced if m["position"] <= len(exp)])
    status = "yellow" if matched >= max(1, len(exp) // 2) else "red"
    return {
        "is_correct": False,
        "status": status,
        "error_type": "chronology_order_error",
        "matched_positions": matched,
        "total_positions": len(exp),
        "misplaced_positions": misplaced,
        "diagnosis_ro": f"Ordinea cronologică are erori la pozițiile {[m['position'] for m in misplaced]} ({matched}/{len(exp)} corecte).",
        "diagnosis_ru": f"Ошибки в хронологическом порядке на позициях {[m['position'] for m in misplaced]} ({matched}/{len(exp)} верно).",
    }


def check_historical_dates(expected_years: list[str], student_text: str) -> dict[str, Any]:
    """Deterministically check whether required historical years/dates appear accurately in student's answer."""
    exp_years = [y.strip() for y in expected_years if y.strip()]
    found_years = YEAR_RE.findall(student_text)
    found_set = set(found_years)

    matched = [y for y in exp_years if y in found_set]
    missing = [y for y in exp_years if y not in found_set]
    is_ok = len(missing) == 0 and len(exp_years) > 0

    return {
        "is_correct": is_ok,
        "status": "green" if is_ok else ("yellow" if matched else "red"),
        "matched_years": matched,
        "missing_count": len(missing),  # hide exact missing years from student UI to prevent leak!
        "student_years_found": found_years,
        "diagnosis_ro": (
            "Datele cronologice esențiale sunt corecte."
            if is_ok
            else f"Lipsesc sau sunt greșite {len(missing)} repere cronologice din răspuns (găsite corect: {len(matched)}/{len(exp_years)})."
        ),
        "diagnosis_ru": (
            "Ключевые исторические даты указаны верно."
            if is_ok
            else f"Отсутствуют или неверны {len(missing)} хронологические даты (верно: {len(matched)}/{len(exp_years)})."
        ),
    }


def check_history_argument_rubric(
    student_text: str,
    lang: str = "ro",
    min_arguments: int = 3,
    expected_years: list[str] | None = None,
    expected_order: list[str] | None = None,
    student_order: list[str] | None = None,
) -> dict[str, Any]:
    """
    Deterministic ANCE 9th-grade Subiectul III & II checker:
      - Checks paragraph/alineat structure (ANCE explicitly awards points for distinct paragraphs per argument)
      - Checks causal reasoning connectors (logic + cause/effect)
      - Checks presence of concrete historical anchors (years/dates)
      - Optionally verifies exact chronology or expected years deterministically
    """
    text = student_text.strip()
    paragraphs = [p.strip() for p in re.split(r"\n+", text) if len(p.strip()) >= 12]
    words = re.findall(r"[A-Za-zĂÂÎȘȚăâîșțА-Яа-яЁё0-9]+", text)
    years_cited = YEAR_RE.findall(text)
    conn_re = CONNECTORS_RO if lang == "ro" else CONNECTORS_RU
    connectors_found = conn_re.findall(text)

    issues_ro: list[str] = []
    issues_ru: list[str] = []

    if len(words) < 25:
        issues_ro.append("Răspunsul este prea scurt pentru o argumentare de examen (sub 25 de cuvinte).")
        issues_ru.append("Ответ слишком короткий для экзаменационной аргументации (менее 25 слов).")
    if len(paragraphs) < min_arguments and min_arguments > 1:
        issues_ro.append(
            f"Baremul ANCE cere argumente distincte prin alineat (detectate {len(paragraphs)} paragrafe, recomandat cel puțin {min_arguments})."
        )
        issues_ru.append(
            f"Критерии ANCE требуют отдельные абзацы для аргументов (найдено {len(paragraphs)}, нужно минимум {min_arguments})."
        )
    if len(connectors_found) == 0:
        issues_ro.append("Lipsesc conectorii logici cauză-efect (ex: deoarece, prin urmare, în consecință).")
        issues_ru.append("Нет логических связок причина-следствие (например: потому что, вследствие, следовательно).")
    if len(years_cited) == 0:
        issues_ro.append("Nu ai inclus niciun reper cronologic concret (an/perioadă) pentru a susține argumentul.")
        issues_ru.append("Не указано ни одной конкретной даты/года для подкрепления аргумента.")

    chronology_res = check_chronology(expected_order, student_order or []) if expected_order else None
    dates_res = check_historical_dates(expected_years, text) if expected_years else None

    if chronology_res and not chronology_res["is_correct"]:
        issues_ro.append(chronology_res["diagnosis_ro"])
        issues_ru.append(chronology_res["diagnosis_ru"])
    if dates_res and not dates_res["is_correct"]:
        issues_ro.append(dates_res["diagnosis_ro"])
        issues_ru.append(dates_res["diagnosis_ru"])

    # Score out of 4 deterministic rubric pillars
    rubric_ok = len(issues_ro) == 0
    return {
        "rubric_structure_ok": rubric_ok,
        "status": "green" if rubric_ok else ("yellow" if len(issues_ro) <= 2 else "red"),
        "word_count": len(words),
        "paragraph_count": len(paragraphs),
        "expected_min_arguments": min_arguments,
        "causal_connectors_count": len(connectors_found),
        "years_cited": years_cited,
        "chronology_check": chronology_res,
        "dates_check": dates_res,
        "issues_ro": issues_ro,
        "issues_ru": issues_ru,
    }
