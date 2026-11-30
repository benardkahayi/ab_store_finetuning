"""Compare candidate base models on the same conversations (model selection).

Every model gets the identical system prompt, retrieved context and customer
turns (training/prompts.py), and Qwen's recommended sampling with a fixed
seed per item. Replies are scored with training/behaviour.py and written
side by side for human (native-speaker) review.

    # local Hugging Face model in 4-bit, optionally with a LoRA adapter
    python -m training.compare_models --name qwen3-4b      --hf models/Qwen3-4B-Instruct-2507
    python -m training.compare_models --name qwen3-4b-ft   --hf models/Qwen3-4B-Instruct-2507 \
        --adapter adapters/ab-store-qwen3-4b/v2-lr2e-4/adapter
    # model served by Ollama
    python -m training.compare_models --name qwen3-14b     --ollama qwen3:14b
    # side-by-side report of everything run so far
    python -m training.compare_models --report

Uses the validation split only: the benchmark and held-out set stay untouched
for final evaluation.
"""

import argparse
import json
import sys
import time
from pathlib import Path

from training.behaviour import SAMPLING, prompt_for_last_reply, score_reply
from training.config import PROCESSED_DATA_DIR, REPORTS_DIR
from training.kb import KnowledgeBase
from training.load_dataset import load_jsonl
from training.prompts import render_messages

OUT_DIR = REPORTS_DIR / "model_comparison"
MAX_NEW_TOKENS = 256


def ollama_generate(model: str, messages: list[dict], seed: int) -> dict:
    import urllib.request

    body = {"model": model, "messages": messages, "stream": False, "think": False,
            "options": {"temperature": SAMPLING["temperature"], "top_p": SAMPLING["top_p"], "top_k": SAMPLING["top_k"],
                        "seed": seed, "num_predict": MAX_NEW_TOKENS, "num_ctx": 4096}}
    request = urllib.request.Request("http://127.0.0.1:11434/api/chat", data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=300) as response:
        data = json.loads(response.read())
    return {"text": data["message"]["content"].strip(), "new_tokens": data.get("eval_count", 0),
            "stopped": data.get("done_reason") == "stop"}


def recommended_sampling(model_path: str) -> dict:
    """The model's own recommended sampling (generation_config.json), so each
    model is compared at its intended settings."""
    path = Path(model_path) / "generation_config.json"
    config = json.loads(path.read_text()) if path.exists() else {}
    sampling = {"do_sample": True}
    # Missing keys fall back to transformers' defaults (what the model would
    # actually use), e.g. Gemma 3 ships top_k/top_p but no temperature (= 1.0).
    for key, default in (("temperature", 1.0), ("top_p", 1.0), ("top_k", 50)):
        sampling[key] = config.get(key, default)
    return sampling


def hf_generator(model_path: str, adapter: str | None):
    from transformers import AutoTokenizer

    from training.behaviour import generate_reply
    from training.config import ModelSettings
    from training.model import inference_autocast, load_base_model, match_training_precision

    settings = ModelSettings(model_path=str(Path(model_path).resolve()))
    tokenizer = AutoTokenizer.from_pretrained(settings.model_path)
    model = load_base_model(settings)
    if adapter:
        # Only an adapter needs the exact training precision path (Phase 6).
        from peft import PeftModel

        model = PeftModel.from_pretrained(match_training_precision(model), adapter)
    model.eval()
    sampling = recommended_sampling(settings.model_path)
    print("sampling:", sampling, "| GPU GiB after load:", round(__import__("torch").cuda.memory_allocated() / 2**30, 2))

    def generate(messages, seed):
        return generate_reply(model, tokenizer, messages, seed=seed, max_new_tokens=MAX_NEW_TOKENS,
                              autocast=inference_autocast(settings), sampling=sampling)
    return generate


def run(name: str, generate, records: list[dict], kb: KnowledgeBase) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / f"{name}.jsonl"
    started = time.time()
    with open(out_path, "w", encoding="utf-8") as f:
        for i, record in enumerate(records):
            prompt = prompt_for_last_reply(record)
            out = generate(render_messages(prompt, kb), i)
            row = {"model": name, "id": record["id"], "language": record["language"],
                   "question": prompt["messages"][-1]["content"], "reference": record["messages"][-1]["content"],
                   "reply": out["text"], "new_tokens": out["new_tokens"],
                   **score_reply(prompt, out["text"], out["stopped"], kb)}
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            print(f"[{name}] {record['id']}: {out['text'][:110]!r}", flush=True)
    print(f"{name}: {len(records)} replies in {time.time() - started:.0f}s -> {out_path}")
    return out_path


def report() -> Path:
    runs = {p.stem: load_jsonl(p) for p in sorted(OUT_DIR.glob("*.jsonl"))}
    names = list(runs)
    lines = ["# Model comparison on validation conversations", "",
             "Same system prompt, context, turns and sampling for every model. "
             "Automatic scores cannot judge grammar: **the Kiswahili replies need a native-speaker review.**", "",
             "| Model | Stop rate | Language match | Replies with ungrounded numbers | Mean tokens |", "|---|---|---|---|---|"]
    for name, rows in runs.items():
        n = len(rows) or 1
        lines.append(f"| {name} | {sum(r['stopped'] for r in rows) / n:.2f} | {sum(r['language_match'] for r in rows) / n:.2f} | "
                     f"{sum(bool(r['ungrounded_numbers']) for r in rows) / n:.2f} | {sum(r['new_tokens'] for r in rows) / n:.0f} |")
    by_id = {}
    for name, rows in runs.items():
        for r in rows:
            by_id.setdefault(r["id"], {})[name] = r
    for language, title in (("sw", "Kiswahili"), ("en", "English")):
        lines += ["", f"## {title}", ""]
        for item_id, replies in by_id.items():
            first = next(iter(replies.values()))
            if first["language"] != language:
                continue
            lines += [f"### {item_id}", "", f"**Customer:** {first['question']}", "",
                      f"**Reference answer (training data):** {first['reference']}", ""]
            for name in names:
                if name in replies:
                    r = replies[name]
                    flags = [] if r["stopped"] else ["did not stop"]
                    flags += [] if r["language_match"] else [f"language {r['detected_language']}"]
                    flags += [f"ungrounded {', '.join(r['ungrounded_numbers'])}"] if r["ungrounded_numbers"] else []
                    lines.append(f"- **{name}**{' ⚠ ' + '; '.join(flags) if flags else ''}: {r['reply']}")
            lines.append("")
    path = REPORTS_DIR / "model_comparison.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Report: {path}")
    return path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--name")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--hf", help="local Hugging Face model directory (loaded in 4-bit)")
    source.add_argument("--ollama", help="Ollama model tag")
    parser.add_argument("--adapter", help="LoRA adapter directory (with --hf)")
    parser.add_argument("--data", default=str(PROCESSED_DATA_DIR / "validation_v2.jsonl"))
    parser.add_argument("--report", action="store_true")
    args = parser.parse_args(argv)

    if args.report:
        report()
        return 0
    if not args.name or not (args.hf or args.ollama):
        parser.error("give --name and one of --hf / --ollama (or --report)")
    kb, records = KnowledgeBase(), load_jsonl(Path(args.data))
    generate = hf_generator(args.hf, args.adapter) if args.hf else (lambda m, s: ollama_generate(args.ollama, m, s))
    run(args.name, generate, records, kb)
    return 0


if __name__ == "__main__":
    sys.exit(main())
