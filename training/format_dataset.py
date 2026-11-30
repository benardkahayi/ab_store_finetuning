"""Turn v4 conversations into input_ids + labels with assistant-only loss.

Why not TRL's assistant_only_loss=True: it needs {% generation %} markers in
the chat template, and the stock Qwen3-4B-Instruct-2507 template has none.
Instead we tokenize with the STOCK template (the one used at inference) and
find each assistant span by prefix lengths:

    start = len(tokens(messages[:i], add_generation_prompt=True))
            -> everything up to and including "<|im_start|>assistant\\n"
    end   = position of the turn's "<|im_end|>" + 1

labels[start:end] = input_ids[start:end]; every other position is -100.
So the model learns the reply text and the <|im_end|> that stops generation,
but not the system prompt, the context, customer turns, role headers, or the
"\\n" the template puts after <|im_end|>.

Every span is checked: the prefix property must hold and the span must decode
to exactly content + "<|im_end|>". Any mismatch raises instead of silently
training on the wrong tokens. SFTTrainer keeps a provided "labels" column
unchanged (verified in tests/test_masking.py).

Inspect one example:
    .venv/bin/python -m training.format_dataset --show e03-sw
"""

import argparse
import sys
from collections.abc import Sequence

from training.config import MODEL_PATH, PROCESSED_DATA_DIR
from training.kb import KnowledgeBase
from training.load_dataset import load_jsonl
from training.prompts import render_messages

IGNORE_INDEX = -100
IM_START, IM_END = "<|im_start|>", "<|im_end|>"
DEFAULT_MAX_LENGTH = 2048


END_OF_TURN_TOKENS = (IM_END, "<end_of_turn>")  # Qwen, Gemma


class MaskingError(ValueError):
    pass


def end_of_turn(tokenizer) -> str:
    """The token that closes an assistant turn in this model's chat template."""
    vocab = tokenizer.get_vocab()
    for token in END_OF_TURN_TOKENS:
        if token in vocab:
            return token
    raise MaskingError(f"no known end-of-turn token in tokenizer (tried {END_OF_TURN_TOKENS})")


def load_tokenizer(path=MODEL_PATH):
    from transformers import AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(str(path))
    if "{% generation %}" in (tokenizer.chat_template or "") or "{%- generation %}" in (tokenizer.chat_template or ""):
        raise MaskingError("Expected the stock Qwen chat template (no generation markers)")
    return tokenizer


def _ids(tokenizer, messages: Sequence[dict], add_generation_prompt: bool) -> list[int]:
    # transformers 5 returns a BatchEncoding for tokenize=True; take input_ids explicitly.
    return list(tokenizer.apply_chat_template(
        list(messages), tokenize=True, add_generation_prompt=add_generation_prompt, return_dict=True,
    )["input_ids"])


def tokenize_conversation(messages: list[dict], tokenizer, loss_turns: str = "all") -> dict:
    """messages include the system message. Returns {"input_ids", "labels"}."""
    end_token = end_of_turn(tokenizer)
    for message in messages:
        if any(t in message["content"] for t in (IM_START, IM_END, "<start_of_turn>", "<end_of_turn>")):
            raise MaskingError("message content must not contain chat control tokens")
    if loss_turns not in ("all", "last"):
        raise MaskingError(f"loss_turns must be 'all' or 'last', got {loss_turns!r}")

    im_end_id = tokenizer.convert_tokens_to_ids(end_token)
    input_ids = _ids(tokenizer, messages, add_generation_prompt=False)
    labels = [IGNORE_INDEX] * len(input_ids)

    assistant_turns = [i for i, m in enumerate(messages) if m["role"] == "assistant"]
    if not assistant_turns:
        raise MaskingError("conversation has no assistant turn")
    if loss_turns == "last":
        assistant_turns = assistant_turns[-1:]

    for i in assistant_turns:
        prompt = _ids(tokenizer, messages[:i], add_generation_prompt=True)
        through_turn = _ids(tokenizer, messages[: i + 1], add_generation_prompt=False)
        if input_ids[: len(prompt)] != prompt or input_ids[: len(through_turn)] != through_turn:
            raise MaskingError(f"turn {i}: chat template is not prefix-stable; masking would be misaligned")
        start, stop = len(prompt), len(through_turn)
        span = input_ids[start:stop]
        if im_end_id not in span:
            raise MaskingError(f"turn {i}: assistant span has no {end_token}")
        end = start + span.index(im_end_id) + 1  # include the end-of-turn token, exclude the trailing "\n"
        decoded = tokenizer.decode(input_ids[start:end], skip_special_tokens=False)
        if decoded != messages[i]["content"] + end_token:
            raise MaskingError(f"turn {i}: span decodes to {decoded!r}, expected the assistant content + {end_token}")
        labels[start:end] = input_ids[start:end]

    return {"input_ids": input_ids, "labels": labels}


def format_record(record: dict, tokenizer, kb: KnowledgeBase, max_length: int = DEFAULT_MAX_LENGTH) -> dict:
    out = tokenize_conversation(render_messages(record, kb), tokenizer, record.get("loss_turns", "all"))
    if len(out["input_ids"]) > max_length:
        # Never truncate silently: a cut example could lose its answer or its context.
        raise MaskingError(f"{record.get('id')}: {len(out['input_ids'])} tokens > max_length {max_length}")
    return out


def build_tokenized_dataset(records: list[dict], tokenizer, kb: KnowledgeBase | None = None,
                            max_length: int = DEFAULT_MAX_LENGTH):
    """datasets.Dataset with only input_ids and labels (what SFTTrainer consumes)."""
    from datasets import Dataset

    kb = kb or KnowledgeBase()
    rows = [format_record(r, tokenizer, kb, max_length) for r in records]
    return Dataset.from_list(rows)


def describe(input_ids: list[int], labels: list[int], tokenizer) -> str:
    """Masked text plain, trained text wrapped in [[ ]]."""
    parts, current, trained = [], [], None
    for token, label in zip(input_ids, labels):
        is_trained = label != IGNORE_INDEX
        if trained is not None and is_trained != trained:
            text = tokenizer.decode(current, skip_special_tokens=False)
            parts.append(f"[[{text}]]" if trained else text)
            current = []
        current.append(token)
        trained = is_trained
    if current:
        text = tokenizer.decode(current, skip_special_tokens=False)
        parts.append(f"[[{text}]]" if trained else text)
    return "".join(parts)


def stats(rows: list[dict]) -> dict:
    total = sum(len(r["input_ids"]) for r in rows)
    trained = sum(sum(label != IGNORE_INDEX for label in r["labels"]) for r in rows)
    return {"examples": len(rows), "tokens": total, "trained_tokens": trained,
            "trained_share": round(trained / total, 3) if total else 0.0,
            "max_length": max((len(r["input_ids"]) for r in rows), default=0)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data", default=str(PROCESSED_DATA_DIR / "train_v2.jsonl"))
    parser.add_argument("--show", help="record id to print with trained tokens in [[ ]]")
    parser.add_argument("--max-length", type=int, default=DEFAULT_MAX_LENGTH)
    args = parser.parse_args(argv)

    tokenizer, kb = load_tokenizer(), KnowledgeBase()
    records = load_jsonl(args.data)
    if args.show:
        record = next((r for r in records if r.get("id") == args.show), None)
        if record is None:
            print(f"No record {args.show!r} in {args.data}")
            return 1
        out = format_record(record, tokenizer, kb, args.max_length)
        print(describe(out["input_ids"], out["labels"], tokenizer))
        return 0
    rows = [format_record(r, tokenizer, kb, args.max_length) for r in records]
    print(stats(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
