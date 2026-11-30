"""Load and save JSONL conversation datasets and the frozen benchmark.

Record schema (v4). Fields marked * are required; v3 records have only
language, category and messages and are still accepted.

    id*            "sw-ship-012"
    pair_id        shared by an EN example and its SW counterpart
                   (train/validation splits keep pairs together)
    language*      "en" | "sw"  (language the assistant must answer in)
    category*      see training.config.CATEGORIES
    scenario       free text, e.g. "context_missing_fact"
    context_refs   ["shipping_rates.md#2. Sea Shipping", ...]  or []
    messages*      [{"role": "user"|"assistant", "content": str}, ...]
                   (v4 has NO system message: it is rendered at build time
                   from training/prompts.py + context_refs)
"""

import json
from pathlib import Path

from training.config import BENCHMARK_PATH


def load_jsonl(path: Path) -> list[dict]:
    records = []
    with open(path, encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            if not line.strip():
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_no}: invalid JSON: {exc}") from None
    return records


def write_jsonl(records: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")


def load_benchmark(path: Path = BENCHMARK_PATH) -> list[dict]:
    """The frozen benchmark. Never pass its contents to training code."""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError(f"Expected a list of questions in {path}")
    return data
