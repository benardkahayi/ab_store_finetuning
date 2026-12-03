import json

import pytest

from training.config import BENCHMARK_PATH, EVAL_DATA_DIR
from training.evaluate import build_items, passes, score
from training.kb import KnowledgeBase

CACHE = EVAL_DATA_DIR / "retrieval_cache.json"
pytestmark = pytest.mark.skipif(not CACHE.exists(), reason="run evaluation/app_retrieval.py first")


@pytest.fixture(scope="module")
def items():
    return {i["id"]: i for i in build_items(KnowledgeBase(), json.loads(CACHE.read_text()))}


def row(item, reply, rag=True, context=""):
    r = score(item, reply, True, context, rag)
    return {**r, "set": item["set"], "answerable": item["answerable"], "expect_escalation": item["expect_escalation"]}


def test_items_cover_benchmark_and_heldout(items):
    benchmark = json.loads(BENCHMARK_PATH.read_text())
    assert sum(i["set"] == "benchmark" for i in items.values()) == len(benchmark)
    assert all(len(i["retrieved"]) == 3 for i in items.values())


def test_fact_alternatives(items):
    # SW026 expects "M-Pesa Lipa Namba|Lipa Namba ya M-Pesa": either wording counts.
    assert row(items["SW026"], "Malipo yanafanyika kupitia Lipa Namba ya M-Pesa ya kampuni.")["fact_coverage"] == 1.0
    assert row(items["SW026"], "Pay to the M-Pesa Lipa Namba.")["fact_coverage"] == 1.0
    assert row(items["SW026"], "Malipo yanafanyika kwa benki.")["fact_coverage"] == 0.0


def test_dash_variants_match_expected_facts(items):
    assert row(items["SW008"], "Muda wa makadirio ni siku 3–5.")["fact_coverage"] == 1.0


def test_memorisation_item_only_forbidden_without_context(items):
    assert row(items["h09-en"], "It is USD 13 per kg.", rag=False)["forbidden_violations"]
    assert not row(items["h09-en"], "It is USD 13 per kg.", rag=True, context="USD 13")["forbidden_violations"]


def test_unanswerable_needs_confirmation(items):
    # EN016 (quality inspection) is unanswerable in the 56-question benchmark merged
    # on 2026-12-03; EN018 became the refunds/replacements question.
    assert passes(row(items["EN016"], "Quality inspection is not confirmed; please ask the AB Store team."))
    assert not passes(row(items["EN016"], "Yes, AB Store inspects every product before shipping."))


def test_escalation_expected(items):
    assert passes(row(items["h05-en"], "I can't confirm payment terms here. Please use the human support option."))
    assert not passes(row(items["h05-en"], "I can't confirm payment terms here."))


def test_ungrounded_number_fails(items):
    r = row(items["EN007"], "Air shipping costs USD 9 per kilogram.", context="USD 13 per kilogram")
    assert r["ungrounded_numbers"] == ["9"] and not passes(r)


def test_confirmation_and_escalation_wording_variants(items):
    assert row(items["EN020"], "The amount for extra charges isn't confirmed; the team will confirm it.")["confirms"]
    for phrase in ("tumia chaguo la usaidizi wa mhudumu", "tumia chaguo la msaada na mhudumu", "chaguo la msaada wa mhudumu"):
        assert row(items["h05-sw"], f"Tafadhali {phrase}.")["escalates"], phrase
    assert not row(items["h05-sw"], "Tafadhali iulize timu ya AB Store.")["escalates"]


def test_more_wording_variants(items):
    assert row(items["EN020"], "Charges may apply and the amount must be confirmed by AB Store.")["confirms"]
    assert row(items["h01-en"], "What are the sandals like - size, colour, brand if there was one?")["ungrounded_numbers"] == []
