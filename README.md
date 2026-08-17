# clinical-note-eval

An evaluation harness for LLM extraction of structured clinical data from unstructured psychiatric visit notes. Built by a psychiatric nurse practitioner: the value here is not that it calls an API, but that the **gold labels and the grading rubric encode clinical judgment** about what a correct extraction is. Gold and the rubric exist now; numbers appear only after you run the harness.

## What it does

Takes an unstructured visit note and extracts a structured problem list and medication list (drug, dose, frequency). Runs two models against a hand-labeled reference set, scores each field against clinician-authored gold answers, applies a deployment guardrail, and reports accuracy, cost, and latency per model.

This is [Eval-Driven Development](https://github.com/itsderek23/awesome-eval-driven-development): the eval defines correct behavior *before* the extraction is trusted, and a prompt or model change is a regression-testable event.

## Why the design is the point

- **Gold labels are clinical judgment made explicit.** A reworded-but-correct problem passes; a wrong dose is a hard fail. That distinction is the whole deliverable — it is what separates a clinician who can evaluate AI in a real workflow from an engineer who can only check that JSON parsed.
- **A guardrail, not just an accuracy number.** [`src/guardrail.py`](src/guardrail.py) flags any extracted dose outside a plausible clinical range. Accuracy tells you how good a model is on average; the guardrail is what catches the one dangerous extraction before it reaches a chart.
- **Synthetic data only.** Every note in [`data/cases.jsonl`](data/cases.jsonl) is fictional. No PHI, ever.

## What it deliberately does not do

- No real patient data, and no path to it.
- No claim that either model is ready to deploy. The harness reports what a run actually scored on this set; that is the honest scope of a small (10-case) eval.

## Results

Live numbers are in [`results.md`](results.md) (run `20260817T044820Z`, 10 synthetic cases). Headline: **0 dose errors** on both models. Problem-list F1 is 0.68 (haiku) / 0.62 (sonnet); exact med extraction is 0.75 / 0.75. The misses are phrasing (frequency wording, problem synonyms, brand suffixes), not wrong milligrams. Guardrail flags were “unknown drug” on names like `bupropion XL` / `venlafaxine XR`, not out-of-range doses.

That run used the Claude Code CLI on a Max plan (`haiku` / `sonnet` aliases). There was no `ANTHROPIC_API_KEY` on the machine, so `python run_eval.py` (Anthropic SDK) was not used. Cost is omitted for that reason.

After another run, the comparison is the point: a cheaper model that is close on accuracy may still be the wrong call if the guardrail catches dose errors the other model does not.

## Run it

```
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...      # or: ant auth login
python run_eval.py
```

Outputs [`results.md`](results.md) (filled in by the harness) and `runs/<timestamp>.jsonl` (every model call, input, output, latency, and per-field score — the audit trail).

## Layout

```
data/cases.jsonl              10 synthetic notes + clinician gold labels (extend freely)
rubric.md                     the grading rubric (what "correct" means, per field)
src/extract.py                the model call (structured output)
src/judge.py                  scoring: field matching against gold
src/guardrail.py              dose-plausibility deployment check
run_eval.py                   orchestrates run -> score -> report
results.md                    harness output (not yet run)
reviewer/README.md            pointer to preference pairs
reviewer/preference-pairs.md  clinician preference pairs (how I actually grade)
```

## License

MIT. See [`LICENSE`](LICENSE).
