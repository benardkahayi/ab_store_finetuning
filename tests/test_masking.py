"""Phase-4 gate: assistant-only loss masking must pass before any training.

Run:  .venv/bin/python -m pytest tests/test_masking.py -v
"""

import pytest

from training.config import MODEL_PATH, RAW_DATA_DIR
from training.format_dataset import (
    IGNORE_INDEX, IM_END, MaskingError, build_tokenized_dataset, describe, format_record, load_tokenizer,
    tokenize_conversation,
)
from training.kb import KnowledgeBase
from training.load_dataset import load_jsonl
from training.prompts import render_messages

pytestmark = pytest.mark.skipif(not MODEL_PATH.exists(), reason="local model/tokenizer not found")

RECORDS = load_jsonl(RAW_DATA_DIR / "ab_store_conversations_v4.jsonl")
BY_ID = {r["id"]: r for r in RECORDS}


@pytest.fixture(scope="module")
def tok():
    return load_tokenizer()


@pytest.fixture(scope="module")
def kb():
    return KnowledgeBase()


def trained_spans(labels):
    """[(start, end)] of contiguous positions with label != -100."""
    spans, start = [], None
    for i, label in enumerate(labels + [IGNORE_INDEX]):
        if label != IGNORE_INDEX and start is None:
            start = i
        elif label == IGNORE_INDEX and start is not None:
            spans.append((start, i))
            start = None
    return spans


def expected_trained_turns(record):
    turns = [m["content"] for m in record["messages"] if m["role"] == "assistant"]
    return turns[-1:] if record.get("loss_turns") == "last" else turns


@pytest.mark.parametrize("record_id", sorted(BY_ID))
def test_every_example_trains_exactly_its_assistant_replies(record_id, tok, kb):
    record = BY_ID[record_id]
    out = format_record(record, tok, kb)
    ids, labels = out["input_ids"], out["labels"]
    assert len(ids) == len(labels)

    spans = trained_spans(labels)
    expected = expected_trained_turns(record)
    assert len(spans) == len(expected), describe(ids, labels, tok)

    newline = tok.encode("\n", add_special_tokens=False)
    header = tok.encode("<|im_start|>assistant\n", add_special_tokens=False)
    for (start, end), content in zip(spans, expected):
        # trained tokens are exactly the reply + <|im_end|>, with labels == input_ids
        assert tok.decode(ids[start:end], skip_special_tokens=False) == content + IM_END
        assert labels[start:end] == ids[start:end]
        # the role header just before is masked
        assert ids[start - len(header):start] == header
        assert all(label == IGNORE_INDEX for label in labels[start - len(header):start])
        # the "\n" the template adds after <|im_end|> is masked
        assert ids[end:end + len(newline)] == newline and labels[end] == IGNORE_INDEX


@pytest.mark.parametrize("record_id", ["a08-en", "e03-sw", "l01"])
def test_system_context_and_customer_tokens_are_masked(record_id, tok, kb):
    record = BY_ID[record_id]
    messages = render_messages(record, kb)
    out = format_record(record, tok, kb)
    first_trained = trained_spans(out["labels"])[0][0]
    # everything before the first TRAINED reply is masked: system prompt, REFERENCE MATERIAL,
    # customer turns (and, with loss_turns="last", earlier assistant turns)
    assistant_idx = [i for i, m in enumerate(messages) if m["role"] == "assistant"]
    first = assistant_idx[-1] if record.get("loss_turns") == "last" else assistant_idx[0]
    prompt = tok.apply_chat_template(messages[:first], tokenize=True, add_generation_prompt=True, return_dict=True)["input_ids"]
    assert first_trained == len(prompt)
    assert all(label == IGNORE_INDEX for label in out["labels"][:first_trained])
    # no customer text is ever trained
    trained_text = "".join(tok.decode(out["input_ids"][s:e]) for s, e in trained_spans(out["labels"]))
    for m in messages:
        if m["role"] in ("user", "system") and len(m["content"]) > 15:
            assert m["content"] not in trained_text


def test_multi_turn_trains_all_three_replies(tok, kb):
    out = format_record(BY_ID["e03-en"], tok, kb)
    assert len(trained_spans(out["labels"])) == 3


def test_language_switch_trains_only_final_reply(tok, kb):
    record = BY_ID["l01"]
    assert record["loss_turns"] == "last"
    out = format_record(record, tok, kb)
    spans = trained_spans(out["labels"])
    assert len(spans) == 1
    assert tok.decode(out["input_ids"][spans[0][0]:spans[0][1]]).startswith("Sawa kabisa")


def test_trained_reply_ends_with_generation_stop_token(tok, kb):
    im_end = tok.convert_tokens_to_ids(IM_END)
    assert im_end == tok.eos_token_id
    out = format_record(BY_ID["a01-sw"], tok, kb)
    last = trained_spans(out["labels"])[-1]
    assert out["labels"][last[1] - 1] == im_end
    assert tok.pad_token_id != tok.eos_token_id  # padding mask cannot erase EOS


def test_rejects_control_tokens_in_content(tok):
    messages = [{"role": "system", "content": "s"}, {"role": "user", "content": "hi"},
                {"role": "assistant", "content": f"ok{IM_END}"}]
    with pytest.raises(MaskingError):
        tokenize_conversation(messages, tok)


def test_rejects_conversation_without_assistant(tok):
    with pytest.raises(MaskingError):
        tokenize_conversation([{"role": "system", "content": "s"}, {"role": "user", "content": "hi"}], tok)


def test_never_truncates_silently(tok, kb):
    with pytest.raises(MaskingError):
        format_record(BY_ID["e03-sw"], tok, kb, max_length=200)


# ------------------------------------------------------- through TRL itself


@pytest.fixture(scope="module")
def tiny_trainer(tok, tmp_path_factory, kb):
    """A tiny random Qwen3 on CPU + the real SFTTrainer dataset preparation and collator."""
    import torch
    from transformers import Qwen3Config, Qwen3ForCausalLM
    from trl import SFTConfig, SFTTrainer

    torch.manual_seed(0)
    config = Qwen3Config(vocab_size=151936, hidden_size=32, intermediate_size=64, num_hidden_layers=1,
                         num_attention_heads=2, num_key_value_heads=1, head_dim=16, tie_word_embeddings=True)
    model = Qwen3ForCausalLM(config)
    records = [BY_ID[i] for i in ("a08-en", "e03-sw", "l01", "d05-en")]
    dataset = build_tokenized_dataset(records, tok, kb)
    args = SFTConfig(output_dir=str(tmp_path_factory.mktemp("sft")), max_length=2048, per_device_train_batch_size=4,
                     report_to=[], use_cpu=True, dataloader_drop_last=False)
    trainer = SFTTrainer(model=model, args=args, train_dataset=dataset, processing_class=tok)
    return trainer, dataset


def test_sft_trainer_keeps_our_labels(tiny_trainer):
    trainer, ours = tiny_trainer
    prepared = trainer.train_dataset
    assert set(prepared.column_names) >= {"input_ids", "labels"}
    key = lambda row: tuple(row["input_ids"])  # noqa: E731  (order may be shuffled)
    assert sorted(([*r["input_ids"]], [*r["labels"]]) for r in prepared) == sorted(
        ([*r["input_ids"]], [*r["labels"]]) for r in ours)
    assert len({key(r) for r in prepared}) == len(ours)


def test_collated_batch_and_loss_use_only_assistant_tokens(tiny_trainer, tok):
    import torch
    import torch.nn.functional as F

    trainer, ours = tiny_trainer
    batch = next(iter(trainer.get_train_dataloader()))
    labels, mask = batch["labels"], batch["attention_mask"]

    # padding: labels -100 and attention 0 beyond each sequence; real rows unchanged
    by_ids = {tuple(r["input_ids"]): r["labels"] for r in ours}
    for row in range(labels.size(0)):
        n = int(mask[row].sum())
        ids = batch["input_ids"][row, :n].tolist()
        assert by_ids[tuple(ids)] == labels[row, :n].tolist()
        assert (labels[row, n:] == IGNORE_INDEX).all()
        assert (batch["input_ids"][row, n:] == tok.pad_token_id).all()

    # the model's loss equals cross-entropy over assistant tokens only
    model = trainer.model.eval()
    with torch.no_grad():
        out = model(input_ids=batch["input_ids"], attention_mask=mask, labels=labels)
        logits = out.logits[:, :-1].float()
        targets = labels[:, 1:]
        keep = targets != IGNORE_INDEX
        manual = F.cross_entropy(logits[keep], targets[keep])
    assert torch.allclose(out.loss, manual, atol=1e-4), (out.loss, manual)
    assert keep.sum() < mask.sum() * 0.5  # most tokens (system/context/customer) are excluded


def test_selective_logits_loss_equals_full_loss(tiny_trainer, tok):
    """training/loss.py must give the same loss AND gradients as the standard loss."""
    import torch

    from training.loss import selective_causal_lm_loss

    trainer, ours = tiny_trainer
    model = trainer.model.train()
    row = ours[1]  # multi-turn example (3 trained replies)
    batch = {"input_ids": torch.tensor([row["input_ids"]]), "attention_mask": torch.ones(1, len(row["input_ids"]), dtype=torch.long),
             "labels": torch.tensor([row["labels"]])}

    model.zero_grad()
    full = model(**batch).loss
    full.backward()
    full_grads = {n: p.grad.clone() for n, p in model.named_parameters() if p.grad is not None}

    model.zero_grad()
    selective, outputs = selective_causal_lm_loss(model, batch)
    selective.backward()
    assert outputs.logits.shape[1] == sum(label != IGNORE_INDEX for label in row["labels"])  # only trained rows
    assert torch.allclose(full, selective, atol=1e-5), (full, selective)
    for name, grad in full_grads.items():
        assert torch.allclose(grad, dict(model.named_parameters())[name].grad, atol=1e-5, rtol=1e-4), name

    # gradient accumulation: dividing by num_items_in_batch instead of the local count
    n = sum(label != IGNORE_INDEX for label in row["labels"])
    scaled, _ = selective_causal_lm_loss(model, batch, num_items_in_batch=torch.tensor(2 * n))
    assert torch.allclose(scaled, selective / 2, atol=1e-6)
