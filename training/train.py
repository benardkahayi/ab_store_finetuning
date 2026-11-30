"""QLoRA fine-tuning of Qwen3-4B-Instruct-2507 with assistant-only loss.

    # mechanics check (~10 optimizer steps on a small subset)
    .venv/bin/python -m training.train --run-name smoke --smoke
    # full run with the defaults in training/config.py
    .venv/bin/python -m training.train --run-name v2-r16

Outputs:
    adapters/ab-store-qwen3-4b/<run>/adapter/       LoRA adapter only (best by eval_loss)
    adapters/ab-store-qwen3-4b/<run>/run_config.json settings, versions, data manifest
    adapters/ab-store-qwen3-4b/<run>/probe_logits.pt reference logits for reload check
    checkpoints/<run>/                               intermediate Trainer checkpoints
    logs/<run>/log_history.json                      losses, lr, grad norms per step
"""

import os

# Must be set before CUDA initialises (reduces fragmentation with varying lengths).
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")

import argparse  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import shutil  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from dataclasses import asdict  # noqa: E402
from datetime import datetime, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

import torch  # noqa: E402

from training.config import ADAPTERS_DIR, LOGS_DIR, PROCESSED_DATA_DIR, PROJECT_DIR, ModelSettings, TrainSettings  # noqa: E402
from training.behaviour import run_probes  # noqa: E402
from training.format_dataset import build_tokenized_dataset, load_tokenizer, stats  # noqa: E402
from training.kb import KnowledgeBase  # noqa: E402
from training.load_dataset import load_jsonl  # noqa: E402
from training.model import load_base_model, prepare_for_training, trainable_parameters  # noqa: E402
from training.prompts import PROMPT_VERSION, render_system  # noqa: E402

ADAPTER_FAMILY = "ab-store-qwen3-4b"  # Qwen3-4B runs (kept for existing adapters)


def adapter_family(model_path: str) -> str:
    name = Path(model_path).name.lower()
    return ADAPTER_FAMILY if name.startswith("qwen3-4b") else f"ab-store-{name}"
CHECKPOINTS_DIR = PROJECT_DIR / "checkpoints"

# Fixed prompts for the reload check and the smoke-test generations. Not from
# any training, validation or evaluation file.
PROBES = [
    {"language": "en", "refs": ["shipping_rates.md#1. Air Shipping"],
     "question": "Hello, I want to send 4 kg of clothes by air. How does the charge work?"},
    {"language": "sw", "refs": ["shipping_rates.md#3. Collection Period", "services.md#Tanzania Collection"],
     "question": "Habari, mzigo wangu ukifika nitapata muda gani wa kuuchukua?"},
]


def probe_messages(probe: dict, kb: KnowledgeBase) -> list[dict]:
    return [{"role": "system", "content": render_system(probe["language"], kb.render_context(probe["refs"]))},
            {"role": "user", "content": probe["question"]}]


@torch.no_grad()
def probe_logits(model, tokenizer, kb: KnowledgeBase) -> list[torch.Tensor]:
    """Logits of the last 8 prompt positions for each probe (fp32, CPU)."""
    model.eval()
    out = []
    for probe in PROBES:
        ids = tokenizer.apply_chat_template(probe_messages(probe, kb), add_generation_prompt=True,
                                            tokenize=True, return_dict=True, return_tensors="pt")
        logits = model(input_ids=ids["input_ids"].cuda(), attention_mask=ids["attention_mask"].cuda(),
                       logits_to_keep=8).logits
        out.append(logits[0, -8:].float().cpu())
    return out


def behaviour_callback(tokenizer, kb, records, out_path, sampling=None):
    """Generate replies to the validation conversations before training and after
    every evaluation: eval_loss alone does not reveal language flips or runaway
    generation (both seen in the Phase 6 smoke run)."""
    from transformers import TrainerCallback

    class BehaviourCallback(TrainerCallback):
        def _run(self, model, state, label, metrics=None):
            was_training = model.training
            model.eval()
            started = time.time()
            result = run_probes(model, tokenizer, kb, records, sampling=sampling)
            if was_training:
                model.train()
            entry = {"label": label, "step": state.global_step, "epoch": state.epoch,
                     "eval_loss": (metrics or {}).get("eval_loss"), "seconds": round(time.time() - started, 1),
                     **result}
            with open(out_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
            print(f"BEHAVIOUR [{label} step {state.global_step}] eval_loss={entry['eval_loss']} {result['summary']}")

        def on_train_begin(self, args, state, control, model=None, **kwargs):
            self._run(model, state, "before_training")

        def on_evaluate(self, args, state, control, model=None, metrics=None, **kwargs):
            self._run(model, state, "evaluation", metrics)

    return BehaviourCallback()


def versions() -> dict:
    import bitsandbytes, datasets, peft, transformers, trl  # noqa: E401

    return {"torch": torch.__version__, "cuda": torch.version.cuda, "transformers": transformers.__version__,
            "trl": trl.__version__, "peft": peft.__version__, "bitsandbytes": bitsandbytes.__version__,
            "datasets": datasets.__version__, "gpu": torch.cuda.get_device_name(0)}


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run-name", required=True)
    parser.add_argument("--smoke", action="store_true", help="10 optimizer steps on a small subset")
    parser.add_argument("--epochs", type=float)
    parser.add_argument("--learning-rate", type=float)
    parser.add_argument("--grad-accum", type=int)
    parser.add_argument("--lora-r", type=int)
    parser.add_argument("--lora-alpha", type=int)
    parser.add_argument("--model-path", help="base model directory (default: Qwen3-4B from config)")
    parser.add_argument("--data-version", help="processed split version, e.g. v3 -> train_v3.jsonl / validation_v3.jsonl")
    parser.add_argument("--upcast", choices=["all", "norms"], help="ModelSettings.upcast_to_fp32")
    parser.add_argument("--selective-logits", action="store_true", help="logits only at trained positions")
    parser.add_argument("--no-behaviour", action="store_true", help="skip per-epoch generation probes")
    parser.add_argument("--overwrite", action="store_true")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    from trl import SFTConfig, SFTTrainer

    args = parse_args(argv)
    model_settings, train_settings = ModelSettings(), TrainSettings()
    if args.smoke:
        train_settings.max_steps = 10
        train_settings.gradient_accumulation_steps = 2
        train_settings.train_subset = 20
        train_settings.validation_subset = 6
        train_settings.eval_every_steps = 5
    for name, value in (("epochs", args.epochs), ("learning_rate", args.learning_rate),
                        ("gradient_accumulation_steps", args.grad_accum)):
        if value is not None:
            setattr(train_settings, name, value)
    if args.lora_r:
        model_settings.lora.r = args.lora_r
    if args.lora_alpha:
        model_settings.lora.alpha = args.lora_alpha
    if args.model_path:
        model_settings.model_path = str(Path(args.model_path).resolve())
    if args.upcast:
        model_settings.upcast_to_fp32 = args.upcast
    if args.selective_logits:
        train_settings.selective_logits = True
    if args.data_version:
        train_settings.train_file = str(PROCESSED_DATA_DIR / f"train_{args.data_version}.jsonl")
        train_settings.validation_file = str(PROCESSED_DATA_DIR / f"validation_{args.data_version}.jsonl")

    from training.compare_models import recommended_sampling

    sampling = recommended_sampling(model_settings.model_path)
    family = adapter_family(model_settings.model_path)
    run_dir = ADAPTERS_DIR / family / args.run_name
    checkpoint_dir = CHECKPOINTS_DIR / args.run_name
    log_dir = LOGS_DIR / args.run_name
    if run_dir.exists():
        if not args.overwrite:
            print(f"{run_dir} exists; choose another --run-name or pass --overwrite")
            return 1
        shutil.rmtree(run_dir)
        shutil.rmtree(checkpoint_dir, ignore_errors=True)
    for d in (run_dir, checkpoint_dir, log_dir):
        d.mkdir(parents=True, exist_ok=True)

    # ---- data
    tokenizer, kb = load_tokenizer(model_settings.model_path), KnowledgeBase()
    train_records = load_jsonl(Path(train_settings.train_file))
    val_records = load_jsonl(Path(train_settings.validation_file))
    if train_settings.train_subset:
        train_records = train_records[: train_settings.train_subset]
    if train_settings.validation_subset:
        val_records = val_records[: train_settings.validation_subset]
    train_ds = build_tokenized_dataset(train_records, tokenizer, kb, train_settings.max_length)
    val_ds = build_tokenized_dataset(val_records, tokenizer, kb, train_settings.max_length)
    data_stats = {"train": stats(list(train_ds)), "validation": stats(list(val_ds))}
    print("DATA", json.dumps(data_stats))

    manifest_path = Path(train_settings.train_file).with_name(Path(train_settings.train_file).name.replace("train_", "manifest_").replace(".jsonl", ".json"))
    run_config = {
        "run_name": args.run_name, "adapter_family": family, "smoke": args.smoke, "sampling": sampling,
        "started_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "model": model_settings.to_dict(), "train": asdict(train_settings), "prompt_version": PROMPT_VERSION,
        "data": data_stats, "dataset_manifest": json.loads(manifest_path.read_text()) if manifest_path.exists() else None,
        "versions": versions(),
    }
    (run_dir / "run_config.json").write_text(json.dumps(run_config, indent=2) + "\n")

    # ---- model
    torch.manual_seed(train_settings.seed)
    model = prepare_for_training(load_base_model(model_settings), model_settings)
    params = trainable_parameters(model)
    print("PARAMS", params)

    per_epoch = math.ceil(len(train_ds) / (train_settings.per_device_batch_size * train_settings.gradient_accumulation_steps))
    strategy = "steps" if train_settings.eval_every_steps else "epoch"
    sft_args = SFTConfig(
        output_dir=str(checkpoint_dir),
        max_length=train_settings.max_length,
        per_device_train_batch_size=train_settings.per_device_batch_size,
        per_device_eval_batch_size=1,
        gradient_accumulation_steps=train_settings.gradient_accumulation_steps,
        learning_rate=train_settings.learning_rate,
        lr_scheduler_type=train_settings.lr_scheduler,
        warmup_steps=train_settings.warmup,
        weight_decay=train_settings.weight_decay,
        max_grad_norm=train_settings.max_grad_norm,
        num_train_epochs=train_settings.epochs,
        max_steps=train_settings.max_steps,
        bf16=model_settings.quant.compute_dtype == "bfloat16",
        fp16=model_settings.quant.compute_dtype == "float16",
        activation_checkpointing=model_settings.gradient_checkpointing,
        activation_checkpointing_kwargs={"use_reentrant": False},
        eval_strategy=strategy, save_strategy=strategy,
        eval_steps=train_settings.eval_every_steps or None, save_steps=train_settings.eval_every_steps or None,
        load_best_model_at_end=True, metric_for_best_model="eval_loss", greater_is_better=False,
        save_total_limit=train_settings.save_total_limit, save_only_model=False,
        logging_steps=train_settings.logging_steps,
        report_to="none", seed=train_settings.seed, data_seed=train_settings.seed,
        packing=False, shuffle_dataset=True, dataloader_num_workers=0,
        # eval needs only the loss; full eval logits would not fit for large vocabularies
        prediction_loss_only=train_settings.selective_logits,
    )
    callbacks = []
    if not (args.no_behaviour or args.smoke):
        callbacks.append(behaviour_callback(tokenizer, kb, val_records, log_dir / "behaviour.jsonl", sampling))

    trainer_class = SFTTrainer
    if train_settings.selective_logits:
        from training.loss import selective_causal_lm_loss

        class SelectiveLogitsSFTTrainer(SFTTrainer):
            """Assistant-only loss with logits computed only at trained positions."""

            def compute_loss(self, model, inputs, return_outputs=False, num_items_in_batch=None):
                loss, outputs = selective_causal_lm_loss(model, inputs, num_items_in_batch)
                return (loss, outputs) if return_outputs else loss

        trainer_class = SelectiveLogitsSFTTrainer
    trainer = trainer_class(model=model, args=sft_args, train_dataset=train_ds, eval_dataset=val_ds,
                         processing_class=tokenizer, callbacks=callbacks)

    # Guard: SFTTrainer must not have changed our labels (also covered by tests/test_masking.py).
    if sorted(map(tuple, trainer.train_dataset["labels"])) != sorted(map(tuple, train_ds["labels"])):
        raise RuntimeError("SFTTrainer altered the prepared labels; refusing to train")

    print(f"TRAIN {len(train_ds)} examples, {per_epoch} optimizer steps/epoch, max_steps={train_settings.max_steps}")
    torch.cuda.reset_peak_memory_stats()
    started = time.time()
    result = trainer.train()
    seconds = time.time() - started
    final_eval = trainer.evaluate()

    # ---- save (trainer has reloaded the best checkpoint)
    adapter_dir = run_dir / "adapter"
    trainer.save_model(str(adapter_dir))
    torch.save(probe_logits(trainer.model, tokenizer, kb), run_dir / "probe_logits.pt")

    history = trainer.state.log_history
    (log_dir / "log_history.json").write_text(json.dumps(history, indent=1) + "\n")
    summary = {
        "train_seconds": round(seconds, 1), "global_steps": result.global_step,
        "train_loss": result.training_loss, "best_eval_loss": trainer.state.best_metric,
        "best_checkpoint": trainer.state.best_model_checkpoint, "final_eval": final_eval,
        "peak_gpu_gib": round(torch.cuda.max_memory_allocated() / 1024 ** 3, 2), "params": params,
        "finished_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    run_config["result"] = summary
    (run_dir / "run_config.json").write_text(json.dumps(run_config, indent=2) + "\n")
    print("RESULT", json.dumps(summary, indent=1))
    print(f"Adapter saved to {adapter_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
