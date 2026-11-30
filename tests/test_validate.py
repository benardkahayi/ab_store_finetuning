from training.kb import KnowledgeBase
from training.language import detect_language
from training.validate_dataset import check_split, validate

KB = KnowledgeBase()
SEA = "shipping_rates.md#2. Sea Shipping"
NO_HELD_OUT = {"benchmark": ["Does AB Store offer product warranties or refunds?"]}


def example(answer, question="What is the sea rate?", language="en", category="shipping", refs=(SEA,), **extra):
    return {"id": extra.pop("id", "x1"), "language": language, "category": category, "context_refs": list(refs),
            "messages": [{"role": "user", "content": question}, {"role": "assistant", "content": answer}], **extra}


def checks(records):
    return {(i.severity, i.check) for i in validate(records, KB, NO_HELD_OUT)}


def test_language_detection():
    assert detect_language("Please share the product link and the quantity you need.") == "en"
    assert detect_language("Tafadhali tuma link ya bidhaa na idadi unayohitaji.") == "sw"
    assert detect_language("Sawa") == "unknown"


def test_clean_grounded_example_passes():
    assert checks([example("Sea shipping is USD 490 per CBM, with an estimated 35–40 days.")]) == set()


def test_number_not_in_context_is_error():
    assert ("ERROR", "ungrounded_number") in checks([example("Sea shipping is USD 450 per CBM.")])


def test_memorized_fact_without_context_is_warning():
    assert ("WARNING", "memorized_fact") in checks([example("Sea shipping is USD 490 per CBM.", refs=())])


def test_invented_number_without_context_is_error():
    assert ("ERROR", "invented_number") in checks([example("The late fee is USD 25 per day.", refs=())])


def test_calculation_is_flagged():
    rec = example("10 CBM would be about USD 4900 at the documented rate.", question="What about 10 CBM by sea?")
    assert ("WARNING", "computed_value") in checks([rec])


def test_numbers_from_user_are_allowed():
    rec = example("Understood, 40 pieces. Please share the product link.", question="Make it 40 pieces.", category="clarification", refs=())
    assert checks([rec]) == set()


def test_wrong_response_language_is_error():
    assert ("ERROR", "language") in checks([example("Please share the product link and the quantity you need.", language="sw", refs=())])


def test_policy_term_outside_kb_is_warning():
    assert ("WARNING", "policy_term") in checks([example("The quotation includes AB Store's profit.", refs=())])


def test_guarantee_is_forbidden():
    assert ("ERROR", "forbidden_claim") in checks([example("We guarantee delivery in 3 days.", refs=())])


def test_negated_guarantee_is_allowed():
    assert ("ERROR", "forbidden_claim") not in checks([example("It is an estimate, not a guaranteed delivery date.", refs=())])


def test_schema_errors():
    bad = {"id": "b", "language": "en", "category": "shipping", "messages": [{"role": "assistant", "content": "Hi"}]}
    assert ("ERROR", "schema") in checks([bad])


def test_unknown_context_ref():
    assert ("ERROR", "context_refs") in checks([example("Hello there, how can we help you?", refs=("missing.md#X",))])


def test_benchmark_paraphrase_is_leak():
    rec = example("That needs confirmation from the AB Store team.", question="Does AB Store offer warranties or refunds?", refs=())
    assert ("ERROR", "benchmark_leak") in checks([rec])


def test_duplicates_and_ids():
    rec = example("Sea shipping is USD 490 per CBM.")
    found = checks([rec, dict(rec)])
    assert ("ERROR", "duplicate") in found and ("ERROR", "duplicate_id") in found


def test_split_keeps_pairs_together():
    a = example("x", pair_id="p1", id="a")
    b = example("y", question="Bei ya bahari ni kiasi gani?", language="sw", pair_id="p1", id="b")
    assert any(i.check == "split_leak" for i in check_split([a], [b]))


def test_number_idioms_are_not_numbers():
    from training.validate_dataset import numbers_in
    assert numbers_in("Tafadhali iulize timu ya AB Store moja kwa moja.") == set()
    assert numbers_in("Ni bidhaa moja tu.") == {1.0}
    assert numbers_in("You have seven days.") == {7.0}
