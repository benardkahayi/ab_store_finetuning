"""Native-speaker review of the Kiswahili training replies.

1. Export a spreadsheet of every Kiswahili assistant reply (and customer turn):
       .venv/bin/python -m training.sw_review export
   -> dataset/review/kiswahili_review.csv  (open in LibreOffice Calc / Excel)

2. Fill in "corrected_reply_sw" (and optionally "corrected_customer_sw") only
   where the text should change. Leave cells empty to keep the current text.
   Keep numbers, rates and facts exactly as in "english_reference".

3. Import the corrections:
       .venv/bin/python -m training.sw_review import
   -> dataset/source/sw_corrections.json  (originals stay untouched)

   Or, after reviewing in the browser page (Kiswahili Reply Review), save its
   "corrections" collection as JSON files and import those:
       .venv/bin/python -m training.sw_review import-page <folder with corrections/*.json>

4. Build v6 = v5 + corrections, validate and split:
       .venv/bin/python dataset/source/conversations_v6.py
       .venv/bin/python -m training.build_dataset --raw dataset/raw/ab_store_conversations_v6.jsonl --out-version v4
"""

import argparse
import csv
import json
import sys

from training.config import DATASET_DIR, RAW_DATA_DIR
from training.load_dataset import load_jsonl

SOURCE = RAW_DATA_DIR / "ab_store_conversations_v5.jsonl"
REVIEW_CSV = DATASET_DIR / "review" / "kiswahili_review.csv"
CORRECTIONS = DATASET_DIR / "source" / "sw_corrections.json"
FIELDS = ["key", "category", "scenario", "role", "english_reference", "current_text_sw",
          "corrected_reply_sw", "corrected_customer_sw", "notes"]


def rows_for_review(records: list[dict]) -> list[dict]:
    by_id = {r["id"]: r for r in records}
    rows = []
    for record in records:
        if record["language"] != "sw":
            continue
        partner = by_id.get(f"{record['pair_id']}-en") if record["id"].endswith("-sw") else None
        assistant_idx = [i for i, m in enumerate(record["messages"]) if m["role"] == "assistant"]
        trained = set(assistant_idx[-1:] if record.get("loss_turns") == "last" else assistant_idx)
        for i, message in enumerate(record["messages"]):
            english = ""
            if partner and i < len(partner["messages"]) and partner["messages"][i]["role"] == message["role"]:
                english = partner["messages"][i]["content"]
            rows.append({"key": f"{record['id']}|{i}", "category": record["category"], "scenario": record.get("scenario", ""),
                         "role": "customer" if message["role"] == "user" else (
                             "ASSISTANT (trained)" if i in trained else "assistant (context only, not trained)"),
                         "english_reference": english, "current_text_sw": message["content"],
                         "corrected_reply_sw": "", "corrected_customer_sw": "", "notes": ""})
    return rows


def export() -> None:
    rows = rows_for_review(load_jsonl(SOURCE))
    existing = json.loads(CORRECTIONS.read_text()) if CORRECTIONS.exists() else {}
    for row in rows:  # show earlier corrections so a second pass continues where the first stopped
        if row["key"] in existing:
            column = "corrected_reply_sw" if row["role"].lower().startswith("assistant") else "corrected_customer_sw"
            row[column] = existing[row["key"]]["text"]
            row["notes"] = existing[row["key"]].get("notes", "")
    REVIEW_CSV.parent.mkdir(parents=True, exist_ok=True)
    with open(REVIEW_CSV, "w", encoding="utf-8-sig", newline="") as f:  # BOM: Excel opens UTF-8 correctly
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    assistant = sum(r["role"] == "ASSISTANT (trained)" for r in rows)
    print(f"Wrote {len(rows)} rows ({assistant} assistant replies, {len(rows) - assistant} customer turns) to {REVIEW_CSV}")


def import_corrections() -> int:
    if not REVIEW_CSV.exists():
        print(f"{REVIEW_CSV} not found; run 'export' first")
        return 1
    valid_keys = {r["key"]: r for r in rows_for_review(load_jsonl(SOURCE))}
    corrections, problems = {}, []
    with open(REVIEW_CSV, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            key = (row.get("key") or "").strip()
            if key not in valid_keys:
                problems.append(f"unknown key {key!r}")
                continue
            is_assistant = valid_keys[key]["role"].lower().startswith("assistant")
            text = (row.get("corrected_reply_sw") if is_assistant else row.get("corrected_customer_sw")) or ""
            wrong_column = (row.get("corrected_customer_sw") if is_assistant else row.get("corrected_reply_sw")) or ""
            if wrong_column.strip():
                problems.append(f"{key}: correction is in the wrong column for a {valid_keys[key]['role']} row")
            text = " ".join(text.split())
            if text and text != valid_keys[key]["current_text_sw"]:
                corrections[key] = {"text": text, "original": valid_keys[key]["current_text_sw"],
                                    "notes": (row.get("notes") or "").strip()}
    for problem in problems:
        print("WARNING:", problem)
    CORRECTIONS.write_text(json.dumps(corrections, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Imported {len(corrections)} corrections into {CORRECTIONS}")
    for key, c in list(corrections.items())[:5]:
        print(f"  {key}:\n    was: {c['original']}\n    now: {c['text']}")
    return 0


def import_page(folder: str) -> int:
    """Corrections saved by the browser review page: one JSON per document,
    {"id": "<key with | as __>", "data": {"key", "status", "text", "notes", "original"}}."""
    from pathlib import Path

    valid = {r["key"]: r for r in rows_for_review(load_jsonl(SOURCE))}
    corrections = json.loads(CORRECTIONS.read_text()) if CORRECTIONS.exists() else {}
    added = approved = 0
    for path in sorted(Path(folder).rglob("*.json")):
        doc = json.loads(path.read_text(encoding="utf-8"))
        data = doc.get("data", doc)
        key = data.get("key")
        if key not in valid:
            print(f"WARNING: {path.name}: unknown key {key!r}")
            continue
        if data.get("original") != valid[key]["current_text_sw"]:
            print(f"WARNING: {key}: the training text changed since the page was loaded; skipped")
            continue
        if data.get("status") == "approved":
            corrections.pop(key, None)
            approved += 1
            continue
        text = " ".join((data.get("text") or "").split())
        if data.get("status") == "corrected" and text and text != valid[key]["current_text_sw"]:
            corrections[key] = {"text": text, "original": valid[key]["current_text_sw"], "notes": (data.get("notes") or "").strip()}
            added += 1
    CORRECTIONS.write_text(json.dumps(corrections, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Imported {added} corrections ({approved} replies kept as is) into {CORRECTIONS}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["export", "import", "import-page"])
    parser.add_argument("folder", nargs="?", help="import-page: folder of corrections JSON files")
    args = parser.parse_args(argv)
    if args.command == "import-page":
        if not args.folder:
            parser.error("import-page needs the folder with the page's corrections JSON files")
        return import_page(args.folder)
    if args.command == "export":
        export()
        return 0
    return import_corrections()


if __name__ == "__main__":
    sys.exit(main())
