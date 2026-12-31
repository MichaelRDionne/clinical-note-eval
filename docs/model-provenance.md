# Model Provenance

- **Historical v0.1 baseline (`results.md`, run `20260817T044820Z`):** 10 original fictional psychiatric notes (`0.75` exact medication extraction, `0` dose errors), collected via an interactive local Anthropic CLI session without `ANTHROPIC_API_KEY` (API cost omitted).
- **Expanded 40-case suite (`data/cases.jsonl`, `20 dev` / `20 held_out`):** Verified offline via `python3 run_eval.py --offline-demo` and `pytest`. Not yet executed across the multi-provider API runner.
- **Configured GA model IDs (`run_eval.py`):**
  - Default: `claude-haiku-4-5-20251001` (pinned Anthropic snapshot ID; replaces the previous unpinned placeholder string).
  - Optional OpenAI GA entries (via `--models` and `OPENAI_API_KEY`): `gpt-4.1`, `gpt-4.1-mini`, `gpt-4o`, `o4-mini` (reasoning models omit `temperature`).
  - Gemini adapter (`src/extract.py`): transmits `GEMINI_API_KEY` via the `x-goog-api-key` header (never in the URL).
- Verify current provider pricing pages before running live cost estimates.
