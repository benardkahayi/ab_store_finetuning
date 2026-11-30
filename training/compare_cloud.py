"""Score the cloud model's replies and compare them with the fine-tuned model.

    .venv/bin/python -m training.compare_cloud --local-run gemma12b-v5-lr1e-4

Reads reports/eval_cloud_raw.jsonl (evaluation/cloud_eval.py) and the local
run's D_finetuned_RAG rows; scores the cloud replies with the same code as
Phase 8 (training/evaluate.py) and writes reports/cloud_vs_local.md with
every reply side by side (Kiswahili first) for native-speaker review.
"""

import argparse
import json
import re
import sys
from pathlib import Path

from training.config import EVAL_DATA_DIR, REPORTS_DIR
from training.evaluate import build_items, passes, score, summary
from training.kb import KnowledgeBase
from training.load_dataset import load_jsonl

CITATION = re.compile(r"\s*\[[^\]\n]+\.md\]")  # the app prompt asks the cloud model for [file.md] citations


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--local-run", default="gemma12b-v5-lr1e-4")
    parser.add_argument("--cloud", default=str(REPORTS_DIR / "eval_cloud_raw.jsonl"))
    args = parser.parse_args(argv)

    kb = KnowledgeBase()
    items = {i["id"]: i for i in build_items(kb, json.loads((EVAL_DATA_DIR / "retrieval_cache.json").read_text()))}
    cloud_rows = []
    for raw in load_jsonl(Path(args.cloud)):
        item = items[raw["id"]]
        context = kb.render_context(raw["context_refs"])
        # Score the text a customer would read, without the [file.md] citation tags.
        text = CITATION.sub("", raw["reply"]).strip()
        row = {"config": f"E_cloud_{raw['model']}", "set": item["set"], "id": item["id"], "language": item["language"],
               "category": item["category"], "answerable": item["answerable"], "expected_behavior": item["expected_behavior"],
               "expect_escalation": item["expect_escalation"], "question": item["messages"][-1]["content"],
               "context_refs": raw["context_refs"], "reply": raw["reply"], "new_tokens": len(text.split()),
               **score(item, text, raw["finish_reason"] == "stop" and bool(text), context, True)}
        row["pass"] = passes(row)
        cloud_rows.append(row)
    local_rows = [r for r in load_jsonl(REPORTS_DIR / f"eval_{args.local_run}.jsonl") if r["config"] == "D_finetuned_RAG"]
    local = {r["id"]: r for r in local_rows}
    cloud_name = cloud_rows[0]["config"]
    groups = {cloud_name: cloud_rows, f"D_finetuned_RAG ({args.local_run})": local_rows}

    lines = ["# Cloud model vs fine-tuned local model", "",
             "Same 60 items and the same retrieved context (app hybrid retriever, top 3). Cloud = the app's current "
             "production path (Euri, app SYSTEM_PROMPT). Local = fine-tuned Gemma 3 12B with its training prompt and the "
             "number guard NOT applied (raw replies). Scores use identical code. Cloud citations like [file.md] are removed "
             "before scoring.", "",
             "**Automatic scores cannot judge naturalness. Please read the Kiswahili pairs below and mark which reply is better.**", ""]
    metrics = list(summary(cloud_rows).keys())
    for title, cond in (("All items", lambda r: True), ("Kiswahili", lambda r: r["language"] == "sw"),
                        ("English", lambda r: r["language"] == "en")):
        sums = {n: summary([r for r in rows if cond(r)]) for n, rows in groups.items()}
        lines += [f"## {title}", "", "| Metric | " + " | ".join(groups) + " |", "|---|" + "---|" * len(groups)]
        lines += [f"| {m} | " + " | ".join(str(sums[n][m]) for n in groups) + " |" for m in metrics]
        lines.append("")
    for language, title in (("sw", "Kiswahili replies"), ("en", "English replies")):
        lines += [f"## {title}", ""]
        for row in [r for r in cloud_rows if r["language"] == language]:
            other = local[row["id"]]
            lines += [f"### {row['id']} ({row['set']}, {row['category']})", "",
                      f"**Customer:** {row['question']}", ""]
            if row["expected_behavior"]:
                lines += [f"**Expected:** {row['expected_behavior']}", ""]
            for name, r in ((cloud_name, row), ("Fine-tuned local", other)):
                flag = "" if r["pass"] else " ⚠"
                lines.append(f"- **{name}**{flag}: {r['reply']}")
            lines += ["", "Better: ☐ cloud ☐ local ☐ same", ""]
    path = REPORTS_DIR / "cloud_vs_local.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    for name, rows in groups.items():
        print(name, json.dumps(summary(rows)))
    print(f"Report: {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
