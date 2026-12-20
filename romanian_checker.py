"""Deterministic Romanian BAC norm, pleonasm, cacophony, paronym & Moldovan calque checker (<1ms, 0% hallucinations)."""

from __future__ import annotations

import re
from typing import Any

# Grounded in Moldova XII-grade Limba și literatura română textbook (2025, p. 161-163) + ANCE BAC rubrics
RULES: list[tuple[str, str, re.Pattern[str], str]] = [
    # 1. Orthography & morphological norm errors
    ("norma_verbala", "vroiam/vroia", re.compile(r"\bvroia[muți]?\b", re.I), "Forma corectă literară este «voiam / voia» (de la «a voi»), nu hibridul «vroiam»."),
    ("norma_verbala", "simțește", re.compile(r"\bsimțește\b", re.I), "Forma corectă la indicativ prezent pers. a III-a este «simte», nu «simțește»."),
    ("norma_sintactica", "decât afirmativ", re.compile(r"(?<!\bnu\s)(?<!\bn-)\b(?:are|am|ai|au|este|sunt|era|erau|rămâne|exista|există)\s+decât\b", re.I), "«Decât» se folosește doar în construcții negative («nu are decât»); în enunț afirmativ folosește «doar» sau «numai»."),
    ("norma_prepozitionala", "datorită + cauză negativă", re.compile(r"\bdatorită\s+(?:ploii|furtunii|bolii|accidentului|întârzierii|greșelii|erorii|fricii|lipsei|războiului|crizei)\b", re.I), "«Datorită» introduce doar o cauză cu efect pozitiv; pentru un efect negativ folosește «din cauza»."),
    ("norma_acuzativ", "care fără pe", re.compile(r"\b(?:cartea|opera|poezia|romanul|lucrarea|tema|problema|ideea)\s+care\s+(?:am|ai|a|ați|au)\s+\w+-o\b", re.I), "Complementul direct reluat prin clitic («-o») cere prepoziția «pe»: «pe care am citit-o»."),

    # 2. Moldovan Russianisms / calques
    ("calc_lingvistic", "în rezultat", re.compile(r"\bîn\s+rezultat\b", re.I), "Calc după rus. «в результате»; în româna literară folosește «prin urmare», «drept rezultat» sau «în concluzie»."),
    ("calc_lingvistic", "a face concluzie", re.compile(r"\b(?:face|fac|facem|făcut)\s+concluzi[ea]\b", re.I), "Calc după rus. «делать вывод»; corect este «a trage concluzia» sau «a conchide / a concluziona»."),
    ("calc_lingvistic", "joacă o importanță", re.compile(r"\bjoacă\s+o\s+(?:mare\s+)?importanță\b", re.I), "Contaminare între «joacă un rol important» și «are o mare importanță»."),
    ("calc_lingvistic", "cu părere de rău", re.compile(r"\bcu\s+părere\s+de\s+rău\b", re.I), "Calc regional; în registrul academic de BAC este preferabil «din păcate» sau «spre regretul nostru»."),
    ("calc_lingvistic", "la moment", re.compile(r"\bla\s+moment\b", re.I), "Calc după rus. «на данный момент»; corect este «în acest moment» sau «în prezent»."),
    ("calc_lingvistic", "a primi o hotărâre/decizie", re.compile(r"\b(?:primit|primește|primim)\s+o\s+(?:hotărâre|decizie)\b", re.I), "Calc după rus. «принять решение»; în română corect este «a lua o decizie / hotărâre»."),

    # 3. Textbook paronym traps (Manual 2025, p. 162)
    ("paronim", "pe spețele", re.compile(r"\bpe\s+spețele\b", re.I), "Confuzie paronimică: corect este «pe spezele» (= pe cheltuiala); «speță» înseamnă caz juridic sau specie."),
    ("paronim", "numeral ordinar", re.compile(r"\bnumeral\w*\s+ordinar\w*\b", re.I), "Confuzie paronimică: corect este «numeral ordinal» (care indică ordinea); «ordinar» înseamnă obișnuit sau vulgar."),
    ("paronim", "insolent + neglijând", re.compile(r"\binsolent\b[^.!?]{0,40}\bneglij", re.I), "Confuzie paronimică probabilă: «indolent» înseamnă leneș/nepăsător, pe când «insolent» înseamnă obraznic."),

    # 4. Textbook pleonasms (Manual 2025, p. 162)
    ("pleonasm", "a excela în mod deosebit", re.compile(r"\bexcel\w+\s+în\s+mod\s+deosebit\b", re.I), "Pleonasm: verbul «a excela» include deja sensul «în mod deosebit»."),
    ("pleonasm", "folclorul popular", re.compile(r"\bfolclor\w*\s+popular\w*\b", re.I), "Pleonasm: «folclor» înseamnă prin definiție creație populară."),
    ("pleonasm", "exemplu pilduitor", re.compile(r"\bexempl\w*\s+pilduito\w*\b", re.I), "Pleonasm: «pilduitor» înseamnă «care servește drept pildă/exemplu»."),
    ("pleonasm", "ghid călăuzitor", re.compile(r"\bghid\w*\s+călăuzito\w*\b", re.I), "Pleonasm: «ghid» înseamnă deja «călăuză»."),
    ("pleonasm", "a se grupa împreună", re.compile(r"\bgrup\w+\s+împreună\b", re.I), "Pleonasm: «a se grupa» presupune deja reunirea împreună."),
    ("pleonasm", "a se întoarce/reveni înapoi", re.compile(r"\b(?:întoarce\w*|întors|reveni\w*)\s+înapoi\b", re.I), "Pleonasm: verbul conține deja ideea de revenire «înapoi»."),
    ("pleonasm", "iz neplăcut", re.compile(r"\biz\s+neplăcut\b", re.I), "Pleonasm: «iz» înseamnă deja «miros pătrunzător și neplăcut»."),
    ("pleonasm", "fleac neînsemnat", re.compile(r"\bfleac\w*\s+neînsemnat\w*\b", re.I), "Pleonasm: «fleac» înseamnă deja «lucru neînsemnat»."),

    # 5. Cacophonies (Manual 2025, p. 162)
    ("cacofonie", "ca co- / ca ca- / că ca- / -ca ca-", re.compile(r"\b(?:ca\s+co\w+|ca\s+ca\w+|că\s+ca\w+|\w+ca\s+care)\b", re.I), "Cacofonie fonetică («ca-co / ca-ca»); reformulează cu «în calitate de», «precum» sau schimbă topica."),
]


def check_romanian_text(text: str) -> dict[str, Any]:
    """Run instant deterministic norm checks on a student's Romanian text."""
    s = text.strip()
    flags: list[dict[str, str]] = []
    for category, label, pattern, hint in RULES:
        m = pattern.search(s)
        if m:
            flags.append(
                {
                    "category": category,
                    "rule": label,
                    "matched": m.group(0),
                    "explanation_ro": hint,
                }
            )

    cyrillic = re.findall(r"[А-Яа-яЁё]+", s)
    if cyrillic:
        flags.append(
            {
                "category": "alfabet_chirilic",
                "rule": "cuvinte în chirilică",
                "matched": ", ".join(cyrillic[:3]),
                "explanation_ro": "Textul conține caractere chirilice; folosește exclusiv alfabetul latin și terminologia românească.",
            }
        )

    words = re.findall(r"[A-Za-zĂÂÎȘȚăâîșț]+", s)
    diacritics = re.findall(r"[ĂÂÎȘȚăâîșț]", s)
    missing_diacritics = len(words) >= 8 and len(diacritics) == 0

    return {
        "clean_norm": len(flags) == 0 and not missing_diacritics,
        "flag_count": len(flags),
        "flags": flags,
        "missing_diacritics_warning": missing_diacritics,
        "word_count": len(words),
    }
