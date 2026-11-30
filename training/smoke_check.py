"""Verify a finished training run from a FRESH process (Phase 6 gate).

    .venv/bin/python -m training.smoke_check --run-name smoke
    .venv/bin/python -m training.smoke_check --run-name gemma12b-smoke

Works for any base model: settings, sampling and precision are read from the
run's run_config.json, so the check loads exactly what training used.

Checks:
  1. training loss finite and lower at the end than at the start; eval_loss logged
  2. the adapter directory holds only LoRA weights (no base-model copy)
  3. base model + saved adapter, loaded the way serving loads it, reproduces the
     in-memory model's probe logits (same top-1 tokens, max diff < 0.05)
  4. the adapter learned to stop: teacher-forced p(end-of-turn token) at the
     end of validation replies is higher than the base model's
Not gating (quality is judged in Phase 8): sampled generations with the
model's recommended settings, reporting stop rate and language match.
Writes reports/smoke_<run>.json.
"""

import argparse
import json
import sys

import torch

from peft import PeftModel

from training.behaviour import generate_reply
from training.config import ADAPTERS_DIR, LOGS_DIR, PROCESSED_DATA_DIR, REPORTS_DIR, ModelSettings
from training.format_dataset import end_of_turn, format_record, load_tokenizer
from training.kb import KnowledgeBase
from training.language import detect_language
from training.load_dataset import load_jsonl
from training.model import inference_autocast, load_base_model, match_training_precision
from training.train import PROBES, probe_logits, probe_messages

MAX_LOGIT_DIFF = 0.05
# r=16 on all projections in fp32: Qwen3-4B ~132 MB, Gemma 3 12B ~262 MB (+ tokenizer
# files ~33 MB). A merged/full model copy would be several GB.
MAX_ADAPTER_MB = 600


def check_logs(log_dir) -> dict:
    history = json.loads((log_dir / "log_history.json").read_text())
    losses = [h["loss"] for h in history if "loss" in h]
    evals = [h["eval_loss"] for h in history if "eval_loss" in h]
    first, last = sum(losses[:2]) / len(losses[:2]), sum(losses[-2:]) / len(losses[-2:])
    return {"train_losses": losses, "eval_losses": evals,
            "ok": bool(losses) and all(map(lambda x: x == x and abs(x) != float("inf"), losses))
                  and last < first and bool(evals)}


def check_adapter(adapter_dir) -> dict:
    files = {p.name: round(p.stat().st_size / 1e6, 2) for p in adapter_dir.iterdir() if p.is_file()}
    total = sum(files.values())
    return {"files": files, "total_mb": round(total, 2),
            "ok": "adapter_model.safetensors" in files and "adapter_config.json" in files
                  and total < MAX_ADAPTER_MB and not any(n.startswith("model-") for n in files)}


def check_reload(model, tokenizer, kb, run_dir, settings) -> dict:
    reference = torch.load(run_dir / "probe_logits.pt")
    with inference_autocast(settings):
        current = probe_logits(model, tokenizer, kb)
    rows = []
    for ref, cur in zip(reference, current):
        rows.append({"max_abs_diff": round((ref - cur).abs().max().item(), 4),
                     "top1_match": bool((ref.argmax(-1) == cur.argmax(-1)).all())})
    # Same precision path as training -> expected to be (near) bit-identical.
    return {"probes": rows, "ok": all(r["top1_match"] and r["max_abs_diff"] < MAX_LOGIT_DIFF for r in rows)}


SEEDS = (0, 1, 2)


@torch.no_grad()
def eos_probability(model, tokenizer, kb, records, settings) -> dict:
    """Teacher-forced p(end-of-turn) at the position where each reply ends.
    Logits only at those positions (full logits do not fit for 262k vocabularies)."""
    end_id = tokenizer.convert_tokens_to_ids(end_of_turn(tokenizer))
    probs = []
    for record in records:
        out = format_record(record, tokenizer, kb)
        ids, labels = out["input_ids"], out["labels"]
        positions = [i - 1 for i in range(1, len(ids)) if labels[i] == end_id]
        with inference_autocast(settings):
            logits = model(input_ids=torch.tensor([ids], device="cuda"),
                           logits_to_keep=torch.tensor(positions, device="cuda")).logits[0].float()
        probs += logits.softmax(-1)[:, end_id].tolist()
    return {"mean": round(sum(probs) / len(probs), 4), "min": round(min(probs), 4), "n": len(probs)}


def generation_report(model, tokenizer, kb, settings, sampling) -> dict:
    """Quality signal only (not a mechanics gate): stop rate and language match."""
    rows = []
    for probe in PROBES:
        for seed in SEEDS:
            out = generate_reply(model, tokenizer, probe_messages(probe, kb), seed=seed, max_new_tokens=200,
                                 autocast=inference_autocast(settings), sampling=sampling)
            rows.append({"language": probe["language"], "seed": seed, "reply": out["text"],
                         "new_tokens": out["new_tokens"], "stopped": out["stopped"],
                         "detected_language": detect_language(out["text"])})
    n = len(rows)
    return {"sampling": sampling, "generations": rows,
            "stop_rate": round(sum(r["stopped"] for r in rows) / n, 2),
            "language_match_rate": round(sum(r["detected_language"] == r["language"] for r in rows) / n, 2)}


def find_run_dir(run_name: str):
    matches = [d for d in ADAPTERS_DIR.glob(f"*/{run_name}") if (d / "run_config.json").exists()]
    if len(matches) != 1:
        raise SystemExit(f"expected exactly one run named {run_name!r} under {ADAPTERS_DIR}, found {matches}")
    return matches[0]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run-name", required=True)
    args = parser.parse_args(argv)

    run_dir = find_run_dir(args.run_name)
    run_config = json.loads((run_dir / "run_config.json").read_text())
    settings = ModelSettings.from_dict(run_config["model"])
    sampling = run_config.get("sampling") or {"do_sample": True, "temperature": 0.7, "top_p": 0.8, "top_k": 20}
    report = {"run": args.run_name, "model": settings.model_path, "logs": check_logs(LOGS_DIR / args.run_name),
              "adapter": check_adapter(run_dir / "adapter")}
    tokenizer, kb = load_tokenizer(settings.model_path), KnowledgeBase()
    validation = load_jsonl(PROCESSED_DATA_DIR / "validation_v2.jsonl")

    # Base model first (same precision path as training), then attach the adapter in place.
    base = match_training_precision(load_base_model(settings), settings)
    base_eos = eos_probability(base, tokenizer, kb, validation, settings)
    model = PeftModel.from_pretrained(base, str(run_dir / "adapter"))
    model.eval()
    model.config.use_cache = True

    report["reload"] = check_reload(model, tokenizer, kb, run_dir, settings)
    adapter_eos = eos_probability(model, tokenizer, kb, validation, settings)
    report["eos"] = {"base": base_eos, "adapter": adapter_eos, "ok": adapter_eos["mean"] > base_eos["mean"]}
    report["quality"] = generation_report(model, tokenizer, kb, settings, sampling)
    report["passed"] = all(report[k]["ok"] for k in ("logs", "adapter", "reload", "eos"))

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    (REPORTS_DIR / f"smoke_{args.run_name}.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({k: (v["ok"] if isinstance(v, dict) and "ok" in v else v) for k, v in report.items() if k != "quality"}))
    print("eos:", report["eos"])
    print("quality: stop_rate", report["quality"]["stop_rate"], "language_match_rate", report["quality"]["language_match_rate"])
    for g in report["quality"]["generations"]:
        print(f"  [{g['language']} seed {g['seed']}] stop={g['stopped']} lang={g['detected_language']}: {g['reply'][:140]}")
    print("MECHANICS GATE PASSED" if report["passed"] else "MECHANICS GATE FAILED")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
