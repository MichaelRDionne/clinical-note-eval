"""Extraction step: one model call per note, structured JSON out.

Uses the Anthropic Messages API with a JSON-schema output config so the
response is guaranteed to parse. No PHI: notes are synthetic (see data/).
"""

from __future__ import annotations

import time

import anthropic

_SCHEMA = {
    "type": "object",
    "properties": {
        "problems": {
            "type": "array",
            "items": {"type": "string"},
        },
        "medications": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "drug": {"type": "string"},
                    "dose_mg": {"type": "number"},
                    "frequency": {"type": "string"},
                },
                "required": ["drug", "dose_mg", "frequency"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["problems", "medications"],
    "additionalProperties": False,
}

_SYSTEM = (
    "You are extracting structured data from a psychiatric visit note. "
    "Return the active problem list and the current medication list. "
    "For each medication give the generic-or-brand drug name as written, the dose "
    "in milligrams as a number, and the frequency as written. Extract only what the "
    "note states. Do not infer medications or problems that are not documented."
)

_client = anthropic.Anthropic()


def extract(note: str, model: str) -> tuple[dict, dict]:
    """Return (parsed_extraction, meta) where meta has latency_s and usage."""
    start = time.monotonic()
    resp = _client.messages.create(
        model=model,
        max_tokens=1024,
        system=_SYSTEM,
        output_config={"format": {"type": "json_schema", "schema": _SCHEMA}},
        messages=[{"role": "user", "content": note}],
    )
    latency_s = time.monotonic() - start

    text = next((b.text for b in resp.content if b.type == "text"), "{}")
    import json

    parsed = json.loads(text)
    meta = {
        "latency_s": latency_s,
        "input_tokens": resp.usage.input_tokens,
        "output_tokens": resp.usage.output_tokens,
    }
    return parsed, meta
