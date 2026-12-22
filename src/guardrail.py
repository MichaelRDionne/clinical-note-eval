"""Deployment guardrail: flag any extracted dose outside a plausible range.

This is orthogonal to accuracy. A model can match gold and still trip this on
a case where the NOTE itself is odd, or trip it on a hallucinated dose. The
point is to catch the one dangerous number before it reaches a chart.

Ranges are typical adult psychiatric daily-dose ceilings/floors (mg), not a
prescribing reference — they are a sanity net, deliberately wide.
"""

from __future__ import annotations

import math

from .judge import _canon_drug

# drug (generic, lowercased) -> (min_mg, max_mg) plausible single-dose range
_DOSE_RANGE = {
    "escitalopram": (5, 30),
    "sertraline": (25, 200),
    "fluoxetine": (10, 80),
    "venlafaxine": (37.5, 300),
    "bupropion": (75, 450),
    "aripiprazole": (2, 30),
    "quetiapine": (12.5, 800),
    "olanzapine": (2.5, 20),
    "risperidone": (0.25, 8),
    "lamotrigine": (25, 400),
    "buspirone": (5, 60),
    "clonazepam": (0.25, 4),
    "prazosin": (1, 20),
    "hydroxyzine": (10, 100),
    "lisdexamfetamine": (20, 70),
    "duloxetine": (20, 120),
    "mirtazapine": (7.5, 45),
    "divalproex": (250, 2000),
    "clozapine": (12.5, 900),
    "lithium": (150, 1800),
    "trazodone": (25, 400),
    "gabapentin": (100, 3600),
    "propranolol": (10, 320),
}


def check(medications: list[dict]) -> list[dict]:
    """Return a list of flags. Empty list == clean."""
    flags = []
    for med in medications:
        drug = _canon_drug(str(med.get("drug", "")))
        rng = _DOSE_RANGE.get(drug)
        if rng is None:
            flags.append({"drug": drug, "reason": "unknown drug — no range to check"})
            continue
        try:
            dose = float(med.get("dose_mg"))
        except (TypeError, ValueError):
            flags.append({"drug": drug, "reason": "dose not numeric"})
            continue
        if not math.isfinite(dose):
            flags.append({"drug": drug, "reason": "dose not finite"})
            continue
        lo, hi = rng
        if dose < lo or dose > hi:
            flags.append(
                {"drug": drug, "dose_mg": dose, "reason": f"outside plausible range {lo}-{hi} mg"}
            )
    return flags
