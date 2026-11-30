"""Measure QLoRA memory and numerical health WITHOUT training.

Loads the 4-bit model, applies k-bit prep + LoRA, then runs on the longest
training examples: forward/backward -> AdamW step -> forward/backward.
The second step includes optimizer state, so its peak is the real training peak.

    .venv/bin/python -m training.check_memory --dtype bfloat16 --batch-size 1
    .venv/bin/python -m training.check_memory --dtype float16  --batch-size 2

Run one configuration per process so peak-memory numbers are not polluted.
"""

import argparse
import json
import math
import sys
import time
from pathlib import Path

import torch

from training.config import PROCESSED_DATA_DIR, REPORTS_DIR, ModelSettings
from training.format_dataset import build_tokenized_dataset, load_tokenizer
from training.load_dataset import load_jsonl
from training.model import compute_dtype, load_base_model, prepare_for_training, trainable_parameters

GIB = 1024 ** 3


def gib(n: int) -> float:
    return round(n / GIB, 2)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dtype", choices=["bfloat16", "float16"], default="bfloat16")
    parser.add_argument("--batch-size", type=int, default=1)
    parser.add_argument("--model-path", help="defaults to the Qwen3-4B path in training/config.py")
    parser.add_argument("--upcast", choices=["all", "norms"], default="all", help="ModelSettings.upcast_to_fp32")
    parser.add_argument("--selective-logits", action="store_true", help="compute logits only at trained positions")
    args = parser.parse_args(argv)

    from trl.trainer.sft_trainer import DataCollatorForLanguageModeling

    settings = ModelSettings()
    if args.model_path:
        settings.model_path = str(Path(args.model_path).resolve())
    settings.upcast_to_fp32 = args.upcast
    settings.quant.compute_dtype = args.dtype
    dtype = compute_dtype(settings)
    result = {"dtype": args.dtype, "batch_size": args.batch_size, "settings": settings.to_dict()}

    torch.cuda.reset_peak_memory_stats()
    base_free = torch.cuda.mem_get_info()[0]
    t0 = time.time()
    model = load_base_model(settings)
    result["load_seconds"] = round(time.time() - t0, 1)
    result["after_load_gib"] = gib(torch.cuda.memory_allocated())

    model = prepare_for_training(model, settings)
    result["after_prepare_gib"] = gib(torch.cuda.memory_allocated())
    result["params"] = trainable_parameters(model)
    lora_params = [(n, p) for n, p in model.named_parameters() if p.requires_grad]
    result["lora_param_dtypes"] = sorted({str(p.dtype) for _, p in lora_params})
    result["all_trainable_are_lora"] = all("lora_" in n for n, _ in lora_params)

    # Longest training sequences = worst case for activation memory.
    tokenizer = load_tokenizer(settings.model_path)
    rows = build_tokenized_dataset(load_jsonl(PROCESSED_DATA_DIR / "train_v2.jsonl"), tokenizer)
    rows = sorted(rows, key=lambda r: len(r["input_ids"]), reverse=True)[: args.batch_size]
    batch = DataCollatorForLanguageModeling(pad_token_id=tokenizer.pad_token_id)(rows)
    batch = {k: v.cuda() for k, v in batch.items()}
    result["sequence_lengths"] = [len(r["input_ids"]) for r in rows]

    optimizer = torch.optim.AdamW([p for _, p in lora_params], lr=2e-4)
    scaler = torch.amp.GradScaler("cuda", enabled=dtype is torch.float16)
    model.train()
    steps = []
    for step in range(2):
        torch.cuda.synchronize()
        t = time.time()
        with torch.autocast("cuda", dtype=dtype):
            if args.selective_logits:
                from training.loss import selective_causal_lm_loss

                loss, _ = selective_causal_lm_loss(model, batch)
            else:
                loss = model(**batch).loss
        scaler.scale(loss).backward()
        scaler.unscale_(optimizer)
        grads = [p.grad for _, p in lora_params if p.grad is not None]
        grad_norm = torch.norm(torch.stack([g.float().norm() for g in grads])).item()
        finite = all(torch.isfinite(g).all().item() for g in grads)
        nonzero = sum(bool(g.abs().sum() > 0) for g in grads)
        scaler.step(optimizer)
        scaler.update()
        optimizer.zero_grad(set_to_none=True)
        torch.cuda.synchronize()
        steps.append({"loss": round(loss.item(), 4), "loss_finite": math.isfinite(loss.item()),
                      "grad_norm": round(grad_norm, 4), "grads_finite": finite,
                      "tensors_with_grad": len(grads), "nonzero_grad_tensors": nonzero,
                      "seconds": round(time.time() - t, 2)})
    result["steps"] = steps
    result["peak_allocated_gib"] = gib(torch.cuda.max_memory_allocated())
    result["peak_reserved_gib"] = gib(torch.cuda.max_memory_reserved())
    result["gpu_total_gib"] = gib(torch.cuda.get_device_properties(0).total_memory)
    result["free_before_load_gib"] = gib(base_free)

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    tag = Path(settings.model_path).name
    out = REPORTS_DIR / f"qlora_memory_{tag}_{args.dtype}_bs{args.batch_size}_{args.upcast}{'_selective' if args.selective_logits else ''}.json"
    result["selective_logits"] = args.selective_logits
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "settings"}, indent=1))
    ok = all(s["loss_finite"] and s["grads_finite"] for s in steps) and result["all_trainable_are_lora"]
    print("HEALTHY" if ok else "PROBLEM")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
