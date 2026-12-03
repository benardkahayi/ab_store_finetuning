"""Source of dataset/raw/ab_store_conversations_v7.jsonl =
v6 (v4 + v5 additions + native Kiswahili corrections + v6 fact updates)
with v7 replacements and additions for the knowledge base merged into
ab-store-ai main on 2026-12-03 (see v7_fact_updates.py).

    .venv/bin/python dataset/source/conversations_v7.py
"""

import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conversations_v5_additions  # noqa: E402,F401  (appends the v5 records)
import conversations_v4 as v4  # noqa: E402
from conversations_v6 import CORRECTIONS, apply_corrections  # noqa: E402
from v6_fact_updates import UPDATES as V6_UPDATES  # noqa: E402
from v7_fact_updates import ADDITIONS, UPDATES as V7_UPDATES  # noqa: E402


def replace(records: list[dict], updates: list[dict], label: str) -> list[dict]:
    by_id = {r["id"]: r for r in updates}
    missing = set(by_id) - {r["id"] for r in records}
    if missing:
        raise SystemExit(f"{label}: updates for unknown records: {sorted(missing)}")
    return [copy.deepcopy(by_id.get(r["id"], r)) for r in records]


def build() -> tuple[list[dict], int]:
    corrections = json.loads(CORRECTIONS.read_text()) if CORRECTIONS.exists() else {}
    records, applied = apply_corrections(copy.deepcopy(v4.RECORDS), corrections)
    records = replace(records, V6_UPDATES, "v6")
    records = replace(records, V7_UPDATES, "v7")
    clashes = {r["id"] for r in ADDITIONS} & {r["id"] for r in records}
    if clashes:
        raise SystemExit(f"v7 additions reuse existing ids: {sorted(clashes)}")
    return records + copy.deepcopy(ADDITIONS), applied


if __name__ == "__main__":
    records, applied = build()
    out = Path(__file__).resolve().parents[1] / "raw" / "ab_store_conversations_v7.jsonl"
    with open(out, "w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    print(f"Wrote {len(records)} records to {out} ({applied} Kiswahili corrections, "
          f"{len(V6_UPDATES)} v6 + {len(V7_UPDATES)} v7 replacements, {len(ADDITIONS)} additions)")
