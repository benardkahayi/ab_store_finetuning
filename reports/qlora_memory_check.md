# QLoRA configuration check (Phase 5)

Measured 2026-11-27 on an RTX 3060 (11.63 GiB usable, about 10.7 GiB free while the desktop and the notebook kernel are running),
with PyTorch 2.11.0+cu128, transformers 5.24.1, peft 0.22.0, bitsandbytes 0.50.2.
Command: `python -m training.check_memory --dtype <dtype> --batch-size <n>`. Raw results are in `qlora_memory_*.json`.

Each check runs on the longest training sequence (1,439 tokens). It does a forward/backward pass, an AdamW step, then a second forward/backward pass, so the
peak includes optimizer state, i.e. a real training step.

## Configuration

| Setting | Value |
|---|---|
| Quantization | 4-bit NF4, double quantization |
| Compute dtype | **bfloat16** (see below) |
| k-bit prep | `peft.prepare_model_for_kbit_training`, non-reentrant gradient checkpointing |
| LoRA | r=16, alpha=32, dropout=0.05, bias=none |
| Target modules | q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj (all 36 layers) |
| Trainable parameters | 33,030,144 of 4.06 B (0.81 %), all LoRA, all fp32 |
| Attention | SDPA |

## Results

| Run | Peak allocated | Peak reserved | Step 1 loss | Step 2 loss | Grad norm | Finite | s/step |
|---|---|---|---|---|---|---|---|
| bf16, batch 1 | 7.40 GiB | 8.25 GiB | 2.626 | 1.636 | 7.55 → 3.68 | yes | 3.1–3.7 |
| fp16, batch 1 | 7.40 GiB | 8.25 GiB | 2.619 | 1.606 | 7.17 → 3.54 | yes | 3.1–3.5 |
| bf16, batch 2 | **OOM** (needed +1.63 GiB in backward) | | | | | | |

Memory after loading the 4-bit model is 2.49 GiB. After k-bit prep plus LoRA it is 3.34 GiB; prep upcasts the tied 151,936 × 2,560 embedding and the norms to fp32.

After step 1, only 252 of 504 LoRA tensors have non-zero gradients. This is expected: LoRA initialises B to zero, so A receives no gradient until B moves. After step 2, all 504 do.

## Decisions

1. **Use bfloat16, not float16.** Memory, speed and loss are the same for both on this GPU, so the choice comes down to numerical safety:
   - The checkpoint is stored in bf16 (`torch_dtype: bfloat16`).
   - bf16 has fp32's exponent range, so activations cannot overflow.
   - bf16 needs no GradScaler.
   - fp16 stays available with `QuantSettings.compute_dtype = "float16"` if it is ever needed.
2. **Use batch size 1 with gradient accumulation.** The memory ceiling comes from the logits, not the model: 1,439 × 151,936 × 4 bytes is about 0.87 GB per sequence in fp32, and backward needs a second copy. Batch 2 at the longest length does not fit. Batch 1 with accumulation gives the same effective batch at a 7.4 GiB peak, leaving about 3 GiB of headroom.
3. **Set `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`** for training. It reduces fragmentation between sequences of different lengths.
4. **Expected speed:** about 3.3 s per 1,400-token step. The 76 training examples, with a median of about 1,100 tokens, take roughly 3–4 minutes per epoch.

## Gemma 3 12B (measured 2026-11-30)

Measured after the model comparison (`reports/model_comparison.md`) showed Gemma 3 12B has by far the best Kiswahili.
Command: `python -m training.check_memory --model-path models/gemma-3-12b-it --upcast norms --selective-logits`.

| | Value |
|---|---|
| Loading | text-only `Gemma3ForCausalLM` with key mapping `language_model.model.* -> model.*` (0 missing weights; logits identical to the full multimodal model) |
| fp32 upcast | norms only (`upcast_to_fp32="norms"`); an fp32 embedding would add about 4 GB |
| Loss | logits computed only at trained positions (`training/loss.py`); identical loss and gradients to the standard loss |
| After 4-bit load / after prep | 7.05 / 7.29 GiB |
| Trainable | 65,470,464 (0.55 %), all LoRA, fp32 |
| Peak (forward, backward, AdamW step, forward, backward; 1,376 tokens) | **9.12 GiB allocated, 9.52 GiB reserved** of 11.63 |
| Loss step 1 → 2 | 2.762 → 1.281, gradients finite |
| Time | about 7 s per 1,400-token sequence |

Without selective logits, the same run runs out of memory in the cross-entropy, which needs 1.35 GiB more.
