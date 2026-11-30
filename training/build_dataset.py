"""Validate the raw dataset and write the train/validation split.

    .venv/bin/python -m training.build_dataset            # v4 -> *_v2.jsonl
    .venv/bin/python -m training.build_dataset --validation-share 0.2

* Refuses to build when the validator reports any ERROR.
* Splits by pair_id, so an English example and its Kiswahili translation
  are always on the same side (otherwise validation loss is inflated).
* Stratifies by category so validation covers each behaviour.
* Writes a manifest with counts and a fingerprint of the knowledge base the
  contexts were rendered from: retrain/rebuild when the KB changes.
"""

import argparse
import hashlib
import json
import random
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from training.config import KNOWLEDGE_BASE_DIR, PROCESSED_DATA_DIR, RAW_DATA_DIR
from training.kb import KnowledgeBase
from training.load_dataset import load_jsonl, write_jsonl
from training.validate_dataset import Issue, check_split, validate

SEED = 42


def kb_fingerprint(kb: KnowledgeBase) -> str:
    digest = hashlib.sha256()
    for chunk in kb.chunks:
        digest.update(f"{chunk.ref}\n{chunk.content}\n".encode())
    return digest.hexdigest()[:16]


def split_by_pair(records: list[dict], share: float, seed: int = SEED) -> tuple[list[dict], list[dict]]:
    pairs: dict[str, list[dict]] = defaultdict(list)
    for record in records:
        pairs[record.get("pair_id") or record["id"]].append(record)
    by_category: dict[str, list[str]] = defaultdict(list)
    for pid, group in pairs.items():
        by_category[group[0]["category"]].append(pid)

    rng = random.Random(seed)
    validation_pairs = set()
    for category in sorted(by_category):
        pids = sorted(by_category[category])
        rng.shuffle(pids)
        # Categories with fewer than 3 pairs stay entirely in training.
        take = round(len(pids) * share) if len(pids) >= 3 else 0
        validation_pairs.update(pids[: max(take, 1 if len(pids) >= 4 else take)])

    # Validation must also measure multi-turn behaviour.
    def is_multi_turn(pid):
        return sum(m["role"] == "assistant" for m in pairs[pid][0]["messages"]) > 1

    if not any(is_multi_turn(pid) for pid in validation_pairs):
        candidates = sorted(pid for pid in pairs if is_multi_turn(pid) and pid not in validation_pairs)
        if candidates:
            validation_pairs.add(rng.choice(candidates))

    train = [r for pid, g in pairs.items() if pid not in validation_pairs for r in g]
    validation = [r for pid, g in pairs.items() if pid in validation_pairs for r in g]
    return train, validation


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--raw", type=Path, default=RAW_DATA_DIR / "ab_store_conversations_v4.jsonl")
    parser.add_argument("--out-version", default="v2")
    parser.add_argument("--validation-share", type=float, default=0.15)
    args = parser.parse_args(argv)

    records = load_jsonl(args.raw)
    kb = KnowledgeBase()
    issues: list[Issue] = validate(records, kb)
    train, validation = split_by_pair(records, args.validation_share)
    issues += check_split(train, validation)

    errors = [i for i in issues if i.severity == "ERROR"]
    if errors:
        for issue in errors:
            print(f"ERROR {issue.example} {issue.check}: {issue.message}")
        print(f"Build refused: {len(errors)} errors. Fix {args.raw} and rebuild.")
        return 1

    train_path = PROCESSED_DATA_DIR / f"train_{args.out_version}.jsonl"
    validation_path = PROCESSED_DATA_DIR / f"validation_{args.out_version}.jsonl"
    write_jsonl(train, train_path)
    write_jsonl(validation, validation_path)

    def counts(rs):
        return {"examples": len(rs), "pairs": len({r.get("pair_id") for r in rs}),
                "language": dict(Counter(r["language"] for r in rs)),
                "category": dict(sorted(Counter(r["category"] for r in rs).items())),
                "multi_turn": sum(sum(m["role"] == "assistant" for m in r["messages"]) > 1 for r in rs)}

    manifest = {
        "built_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "raw": str(args.raw), "seed": SEED, "validation_share": args.validation_share,
        "knowledge_base_dir": str(KNOWLEDGE_BASE_DIR), "knowledge_base_fingerprint": kb_fingerprint(kb),
        "warnings": len(issues), "train": counts(train), "validation": counts(validation),
        "validation_ids": sorted(r["id"] for r in validation),
    }
    manifest_path = PROCESSED_DATA_DIR / f"manifest_{args.out_version}.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: manifest[k] for k in ("knowledge_base_fingerprint", "warnings", "train", "validation")}, indent=1, ensure_ascii=False))
    print(f"Wrote {train_path}, {validation_path}, {manifest_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
