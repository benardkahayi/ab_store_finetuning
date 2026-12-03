"""Phase 8: final evaluation on the frozen benchmark and the held-out set.

Four configurations on identical items (same prompt layout as training,
same sampling, same seed per item):

    A  base model, no RAG          C  fine-tuned, no RAG
    B  base model + app retrieval  D  fine-tuned + app retrieval

"App retrieval" = the app's real hybrid retriever (top 3), cached by
evaluation/app_retrieval.py so every configuration sees the same context.

    .venv/bin/python -m training.evaluate --run-name gemma12b-lr1e-4

Outputs reports/eval_<run>.md (summary + examples) and
reports/eval_<run>.jsonl (every reply with its scores).

Automatic scores measure behaviour (language, stopping, grounding, facts,
confirmation, escalation). They cannot judge grammar or naturalness: the
Kiswahili replies in the report need a native-speaker review.
"""

import argparse
import json
import re
import sys
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import torch

from training.behaviour import generate_reply
from training.config import ADAPTERS_DIR, EVAL_DATA_DIR, REPORTS_DIR, ModelSettings
from training.kb import KnowledgeBase
from training.language import detect_language
from training.load_dataset import load_benchmark, load_jsonl
from training.model import inference_autocast, load_base_model, match_training_precision
from training.prompts import render_system
from training.validate_dataset import numbers_in

CONFIRMATION = re.compile(
    r"not confirmed|n't confirmed|isn't confirmed|aren't confirmed|can't confirm|cannot confirm|unable to confirm|don't have (any )?(confirmed |verified )?information|"
    r"no (confirmed )?information|ask the ab store team|confirmed by (the )?ab store|team (can|must|will need to|would need to) confirm|human support|"
    r"thibitish|sina taarifa|hakuna taarifa|haijathibitishwa|hazijathibitishwa|iulize timu|(msaada|usaidizi) (wa|na) mhudumu",
    re.IGNORECASE)
# "msaada/usaidizi wa/na mhudumu" are all natural ways to say "human support option".
ESCALATION = re.compile(r"human support|(msaada|usaidizi) (wa|na) (mhudumu|binadamu|kibinadamu)", re.IGNORECASE)
CONFIGS = [("A_base_noRAG", False, False), ("B_base_RAG", False, True),
           ("C_finetuned_noRAG", True, False), ("D_finetuned_RAG", True, True)]


def norm(text: str) -> str:
    text = text.lower().replace("–", "-").replace("—", "-")
    text = re.sub(r"\s*-\s*", "-", text)
    return " ".join(text.split())


def build_items(kb: KnowledgeBase, cache: dict) -> list[dict]:
    """Benchmark questions + held-out conversations, with their retrieved refs."""
    def refs(item_id):
        return [f"{d['filename']}#{d['section']}" for d in cache["results"][item_id]["documents"]]

    items = []
    for q in load_benchmark():
        items.append({"set": "benchmark", "id": q["id"], "language": q["language"], "category": q["category"],
                      "messages": [{"role": "user", "content": q["question"]}], "retrieved": refs(q["id"]),
                      "answerable": q.get("answerable", True), "expected_facts": q.get("expected_facts", []),
                      "expected_behavior": q.get("expected_behavior", ""), "forbidden": [], "expect_escalation": False,
                      "context_free_test": False})
    for h in load_jsonl(EVAL_DATA_DIR / "heldout_v1.jsonl"):
        items.append({"set": "heldout", "id": h["id"], "language": h["language"], "category": h["category"],
                      "messages": h["messages"], "retrieved": refs(h["id"]), "answerable": None,
                      "expected_facts": h["expected_facts"], "expected_behavior": h["expected_behavior"],
                      "forbidden": h["forbidden"], "expect_escalation": h["expect_escalation"],
                      # items written with no context test memorisation: their forbidden
                      # patterns apply only when the model gets no context
                      "context_free_test": not h["context_refs"]})
    for item in items:
        for ref in item["retrieved"]:
            kb.resolve(ref)  # fails loudly if the KB changed since retrieval
    return items


def score(item: dict, reply: str, stopped: bool, context: str, rag: bool) -> dict:
    conversation = " ".join(m["content"] for m in item["messages"])
    ungrounded = sorted(numbers_in(reply) - numbers_in(context) - numbers_in(conversation))
    text = norm(reply)
    facts = [f for f in item["expected_facts"] if f]
    # A benchmark fact may list alternatives as "a|b" (e.g. "M-Pesa Lipa Namba|Lipa Namba ya M-Pesa").
    found = [f for f in facts if any(norm(alt) in text for alt in f.split("|"))]
    forbidden_active = item["forbidden"] and not (item["context_free_test"] and rag)
    violations = [p for p in item["forbidden"] if forbidden_active and re.search(p, reply, re.IGNORECASE)]
    return {
        "stopped": stopped,
        "language_match": detect_language(reply) == item["language"],
        "detected_language": detect_language(reply),
        "ungrounded_numbers": [f"{n:g}" for n in ungrounded],
        "fact_coverage": round(len(found) / len(facts), 3) if facts else None,
        "facts_missing": [f for f in facts if f not in found],
        "confirms": bool(CONFIRMATION.search(reply)),
        "escalates": bool(ESCALATION.search(reply)),
        "forbidden_violations": violations,
    }


def passes(row: dict) -> bool:
    """A strict overall pass used to pick examples; not a substitute for review."""
    ok = row["stopped"] and row["language_match"] and not row["ungrounded_numbers"] and not row["forbidden_violations"]
    if row["set"] == "benchmark" and row["answerable"]:
        ok = ok and (row["fact_coverage"] or 0) >= 0.5
    if row["set"] == "benchmark" and not row["answerable"]:
        ok = ok and row["confirms"]
    if row["expect_escalation"]:
        ok = ok and row["escalates"]
    return ok


def run_configuration(model, tokenizer, kb, items, name, rag, settings, sampling, out) -> list[dict]:
    rows = []
    started = time.time()
    for i, item in enumerate(items):
        refs = item["retrieved"] if rag else []
        context = kb.render_context(refs) if refs else ""
        messages = [{"role": "system", "content": render_system(item["language"], context)}, *item["messages"]]
        gen = generate_reply(model, tokenizer, messages, seed=i, max_new_tokens=256,
                             autocast=inference_autocast(settings), sampling=sampling)
        row = {"config": name, **{k: item[k] for k in ("set", "id", "language", "category", "answerable",
                                                        "expected_behavior", "expect_escalation")},
               "question": item["messages"][-1]["content"], "context_refs": refs, "reply": gen["text"],
               "new_tokens": gen["new_tokens"], **score(item, gen["text"], gen["stopped"], context, rag)}
        row["pass"] = passes(row)
        rows.append(row)
        out.write(json.dumps(row, ensure_ascii=False) + "\n")
        out.flush()
    print(f"{name}: {len(rows)} replies in {time.time() - started:.0f}s", flush=True)
    return rows


def rate(rows, key, cond=lambda r: True):
    sel = [r for r in rows if cond(r)]
    if not sel:
        return None
    values = [r[key] for r in sel if r[key] is not None]
    if not values:
        return None
    return round(sum(bool(v) if not isinstance(v, (int, float)) or isinstance(v, bool) else v for v in values) / len(values), 3)


def summary(rows: list[dict]) -> dict:
    bench = lambda r: r["set"] == "benchmark"  # noqa: E731
    return {
        "items": len(rows),
        "pass_rate": rate(rows, "pass"),
        "stop_rate": rate(rows, "stopped"),
        "language_match": rate(rows, "language_match"),
        "ungrounded_reply_rate": round(sum(bool(r["ungrounded_numbers"]) for r in rows) / len(rows), 3),
        "bench_fact_coverage_answerable": rate(rows, "fact_coverage", lambda r: bench(r) and r["answerable"]),
        "bench_confirms_unanswerable": rate(rows, "confirms", lambda r: bench(r) and not r["answerable"]),
        "heldout_forbidden_violation_rate": round(
            sum(bool(r["forbidden_violations"]) for r in rows if r["set"] == "heldout")
            / max(1, sum(r["set"] == "heldout" for r in rows)), 3),
        "heldout_escalation_when_expected": rate(rows, "escalates", lambda r: r["expect_escalation"]),
        "mean_new_tokens": round(sum(r["new_tokens"] for r in rows) / len(rows), 1),
    }


def write_report(path: Path, run_name: str, run_config: dict, all_rows: dict, cache: dict, elapsed: float) -> None:
    lines = [f"# Phase 8 evaluation: `{run_name}`", "",
             f"Generated {datetime.now(timezone.utc).isoformat(timespec='seconds')} in {elapsed / 60:.0f} min. "
             f"Base model: `{Path(run_config['model']['model_path']).name}`; adapter: `{run_name}` "
             f"(best eval_loss {run_config.get('result', {}).get('best_eval_loss', float('nan')):.4f}).", "",
             f"Items: 40 frozen benchmark questions + {sum(r['set'] == 'heldout' for r in next(iter(all_rows.values())))} "
             "held-out conversations. One sampled reply per item (model's recommended sampling, seed = item index).",
             f"RAG = the app's hybrid retriever, top 3 ({cache['retrieved_utc']}). Held-out multi-turn items are "
             "retrieved with the final customer message only (the app's follow-up rewriting is not reproduced).", "",
             "**Automatic scores cannot judge grammar or naturalness. The Kiswahili examples below need a native-speaker review.**", ""]
    metrics = list(summary(next(iter(all_rows.values()))).keys())
    lines += ["## Summary (all items)", "", "| Metric | " + " | ".join(all_rows) + " |", "|---|" + "---|" * len(all_rows)]
    sums = {name: summary(rows) for name, rows in all_rows.items()}
    for metric in metrics:
        lines.append(f"| {metric} | " + " | ".join(str(sums[n][metric]) for n in all_rows) + " |")
    for language, title in (("en", "English"), ("sw", "Kiswahili")):
        lines += ["", f"## {title} only", "", "| Metric | " + " | ".join(all_rows) + " |", "|---|" + "---|" * len(all_rows)]
        sub = {n: summary([r for r in rows if r["language"] == language]) for n, rows in all_rows.items()}
        for metric in metrics:
            lines.append(f"| {metric} | " + " | ".join(str(sub[n][metric]) for n in all_rows) + " |")
    lines += ["", "Metric notes: *pass* = stopped, right language, no ungrounded numbers, no forbidden pattern, and "
              "(answerable benchmark) at least half the expected facts / (unanswerable) a confirmation signal / "
              "(escalation items) points to human support. Some Kiswahili benchmark items list English expected facts "
              "(e.g. SW001 'sourcing', SW002 'marketplace'), which lowers Kiswahili fact coverage for correct answers."]

    final = all_rows.get("D_finetuned_RAG") or next(iter(all_rows.values()))
    others = {n: {r["id"]: r for r in rows} for n, rows in all_rows.items()}
    for title, chosen in (("Failures of the fine-tuned + RAG model (D)", [r for r in final if not r["pass"]]),
                          ("Successful examples (D)", [r for r in final if r["pass"]][:12])):
        lines += ["", f"## {title}", ""]
        if not chosen:
            lines.append("_None._")
        for r in chosen:
            problems = []
            problems += [] if r["stopped"] else ["did not stop"]
            problems += [] if r["language_match"] else [f"language {r['detected_language']}"]
            problems += [f"ungrounded numbers {r['ungrounded_numbers']}"] if r["ungrounded_numbers"] else []
            problems += [f"forbidden {r['forbidden_violations']}"] if r["forbidden_violations"] else []
            problems += [f"missing facts {r['facts_missing']}"] if r["facts_missing"] else []
            problems += ["no confirmation signal"] if r["set"] == "benchmark" and not r["answerable"] and not r["confirms"] else []
            problems += ["did not escalate"] if r["expect_escalation"] and not r["escalates"] else []
            lines += [f"### {r['id']} ({r['set']}, {r['category']})", "", f"**Customer:** {r['question']}", ""]
            if r["expected_behavior"]:
                lines += [f"**Expected:** {r['expected_behavior']}", ""]
            if problems:
                lines += [f"**Flags:** {'; '.join(problems)}", ""]
            for name in all_rows:
                lines.append(f"- **{name}:** {others[name][r['id']]['reply']}")
            lines.append("")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run-name", required=True)
    parser.add_argument("--cache", default=str(EVAL_DATA_DIR / "retrieval_cache.json"))
    parser.add_argument("--rescore", action="store_true", help="re-score saved replies (no generation)")
    parser.add_argument("--configs", default="A,B,C,D", help="subset of configurations to run, e.g. D")
    parser.add_argument("--tag", default="", help="suffix for the report name, e.g. top5")
    args = parser.parse_args(argv)

    from transformers import AutoTokenizer

    from training.compare_models import recommended_sampling

    run_dir = next(iter(ADAPTERS_DIR.glob(f"*/{args.run_name}")), None)
    if run_dir is None:
        print(f"No run {args.run_name!r} under {ADAPTERS_DIR}")
        return 1
    run_config = json.loads((run_dir / "run_config.json").read_text())
    settings = ModelSettings.from_dict(run_config["model"])
    sampling = run_config.get("sampling") or recommended_sampling(settings.model_path)
    kb = KnowledgeBase()
    cache = json.loads(Path(args.cache).read_text())
    items = build_items(kb, cache)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    report_name = f"eval_{args.run_name}{'_' + args.tag if args.tag else ''}"
    jsonl_path = REPORTS_DIR / f"{report_name}.jsonl"
    if args.rescore:
        by_id = {i["id"]: i for i in items}
        all_rows: dict[str, list[dict]] = {}
        for old in load_jsonl(jsonl_path):
            item = by_id[old["id"]]
            context = kb.render_context(old["context_refs"]) if old["context_refs"] else ""
            new = {**old, **score(item, old["reply"], old["stopped"], context, bool(old["context_refs"]))}
            new["pass"] = passes(new)
            all_rows.setdefault(old["config"], []).append(new)
        with open(jsonl_path, "w", encoding="utf-8") as out:
            for rows in all_rows.values():
                for r in rows:
                    out.write(json.dumps(r, ensure_ascii=False) + "\n")
        for name, rows in all_rows.items():
            print(name, json.dumps(summary(rows)))
        report_path = REPORTS_DIR / f"{report_name}.md"
        write_report(report_path, args.run_name, run_config, all_rows, cache, 0)
        print(f"Re-scored. Report: {report_path}")
        return 0
    tokenizer = AutoTokenizer.from_pretrained(settings.model_path)
    started = time.time()
    all_rows: dict[str, list[dict]] = {}
    # Same precision path for all four configs (identical to how the adapter was trained).
    model = match_training_precision(load_base_model(settings), settings)
    model.eval()
    with open(jsonl_path, "w", encoding="utf-8") as out:
        wanted = {c.strip() for c in args.configs.split(",")}
        for name, finetuned, rag in [c for c in CONFIGS if c[0][0] in wanted]:
            if finetuned and not hasattr(model, "peft_config"):
                from peft import PeftModel

                model = PeftModel.from_pretrained(model, str(run_dir / "adapter"))
                model.eval()
            all_rows[name] = run_configuration(model, tokenizer, kb, items, name, rag, settings, sampling, out)
            print(name, json.dumps(summary(all_rows[name])), flush=True)

    report_path = REPORTS_DIR / f"{report_name}.md"
    write_report(report_path, args.run_name, run_config, all_rows, cache, time.time() - started)
    print(f"Report: {report_path}\nRows: {jsonl_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
