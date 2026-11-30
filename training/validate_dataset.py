"""Validate conversation datasets before they are used for training.

Severity:
    ERROR    the example must be fixed or removed before training
    WARNING  needs a human decision (listed in the audit report)

Usage:
    python -m training.validate_dataset dataset/raw/ab_store_conversations_v3.jsonl \
        --report reports/dataset_audit_v3.md
    python -m training.validate_dataset --train train.jsonl --validation val.jsonl

Exit code is 1 when any ERROR is found, so it can gate the build script.
"""

import argparse
import difflib
import json
import re
import sys
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path

from training.config import CATEGORIES, CATEGORY_ALIASES, EVAL_DATA_DIR, LANGUAGES
from training.kb import KnowledgeBase
from training.language import detect_language
from training.load_dataset import load_benchmark, load_jsonl

LEAK_ERROR_RATIO = 0.80
LEAK_WARNING_RATIO = 0.65
NEAR_DUPLICATE_RATIO = 0.90

# Words that signal a business claim. If the KB never mentions the topic, an
# assistant answer using it is either a refusal (fine) or an invented policy
# (not fine) — a human must decide, so these are warnings.
POLICY_TERMS = {
    "profit": r"\bprofit\b|\bfaida\b",
    "commission/service fee": r"\bcommission\b|\bservice fee\b|\bkamisheni\b|\bada ya huduma\b",
    "deposit/advance payment": r"\bdeposit\b|\badvance payment\b|\bmalipo ya awali\b",
    "mobile money": r"\bmobile money\b|\bm-?pesa\b|\btigo ?pesa\b|\bairtel money\b|\bmalipo kwa simu\b",
    "bank transfer": r"\bbank transfer\b|\bbenki\b",
    "warranty/refund": r"\bwarrant(y|ies)\b|\brefund|\bdhamana\b|\bmarejesho\b",
    "insurance": r"\binsurance\b|\bbima\b",
    "tracking": r"\btracking\b|\bkufuatilia\b",
    "discount": r"\bdiscount\b|\bpunguzo\b",
    "inspection": r"\binspect|\bukaguzi\b",
}

# Affirmative promises the KB explicitly forbids.
FORBIDDEN_PATTERNS = {
    "guaranteed delivery": r"\b(we|i) (can )?guarantee\b(?! that)|\bguaranteed (delivery|arrival|date)\b",
    "home delivery promise": r"\bwe (will|can) deliver (it )?to your (home|house|address)\b",
}

_NEGATION = re.compile(r"\b(not|no|never|cannot|can't|won't|don't|unable)\b")
_NUMBER = re.compile(r"(?<![\w.])\d+(?:[.,]\d+)?(?![\w])")
_NUMBER_WORDS = {
    "en": {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "ten": 10},
    "sw": {"moja": 1, "mbili": 2, "tatu": 3, "nne": 4, "tano": 5, "sita": 6, "saba": 7, "kumi": 10},
}


@dataclass
class Issue:
    severity: str
    example: str
    check: str
    message: str


def normalize(text: str) -> str:
    return " ".join(re.sub(r"[^\w\s]", " ", text.lower()).split())


def similarity(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, normalize(a), normalize(b)).ratio()


# Idioms that contain number words but are not quantities.
_NUMBER_IDIOMS = re.compile(r"\bmoja kwa moja\b|\bone of\b|\bno one\b|\bsomeone\b|\banyone\b", re.IGNORECASE)


def numbers_in(text: str) -> set[float]:
    found = {float(n.replace(",", "")) for n in _NUMBER.findall(text)}
    words = set(normalize(_NUMBER_IDIOMS.sub(" ", text)).split())
    for table in _NUMBER_WORDS.values():
        found |= {float(v) for w, v in table.items() if w in words}
    return found


def example_id(record: dict, index: int) -> str:
    return str(record.get("id") or f"#{index}")


def conversation_turns(record: dict) -> list[dict]:
    """Messages without a leading system prompt (v3 stores it, v4 does not)."""
    messages = record.get("messages") or []
    if messages and isinstance(messages[0], dict) and messages[0].get("role") == "system":
        return messages[1:]
    return messages


# ---------------------------------------------------------------- per example


def check_schema(record: dict, eid: str) -> list[Issue]:
    issues = []
    messages = record.get("messages")
    if not isinstance(messages, list) or not messages:
        return [Issue("ERROR", eid, "schema", "messages must be a non-empty list")]
    for i, message in enumerate(messages):
        if not isinstance(message, dict) or not isinstance(message.get("content"), str) or not message["content"].strip():
            issues.append(Issue("ERROR", eid, "schema", f"message {i} has empty or missing content"))
    if issues:
        return issues
    turns = conversation_turns(record)
    roles = [m["role"] for m in turns]
    if "system" in roles:
        issues.append(Issue("ERROR", eid, "schema", "system message allowed only as the first message"))
    expected = ["user", "assistant"] * (len(roles) // 2 + 1)
    if not roles or roles != expected[: len(roles)] or roles[-1] != "assistant":
        issues.append(Issue("ERROR", eid, "schema", f"roles must alternate user/assistant and end with assistant: {roles}"))
    if record.get("loss_turns", "all") not in ("all", "last"):
        issues.append(Issue("ERROR", eid, "schema", "loss_turns must be 'all' or 'last'"))
    language = record.get("language")
    if language not in LANGUAGES:
        issues.append(Issue("ERROR", eid, "schema", f"language must be one of {LANGUAGES}, got {language!r}"))
    category = record.get("category")
    if category in CATEGORY_ALIASES:
        issues.append(Issue("WARNING", eid, "category", f"legacy category {category!r} -> {CATEGORY_ALIASES[category]!r}"))
    elif category not in CATEGORIES:
        issues.append(Issue("ERROR", eid, "category", f"unknown category {category!r}"))
    return issues


def check_language(record: dict, eid: str) -> list[Issue]:
    issues = []
    expected = record.get("language")
    turns = conversation_turns(record)
    last_assistant = max((i for i, m in enumerate(turns) if m.get("role") == "assistant"), default=-1)
    for i, message in enumerate(turns):
        if message.get("role") != "assistant":
            continue
        # With loss_turns="last" earlier assistant turns are context only
        # (e.g. the conversation before a language switch).
        if record.get("loss_turns") == "last" and i != last_assistant:
            continue
        detected = detect_language(message["content"])
        if detected not in ("unknown", expected):
            issues.append(Issue("ERROR", eid, "language", f"assistant turn {i} looks {detected!r}, expected {expected!r}"))
    return issues


def check_context_refs(record: dict, eid: str, kb: KnowledgeBase) -> tuple[list[Issue], str]:
    issues, refs = [], record.get("context_refs") or []
    context_parts = []
    for ref in refs:
        try:
            context_parts.extend(c.content for c in kb.resolve(ref))
        except KeyError:
            issues.append(Issue("ERROR", eid, "context_refs", f"unknown knowledge-base section {ref!r}"))
    return issues, "\n".join(context_parts)


def check_grounding(record: dict, eid: str, kb: KnowledgeBase, context: str) -> list[Issue]:
    """Every number in an answer must come from the context or the conversation."""
    issues = []
    has_context = bool(record.get("context_refs"))
    context_numbers = numbers_in(context)
    kb_numbers = numbers_in(kb.full_text)
    seen = set()  # numbers stated earlier in the conversation
    for i, message in enumerate(conversation_turns(record)):
        found = numbers_in(message["content"])
        if message.get("role") == "user":
            seen |= found
            continue
        allowed = seen | context_numbers
        products = {a * b for a in allowed for b in allowed}
        for n in sorted(found - allowed):
            shown = f"{n:g}"
            if n in products:
                issues.append(Issue("WARNING", eid, "computed_value", f"turn {i}: {shown} is a calculation; production should use the shipping tool"))
            elif has_context:
                issues.append(Issue("ERROR", eid, "ungrounded_number", f"turn {i}: {shown} is not in the retrieved context or conversation"))
            elif n in kb_numbers:
                issues.append(Issue("WARNING", eid, "memorized_fact", f"turn {i}: {shown} is a KB fact stated without context (model would memorize it)"))
            else:
                issues.append(Issue("ERROR", eid, "invented_number", f"turn {i}: {shown} is not in the KB or the conversation"))
        seen |= found
    return issues


def check_policy_terms(record: dict, eid: str, kb: KnowledgeBase) -> list[Issue]:
    issues = []
    kb_text = kb.full_text.lower()
    for i, message in enumerate(conversation_turns(record)):
        if message.get("role") != "assistant":
            continue
        text = message["content"].lower()
        for label, pattern in POLICY_TERMS.items():
            if re.search(pattern, text) and not re.search(pattern, kb_text):
                issues.append(Issue("WARNING", eid, "policy_term", f"turn {i} mentions {label!r}, which the KB does not cover: confirm it is a refusal, not a claim"))
        for label, pattern in FORBIDDEN_PATTERNS.items():
            for match in re.finditer(pattern, text):
                # "not a guaranteed delivery date" is the correct answer, not a promise.
                if _NEGATION.search(text[max(0, match.start() - 30): match.start()]):
                    continue
                issues.append(Issue("ERROR", eid, "forbidden_claim", f"turn {i}: {label}"))
    return issues


# ------------------------------------------------------------- dataset level


def check_duplicates(records: list[dict]) -> list[Issue]:
    issues = []
    keys = Counter(
        json.dumps([normalize(m["content"]) for m in conversation_turns(r)]) for r in records
    )
    for i, record in enumerate(records):
        key = json.dumps([normalize(m["content"]) for m in conversation_turns(record)])
        if keys[key] > 1:
            issues.append(Issue("ERROR", example_id(record, i), "duplicate", "identical conversation appears more than once"))
    firsts = [(i, r, conversation_turns(r)[0]["content"]) for i, r in enumerate(records) if conversation_turns(r)]
    for a in range(len(firsts)):
        for b in range(a + 1, len(firsts)):
            ia, ra, qa = firsts[a]
            ib, rb, qb = firsts[b]
            if ra.get("language") == rb.get("language") and similarity(qa, qb) >= NEAR_DUPLICATE_RATIO:
                issues.append(Issue("WARNING", example_id(ra, ia), "near_duplicate", f"first question ~ {example_id(rb, ib)}: {qb!r}"))
    ids = Counter(r.get("id") for r in records if r.get("id"))
    issues += [Issue("ERROR", str(k), "duplicate_id", f"id used {v} times") for k, v in ids.items() if v > 1]
    return issues


def check_leakage(records: list[dict], held_out: dict[str, list[str]]) -> list[Issue]:
    """No training user turn may copy or paraphrase a held-out question."""
    issues = []
    for i, record in enumerate(records):
        for message in conversation_turns(record):
            if message.get("role") != "user":
                continue
            for set_name, questions in held_out.items():
                best_q = max(questions, key=lambda q: similarity(message["content"], q), default=None)
                if best_q is None:
                    continue
                ratio = similarity(message["content"], best_q)
                if ratio >= LEAK_WARNING_RATIO:
                    severity = "ERROR" if ratio >= LEAK_ERROR_RATIO else "WARNING"
                    issues.append(Issue(severity, example_id(record, i), "benchmark_leak",
                                        f"{ratio:.2f} similar to {set_name} question {best_q!r} (user: {message['content']!r})"))
    return issues


def check_split(train: list[dict], validation: list[dict]) -> list[Issue]:
    issues = []
    train_pairs = {r.get("pair_id") for r in train if r.get("pair_id")}
    for i, record in enumerate(validation):
        if record.get("pair_id") and record["pair_id"] in train_pairs:
            issues.append(Issue("ERROR", example_id(record, i), "split_leak", f"pair {record['pair_id']} is in both train and validation"))
    train_keys = {normalize(conversation_turns(r)[0]["content"]) for r in train if conversation_turns(r)}
    for i, record in enumerate(validation):
        if conversation_turns(record) and normalize(conversation_turns(record)[0]["content"]) in train_keys:
            issues.append(Issue("ERROR", example_id(record, i), "split_leak", "same first question in train and validation"))
    return issues


def held_out_questions() -> dict[str, list[str]]:
    sets = {"benchmark": [q["question"] for q in load_benchmark()]}
    for path in sorted(EVAL_DATA_DIR.glob("*.jsonl")):
        sets[path.stem] = [m["content"] for r in load_jsonl(path) for m in conversation_turns(r) if m.get("role") == "user"]
    return sets


def validate(records: list[dict], kb: KnowledgeBase | None = None, held_out: dict[str, list[str]] | None = None) -> list[Issue]:
    kb = kb or KnowledgeBase()
    held_out = held_out if held_out is not None else held_out_questions()
    issues = []
    for i, record in enumerate(records):
        eid = example_id(record, i)
        schema = check_schema(record, eid)
        issues += schema
        if any(x.severity == "ERROR" and x.check == "schema" for x in schema):
            continue
        ref_issues, context = check_context_refs(record, eid, kb)
        issues += ref_issues + check_language(record, eid)
        issues += check_grounding(record, eid, kb, context) + check_policy_terms(record, eid, kb)
    return issues + check_duplicates(records) + check_leakage(records, held_out)


# ------------------------------------------------------------------- report


def summarize(records: list[dict]) -> dict:
    return {
        "examples": len(records),
        "language": dict(Counter(r.get("language") for r in records)),
        "category": dict(Counter(CATEGORY_ALIASES.get(r.get("category"), r.get("category")) for r in records)),
        "assistant_turns": dict(Counter(sum(m.get("role") == "assistant" for m in conversation_turns(r)) for r in records)),
        "with_context": sum(bool(r.get("context_refs")) for r in records),
    }


def write_report(path: Path, source: str, records: list[dict], issues: list[Issue]) -> None:
    by_check = Counter((x.severity, x.check) for x in issues)
    lines = [f"# Dataset audit: {source}", "", "## Summary", "", "```", json.dumps(summarize(records), indent=2, ensure_ascii=False), "```", "",
             "## Issues by check", "", "| Severity | Check | Count |", "|---|---|---|"]
    lines += [f"| {s} | {c} | {n} |" for (s, c), n in sorted(by_check.items())]
    lines += ["", "## All issues", "", "| Severity | Example | Check | Detail |", "|---|---|---|---|"]
    lines += [f"| {x.severity} | {x.example} | {x.check} | {x.message.replace('|', '/')} |" for x in issues]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    path.with_suffix(".json").write_text(json.dumps([asdict(x) for x in issues], indent=1, ensure_ascii=False), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("dataset", nargs="?", type=Path)
    parser.add_argument("--train", type=Path)
    parser.add_argument("--validation", type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args(argv)

    if args.dataset:
        records, source = load_jsonl(args.dataset), str(args.dataset)
        issues = validate(records)
    elif args.train and args.validation:
        train, val = load_jsonl(args.train), load_jsonl(args.validation)
        records, source = train + val, f"{args.train} + {args.validation}"
        issues = validate(records) + check_split(train, val)
    else:
        parser.error("give a dataset path, or --train and --validation")

    counts = Counter(x.severity for x in issues)
    print(json.dumps(summarize(records), ensure_ascii=False))
    for (severity, check), n in sorted(Counter((x.severity, x.check) for x in issues).items()):
        print(f"{severity:8} {check:18} {n}")
    print(f"TOTAL: {counts['ERROR']} errors, {counts['WARNING']} warnings")
    if args.report:
        write_report(args.report, source, records, issues)
        print(f"Report: {args.report}")
    return 1 if counts["ERROR"] else 0


if __name__ == "__main__":
    sys.exit(main())
