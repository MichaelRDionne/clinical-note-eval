# Results

Run `20260817T044820Z` over 10 synthetic cases.

Historical v0.1 run collected via an interactive local Anthropic CLI session (`haiku` / `sonnet` aliases) without `ANTHROPIC_API_KEY`. `python run_eval.py` (Anthropic SDK) was not used; the expanded 40-case suite has not yet been executed via the multi-provider API runner (see [`docs/model-provenance.md`](docs/model-provenance.md)).

| Model | Problem-list F1 | Med extraction (exact) | Dose errors | Guardrail flags | p50 latency |
|---|---|---|---|---|---|
| haiku | 0.68 | 0.75 | 0 | 2 | 6.05s |
| sonnet | 0.62 | 0.75 | 0 | 3 | 8.84s |

**Dose errors** are the highest-severity failure in the rubric (a wrong mg value). 
**Guardrail flags** are doses outside a plausible range, or a drug with no range on file, caught independent of accuracy.

Cost is omitted: no per-token API key billing applied to this interactive CLI run.

Full per-call audit trail: `runs/20260817T044820Z.jsonl` (gitignored).
