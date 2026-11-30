from training.build_dataset import split_by_pair
from training.config import RAW_DATA_DIR
from training.kb import KnowledgeBase
from training.load_dataset import load_jsonl
from training.prompts import NO_CONTEXT, ordered_refs, render_messages
from training.validate_dataset import check_split

V4 = RAW_DATA_DIR / "ab_store_conversations_v4.jsonl"


def test_split_keeps_pairs_and_covers_multi_turn():
    records = load_jsonl(V4)
    train, validation = split_by_pair(records, 0.15)
    assert len(train) + len(validation) == len(records)
    assert not check_split(train, validation)
    assert {r["pair_id"] for r in train}.isdisjoint({r["pair_id"] for r in validation})
    assert any(sum(m["role"] == "assistant" for m in r["messages"]) > 1 for r in validation)


def test_split_is_deterministic():
    records = load_jsonl(V4)
    assert split_by_pair(records, 0.15)[1] == split_by_pair(records, 0.15)[1]


def test_render_messages():
    kb = KnowledgeBase()
    record = next(r for r in load_jsonl(V4) if r["context_refs"])
    messages = render_messages(record, kb)
    assert messages[0]["role"] == "system" and messages[1:] == record["messages"]
    system = messages[0]["content"]
    assert f"Response language: {record['language']}" in system
    for ref in record["context_refs"]:
        assert kb.resolve(ref)[0].content in system
    assert ordered_refs(record) == ordered_refs(record)


def test_render_without_context():
    record = {"id": "x", "language": "sw", "context_refs": [], "messages": [{"role": "user", "content": "Habari"}]}
    assert render_messages(record, KnowledgeBase())[0]["content"].endswith(NO_CONTEXT)
