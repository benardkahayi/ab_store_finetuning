"""Generate replies and score customer-support behaviour.

Shared by the per-epoch training callback (Phase 7) and the evaluator
(Phase 8), so both measure the same things:

    stopped          reply ended with <|im_end|> (no runaway generation)
    language_match   detected reply language == requested language
    ungrounded       numbers in the reply that appear neither in the retrieved
                     context nor in the conversation (likely invented or
                     memorized facts, or self-computed quotations)
    escalates        reply points to the human support option
"""

import torch

from training.format_dataset import IM_END
from training.kb import KnowledgeBase
from training.language import detect_language
from training.prompts import ordered_refs, render_messages
from training.validate_dataset import numbers_in

# Qwen3 model card: no greedy decoding. Fixed seed per item for repeatability.
SAMPLING = {"do_sample": True, "temperature": 0.7, "top_p": 0.8, "top_k": 20}
ESCALATION_PHRASES = ("human support", "msaada wa mhudumu")


def prompt_for_last_reply(record: dict) -> dict:
    """Copy of the record without its final assistant turn (the model writes it)."""
    messages = record["messages"]
    if messages[-1]["role"] == "assistant":
        messages = messages[:-1]
    return {**record, "messages": messages}


def stop_token_ids(model, tokenizer) -> list[int]:
    """End-of-turn ids for any chat model: Qwen <|im_end|>, Gemma <end_of_turn>, ..."""
    ids = model.generation_config.eos_token_id
    ids = [ids] if isinstance(ids, int) else list(ids or [])
    for token in (IM_END, "<end_of_turn>"):
        token_id = tokenizer.convert_tokens_to_ids(token)
        if isinstance(token_id, int) and token_id != tokenizer.unk_token_id and token in tokenizer.get_vocab():
            ids.append(token_id)
    if tokenizer.eos_token_id is not None:
        ids.append(tokenizer.eos_token_id)
    return sorted(set(ids))


@torch.no_grad()
def generate_reply(model, tokenizer, messages: list[dict], seed: int = 0, max_new_tokens: int = 256,
                   autocast=None, sampling: dict | None = None) -> dict:
    stops = stop_token_ids(model, tokenizer)
    ids = tokenizer.apply_chat_template(messages, add_generation_prompt=True, tokenize=True,
                                        return_dict=True, return_tensors="pt").to(model.device)
    torch.manual_seed(seed)
    ctx = autocast if autocast is not None else torch.autocast("cuda", dtype=torch.bfloat16)
    pad = tokenizer.pad_token_id if tokenizer.pad_token_id is not None else stops[0]
    with ctx:
        out = model.generate(**ids, max_new_tokens=max_new_tokens, use_cache=True,
                             eos_token_id=stops, pad_token_id=pad, **(sampling or SAMPLING))
    new = out[0, ids["input_ids"].shape[1]:].tolist()
    return {"text": tokenizer.decode(new, skip_special_tokens=True).strip(),
            "new_tokens": len(new), "stopped": bool(new) and new[-1] in stops}


def score_reply(record: dict, reply: str, stopped: bool, kb: KnowledgeBase) -> dict:
    context = kb.render_context(ordered_refs(record))
    conversation = " ".join(m["content"] for m in record["messages"])
    allowed = numbers_in(context) | numbers_in(conversation)
    ungrounded = sorted(numbers_in(reply) - allowed)
    detected = detect_language(reply)
    return {
        "stopped": stopped,
        "language_match": detected == record["language"],
        "detected_language": detected,
        "ungrounded_numbers": [f"{n:g}" for n in ungrounded],
        "escalates": any(p in reply.lower() for p in ESCALATION_PHRASES),
    }


def run_probes(model, tokenizer, kb: KnowledgeBase, records: list[dict], autocast=None,
               sampling: dict | None = None) -> dict:
    """Reply to the final customer turn of each record; aggregate the scores."""
    rows = []
    for i, record in enumerate(records):
        prompt = prompt_for_last_reply(record)
        out = generate_reply(model, tokenizer, render_messages(prompt, kb), seed=i, autocast=autocast, sampling=sampling)
        rows.append({"id": record.get("id"), "language": record["language"], "reply": out["text"],
                     "new_tokens": out["new_tokens"], **score_reply(prompt, out["text"], out["stopped"], kb)})
    n = len(rows) or 1
    summary = {
        "n": len(rows),
        "stop_rate": round(sum(r["stopped"] for r in rows) / n, 3),
        "language_match_rate": round(sum(r["language_match"] for r in rows) / n, 3),
        "ungrounded_reply_rate": round(sum(bool(r["ungrounded_numbers"]) for r in rows) / n, 3),
        "mean_new_tokens": round(sum(r["new_tokens"] for r in rows) / n, 1),
    }
    return {"summary": summary, "rows": rows}
