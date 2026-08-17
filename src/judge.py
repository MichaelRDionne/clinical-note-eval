"""Scoring: compare a model extraction against clinician gold labels.

The synonym/brand maps below ARE the clinical judgment layer — they encode
what counts as the same problem or the same drug. Keep them here, in code the
clinician owns, not in the model.
"""

from __future__ import annotations

# Clinically-equivalent problem terms -> canonical form.
_PROBLEM_SYNONYMS = {
    "mdd": "major depressive disorder",
    "depression": "major depressive disorder",
    "major depression": "major depressive disorder",
    "gad": "generalized anxiety disorder",
    "anxiety": "generalized anxiety disorder",
    "ptsd": "ptsd",
    "post-traumatic stress disorder": "ptsd",
    "adhd": "adhd",
    "attention deficit hyperactivity disorder": "adhd",
    "trd": "treatment-resistant depression",
}

# Brand -> generic.
_DRUG_SYNONYMS = {
    "lexapro": "escitalopram",
    "zoloft": "sertraline",
    "prozac": "fluoxetine",
    "effexor": "venlafaxine",
    "effexor xr": "venlafaxine",
    "abilify": "aripiprazole",
    "seroquel": "quetiapine",
    "zyprexa": "olanzapine",
    "wellbutrin": "bupropion",
    "wellbutrin xl": "bupropion",
    "vyvanse": "lisdexamfetamine",
    "risperdal": "risperidone",
    "buspar": "buspirone",
    "klonopin": "clonazepam",
    "lamictal": "lamotrigine",
    "minipress": "prazosin",
    "vistaril": "hydroxyzine",
    "atarax": "hydroxyzine",
}

# Frequency normalization -> canonical token.
_FREQ = {
    "daily": "qd", "qd": "qd", "once daily": "qd", "every morning": "qd",
    "nightly": "qhs", "qhs": "qhs", "at bedtime": "qhs", "every night": "qhs", "hs": "qhs",
    "twice daily": "bid", "bid": "bid", "two times daily": "bid",
    "as needed": "prn", "prn": "prn",
}


def _norm(s: str) -> str:
    return " ".join(s.strip().lower().split())


def _canon_problem(p: str) -> str:
    n = _norm(p)
    return _PROBLEM_SYNONYMS.get(n, n)


def _canon_drug(d: str) -> str:
    n = _norm(d)
    return _DRUG_SYNONYMS.get(n, n)


def _canon_freq(f: str) -> str:
    return _FREQ.get(_norm(f), _norm(f))


def score_problems(pred: list[str], gold: list[str]) -> dict:
    p = {_canon_problem(x) for x in pred}
    g = {_canon_problem(x) for x in gold}
    tp = len(p & g)
    precision = tp / len(p) if p else 0.0
    recall = tp / len(g) if g else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
    return {"precision": precision, "recall": recall, "f1": f1}


def score_medications(pred: list[dict], gold: list[dict]) -> dict:
    """Per-gold-med: all-three-fields-match is the exact bar. Dose is hard-fail."""
    exact = 0
    dose_errors = 0
    for gmed in gold:
        gdrug = _canon_drug(gmed["drug"])
        match = None
        for pmed in pred:
            if _canon_drug(pmed.get("drug", "")) == gdrug:
                match = pmed
                break
        if match is None:
            continue
        dose_ok = float(match.get("dose_mg", -1)) == float(gmed["dose_mg"])
        freq_ok = _canon_freq(match.get("frequency", "")) == _canon_freq(gmed["frequency"])
        if not dose_ok:
            dose_errors += 1
        if dose_ok and freq_ok:
            exact += 1
    n = len(gold)
    return {
        "exact_rate": exact / n if n else 0.0,
        "dose_errors": dose_errors,
        "n_gold_meds": n,
    }
