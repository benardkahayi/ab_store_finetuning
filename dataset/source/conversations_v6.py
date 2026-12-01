"""Source of dataset/raw/ab_store_conversations_v6.jsonl =
v5 + native Kiswahili corrections + pairs updated for new knowledge-base facts
(v6_fact_updates.py: payments and refund requests, 2026-12-01).

Corrections come from dataset/source/sw_corrections.json (written by
`python -m training.sw_review import`); v4/v5 sources stay untouched, so
every change is traceable ("original" is stored next to each correction).

    .venv/bin/python dataset/source/conversations_v6.py
"""

import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conversations_v5_additions  # noqa: E402,F401  (appends the v5 records)
import conversations_v4 as v4  # noqa: E402
from v6_fact_updates import UPDATES  # noqa: E402

CORRECTIONS = Path(__file__).resolve().parent / "sw_corrections.json"


def apply_corrections(records: list[dict], corrections: dict) -> tuple[list[dict], int]:
    by_id = {r["id"]: r for r in records}
    applied = 0
    for key, correction in corrections.items():
        record_id, index = key.rsplit("|", 1)
        message = by_id[record_id]["messages"][int(index)]
        if message["content"] != correction["original"]:
            raise SystemExit(f"{key}: the source text changed since the review export; re-export and review again")
        message["content"] = correction["text"]
        applied += 1
    return records, applied


if __name__ == "__main__":
    corrections = json.loads(CORRECTIONS.read_text()) if CORRECTIONS.exists() else {}
    records, applied = apply_corrections(copy.deepcopy(v4.RECORDS), corrections)
    replacements = {r["id"]: r for r in UPDATES}
    missing = set(replacements) - {r["id"] for r in records}
    if missing:
        raise SystemExit(f"fact updates for unknown records: {sorted(missing)}")
    records = [copy.deepcopy(replacements.get(r["id"], r)) for r in records]
    out = Path(__file__).resolve().parents[1] / "raw" / "ab_store_conversations_v6.jsonl"
    with open(out, "w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    print(f"Wrote {len(records)} records to {out} ({applied} Kiswahili corrections applied, "
          f"{len(replacements)} records replaced by fact updates)")
