"""Assistant-only loss that computes logits ONLY at trained positions.

Standard causal-LM loss materialises logits for every position:
    sequence_length x vocab  (1,387 x 262,208 x 4 bytes = 1.45 GB for Gemma 3)
but with assistant-only masking ~94 % of those rows are ignored (-100).
Passing the trained positions as `logits_to_keep` makes the LM head run on
~70 rows instead, which is what lets Gemma 3 12B train on a 12 GB GPU.

The result is the same loss as transformers' ForCausalLMLoss (verified in
tests/test_masking.py): positions i whose NEXT label is not -100 predict
labels[i + 1]; the sum is divided by num_items_in_batch when the Trainer
provides it (gradient accumulation), otherwise by the number of tokens.
"""

import torch
import torch.nn.functional as F

IGNORE_INDEX = -100


def selective_causal_lm_loss(model, inputs: dict, num_items_in_batch=None):
    labels = inputs["labels"]
    if labels.size(0) != 1:
        raise ValueError("selective logits support batch size 1 (use gradient accumulation)")
    positions = (labels[0, 1:] != IGNORE_INDEX).nonzero().squeeze(-1)
    if positions.numel() == 0:
        raise ValueError("example has no trained tokens")
    outputs = model(input_ids=inputs["input_ids"], attention_mask=inputs.get("attention_mask"),
                    logits_to_keep=positions)
    logits = outputs.logits[0].float()  # [n_trained, vocab]
    targets = labels[0, positions + 1]
    loss = F.cross_entropy(logits, targets, reduction="sum")
    denominator = num_items_in_batch if num_items_in_batch is not None else targets.numel()
    if torch.is_tensor(denominator):
        denominator = denominator.to(loss.device)
    return loss / denominator, outputs
