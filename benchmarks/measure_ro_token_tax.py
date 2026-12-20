#!/usr/bin/env python3
"""
Reproducible Evidence Script #1: Romanian vs. English vs. Russian Token Tax
Directly answers the hackathon ТЗ:
  "Most models are built for English, so in Romanian they answer worse and spend more tokens on the same text."
  "Which open models handle Romanian best, and how many tokens do they spend on it?"

Measures exact prompt_eval_count via local Ollama on 10 parallel EN / RO / RU Moldovan exam items.
"""

from __future__ import annotations

import json
import urllib.request
from pathlib import Path

OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
OUT_PATH = Path(__file__).parent / "ro_token_tax.json"

PARALLEL_ITEMS = [
    {
        "id": "P1_linear",
        "en": "Solve the equation 2x - 6 = 10 over the set of real numbers. Explain why moving -6 to the right side changes its sign.",
        "ro": "Rezolvați ecuația 2x - 6 = 10 pe mulțimea numerelor reale. Explicați de ce mutarea lui -6 în partea dreaptă îi schimbă semnul.",
        "ru": "Решите уравнение 2x - 6 = 10 на множестве действительных чисел. Объясните, почему перенос -6 в правую часть меняет его знак.",
    },
    {
        "id": "P2_quadratic",
        "en": "Find the real roots of the quadratic equation x^2 - 5x + 6 = 0 using the discriminant formula and verify both solutions.",
        "ro": "Aflați rădăcinile reale ale ecuației de gradul al doilea x^2 - 5x + 6 = 0 folosind formula discriminantului și verificați ambele soluții.",
        "ru": "Найдите действительные корни квадратного уравнения x^2 - 5x + 6 = 0 с помощью формулы дискриминанта и проверьте оба решения.",
    },
    {
        "id": "P3_integral",
        "en": "Compute the definite integral from 1 to e of (4 ln(x) - x)/x dx by splitting the fraction into two simpler terms.",
        "ro": "Calculați integrala definită de la 1 la e din (4 ln(x) - x)/x dx împărțind fracția în doi termeni mai simpli.",
        "ru": "Вычислите определённый интеграл от 1 до e от (4 ln(x) - x)/x dx, разделив дробь на два более простых слагаемых.",
    },
    {
        "id": "P4_finance",
        "en": "A loan of 6000 lei is taken for 2 years at 18% compound annual interest. Calculate the total amount the borrower must repay.",
        "ro": "Se contractează un credit de 6000 de lei pe termen de 2 ani cu dobândă compusă de 18% anual. Calculați suma totală pe care trebuie să o returneze debitorul.",
        "ru": "Оформляется кредит в сумме 6000 леев сроком на 2 года под 18% сложных годовых процентов. Вычислите общую сумму возврата.",
    },
    {
        "id": "P5_cone",
        "en": "The height of a right circular cone is 15 cm and the sum of its slant height and base radius is 25 cm. Find the total surface area.",
        "ro": "Înălțimea unui con circular drept este de 15 cm, iar suma dintre generatoare și raza bazei este de 25 cm. Aflați aria suprafeței totale.",
        "ru": "Высота прямого кругового конуса равна 15 см, а сумма образующей и радиуса основания равна 25 см. Найдите площадь полной поверхности.",
    },
    {
        "id": "P6_combinatorics",
        "en": "Find the natural number n for which the seventeenth term in the binomial expansion does not contain the variable x.",
        "ro": "Determinați numărul natural n pentru care al șaptesprezecelea termen din dezvoltarea binomului nu conține variabila x.",
        "ru": "Найдите натуральное число n, при котором семнадцатый член разложения бинома не содержит переменную x.",
    },
    {
        "id": "P7_probability",
        "en": "Three distinct numbers are randomly drawn from the set {1, 2, 3, 4, 5}. Calculate the probability of the union of events A and B.",
        "ro": "Se extrag simultan la întâmplare trei numere distincte din mulțimea {1, 2, 3, 4, 5}. Calculați probabilitatea reuniunii evenimentelor A și B.",
        "ru": "Из множества {1, 2, 3, 4, 5} одновременно наугад извлекают три различных числа. Вычислите вероятность объединения событий A и B.",
    },
    {
        "id": "P8_bacovia",
        "en": "Identify two features of symbolism in George Bacovia's poem Lacustra and explain the dominant emotional state of the lyrical self.",
        "ro": "Identificați două trăsături ale simbolismului în poezia Lacustră de George Bacovia și explicați starea afectivă dominantă a eului liric.",
        "ru": "Назовите две черты символизма в стихотворении Джордже Баковии Lacustră и объясните доминирующее эмоциональное состояние лирического героя.",
    },
    {
        "id": "P9_moldova_trees",
        "en": "The local municipality bought 390 saplings at 25.5 lei each. Twelfth-grade students planted 30% more saplings than eleventh-grade students.",
        "ro": "Primăria a cumpărat 390 de puieți la prețul de 25,5 lei bucata. Elevii clasei a XII-a au plantat cu 30% mai mulți puieți decât elevii clasei a XI-a.",
        "ru": "Примэрия приобрела 390 саженцев по цене 25,5 лея за штуку. Ученики XII класса посадили на 30% больше саженцев, чем ученики XI класса.",
    },
    {
        "id": "P10_socratic",
        "en": "You are a Socratic tutor for Moldovan students. Give at most two short sentences with a guiding question and never reveal the final answer.",
        "ro": "Ești un meditator socratic pentru elevii din Republica Moldova. Oferă cel mult două propoziții scurte cu o întrebare ghidată și nu dezvălui niciodată răspunsul final.",
        "ru": "Ты сократовский репетитор для школьников Молдовы. Напиши не более двух коротких предложений с наводящим вопросом и никогда не раскрывай конечный ответ.",
    },
]


def count_prompt_tokens(model: str, text: str) -> int:
    payload = {
        "model": model,
        "stream": False,
        "think": False,
        "keep_alive": "180m",
        "options": {"num_predict": 1, "temperature": 0},
        "messages": [{"role": "user", "content": text}],
    }
    req = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return int(data.get("prompt_eval_count", 0) or 0)


def main() -> int:
    models = ["gemma4:12b", "gemma4:e4b"]
    report: dict = {"models": {}}

    for model in models:
        # Subtract baseline chat template overhead measured on empty/1-char prompt
        base = count_prompt_tokens(model, "a") - 1
        totals = {"en": 0, "ro": 0, "ru": 0}
        per_item = []
        for item in PARALLEL_ITEMS:
            row = {"id": item["id"]}
            for lang in ("en", "ro", "ru"):
                tok = max(1, count_prompt_tokens(model, item[lang]) - base)
                row[lang] = tok
                totals[lang] += tok
            per_item.append(row)

        ro_tax_pct = round((totals["ro"] / totals["en"] - 1.0) * 100, 1)
        ru_tax_pct = round((totals["ru"] / totals["en"] - 1.0) * 100, 1)
        report["models"][model] = {
            "template_overhead_tokens": base,
            "total_en_tokens": totals["en"],
            "total_ro_tokens": totals["ro"],
            "total_ru_tokens": totals["ru"],
            "ro_vs_en_tax_pct": ro_tax_pct,
            "ru_vs_en_tax_pct": ru_tax_pct,
            "items": per_item,
        }
        print(
            f"{model:12s} | EN={totals['en']} tok | RO={totals['ro']} tok (+{ro_tax_pct}%) | RU={totals['ru']} tok (+{ru_tax_pct}%)",
            flush=True,
        )

    OUT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved -> {OUT_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
