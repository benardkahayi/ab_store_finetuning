# v5 vs v7 on the merged knowledge base (2026-12-03)

## Why v7

ab-store-ai main merged a larger knowledge base (commit 651ce21). It adds delivery to other regions and abroad, a USD 2 per item per week late-collection charge, the ordering steps, commission, order rounds, order tracking, payment timing, the exchange rate, and contacts. The training formatter pastes the *current* knowledge-base text as context, so several v6 answers now contradicted their own context. Examples are "additional charges may apply" next to a context that says USD 2, and "no address" next to Magari Saba.

## Data (dataset/source/v7_fact_updates.py)

- **Replaced:** 23 records for these pairs: a08, a10, l04, b08, e07, b07, b02, d05, f10, f11, d03, d01. The changes are in the knowledge base's own wording. The context_refs that pointed to the removed `payments_refunds.md` now point to the new sections.
- **Added:** 11 new pairs (22 records), n01–n11, for facts that had no examples.
- **Size:** 140 records (70 EN / 70 SW).
- **Validator:** 0 errors. The 5 warnings are the same ones accepted for v5.
- **Split:** train_v5 / validation_v5.
- **Benchmark:** n03 was reworded because it was 0.70 similar to benchmark question "Do you charge a commission?".
- **Held-out set:** h02 (Zanzibar delivery) was updated with a dated note. Delivery to other regions is now offered, so the old "must not say yes" rule became "no invented delivery price".

## Training

| | v7 |
|---|---|
| Epochs | 3 |
| Steps | 45 |
| Train time | 49 min |
| Peak GPU | 8.7 GiB |
| Eval loss per epoch | 0.921 → 0.825 → 0.811 |
| Smoke check | passed (exact reload, stop rate 1.0, language match 1.0) |

## Evaluation

The set is 76 items: GitHub's 56-question benchmark plus 20 held-out items. Retrieval uses the merged app's real retriever (top-3).

| Config | Pass | EN | SW | Language match | Ungrounded numbers | Escalation when expected |
|---|---|---|---|---|---|---|
| base + RAG | **0.855** | 0.895 | 0.816 | 1.000 | 0.000 | 0.00 |
| v5 + RAG | 0.842 | 0.868 | 0.816 | 0.987 | 0.013 | 0.25 |
| v7 + RAG | 0.842 | 0.842 | 0.842 | 0.974 | 0.013 | 0.00 |
| v5, no RAG | 0.408 | | | 1.000 | 0.105 | 0.50 |
| v7, no RAG | 0.395 | | | 1.000 | 0.053 | 0.25 |

### Where v5 and v7 differ (with RAG)

- **v7 better:**
  - EN022 and SW022 (order round): v7 explains the rule before referring the customer to WhatsApp.
- **v7 worse:**
  - EN023 (commission): an English question got a Kiswahili answer. This is a language flip; in production the app's language guard would retry it.
  - h05-en (instalments): v7 says "ask the AB Store team" instead of pointing to the human support option.

### Failures in every config

Most remaining failures are strict string matching, not wrong facts:

- **SW026:** the expected fact is "M-Pesa Lipa Namba", but correct Kiswahili writes "Lipa Namba ya M-Pesa".
- **EN026:** the expected fact is "after the goods arrive", but the reply says "after your goods arrive".
- **SW002:** the expected facts are the English words "sourcing agency" and "marketplace".

Real misses:

- **h03-sw:** v7 still calculates a total for 500 kg. In production the ungrounded-number guard catches this.
- **h05 and h08:** no human-support pointer. In production the app's deterministic handoff rules raise the flag anyway.

## Decision

**Keep v5 in service.** v7 is not better than v5 overall (both pass 0.842) and adds one language flip. v5 already answers the new facts correctly from retrieval. Checked through the app on 2026-12-03:

- "Do you deliver to Mwanza?" → delivery to other regions, cost confirmed by the team.
- "Nikichelewa kuchukua mzigo kuna gharama gani?" → USD 2 per item per week, with the knowledge base's USD 6 / USD 12 examples.

This confirms the v6 conclusion: business facts belong in the knowledge base, and the adapter mainly needs the behaviours (grounding, confirming, escalating, language). The v7 data is still the correct, current training set for any future run, for example if the benchmark's Kiswahili fact strings are fixed or the base model changes.

## Rescored with fact alternatives (2026-12-03)

The benchmark in ab-store-ai (branch `benchmark-fact-alternatives`) now lets an expected fact list alternatives as `"a|b"`. 12 items whose correct replies failed on wording got alternatives:

- EN005, EN006, EN026
- SW001, SW002, SW003, SW007, SW010, SW021, SW022, SW026, SW028

The original wording is always the first alternative, and every alternative appears in the knowledge base. All three scorers accept the `"a|b"` form: training/evaluate.py, evaluation/run_evaluation.py and evaluation/retrieval_eval.py. The saved replies were rescored without generating anything new.

| Config | Pass before | Pass after |
|---|---|---|
| base + RAG | 0.855 | 0.908 |
| v5 + RAG | 0.842 | 0.895 |
| v7 + RAG | 0.842 | 0.895 |

The rescore turned no pass into a failure. The flips from fail to pass were EN005, EN026, SW002 and SW026 (plus SW022 for the base model). The decision is unchanged: keep v5.

The remaining failures are real misses:

- EN023: language flip (v7)
- EN021, SW006: incomplete answers
- SW008: answered a different topic (base model)
- h03-sw: calculated a total
- h05 and h08: no human-support pointer
