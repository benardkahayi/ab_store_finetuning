# ab_store_finetuning

QLoRA fine-tuning, evaluation and local serving of the **AB Store China Agency** customer-support assistant (English and Kiswahili).
The FastAPI app that customers talk to lives in the separate `ab-store-ai` repository. This repository produces the model it can use.

The model learns **how to behave**: answer in the customer's language, use only retrieved facts, say "not confirmed" instead of guessing, and send payments and complaints to human support.
Business facts (rates, times, policies) are **not** trained in. They come from the knowledge base at answer time, so updating the knowledge base never requires retraining.

## Architecture

```
customer ──► ab-store-ai (FastAPI, Python 3.14)                      ab_store_finetuning (this repo, GPU)
             ├─ handoff rules (payment/refund/complaint/order)
             ├─ chat memory (PostgreSQL)
             ├─ follow-up rewrite (cloud LLM)
             ├─ hybrid retrieval: Chroma + BM25 over knowledge_base/
             └─ LLM_BACKEND=local ──HTTP──► serving/server.py
                                              ├─ prompt = training/prompts.py (identical to training)
                                              ├─ Gemma 3 12B (4-bit) + LoRA adapter
                                              └─ guards: wrong language → retry → safe reply
                                                         unsupported number → safe reply
```

`LLM_BACKEND=euri` (the default) keeps the original cloud model, so switching back is a one-line change.

## Layout

| Path | Contents |
|---|---|
| `dataset/source/*.py` | Hand-written conversations (EN/SW pairs with knowledge-base `context_refs`); `heldout_v1.py` = evaluation-only set |
| `dataset/raw`, `dataset/processed` | Generated JSONL and train/validation splits (`build_dataset.py`), with manifests |
| `dataset/review/` | Kiswahili review spreadsheet for native-speaker corrections |
| `training/` | Config, knowledge-base reader, validator, masking, training, evaluation, model comparison, chat tool |
| `serving/` | Local inference service and output guards |
| `evaluation/` | Scripts that run inside the app's environment (real retriever, cloud baseline, end-to-end test) |
| `tests/` | `pytest` suite (masking, validator, evaluator, service) |
| `reports/` | Audits, memory checks, evaluation reports |

Not in git (see `.gitignore`): `models/` (base models), `.venv/`, `checkpoints/`, adapter weight files (over GitHub's 100 MB limit).

## Setup

```bash
cd ~/ab-store-finetuning
uv venv .venv --python 3.12        # PyTorch 2.11 + CUDA 12.8, transformers 5.24, trl 1.18, peft 0.22, bitsandbytes 0.50
.venv/bin/hf auth login            # Gemma 3 is gated: accept the licence on huggingface.co first
.venv/bin/hf download google/gemma-3-12b-it --local-dir models/gemma-3-12b-it
.venv/bin/python -m pytest -q      # all tests must pass
```

Hardware used: one RTX 3060 12 GB. Gemma 3 12B QLoRA fits only with text-only loading, norm-only fp32 upcast and selective logits (peak 9.1 GiB). See `reports/qlora_memory_check.md`.

## Data workflow

```bash
.venv/bin/python dataset/source/conversations_v6.py      # v5 + Kiswahili corrections -> raw v6
.venv/bin/python -m training.build_dataset --raw dataset/raw/ab_store_conversations_v6.jsonl --out-version v4
```

`build_dataset` refuses to build if the validator finds an error. The validator checks:
- **Grounding:** every number in a reply must come from the referenced knowledge-base section or the customer's message.
- **Leakage:** no customer message may resemble the 40-question benchmark or the held-out set.
- **Language and duplicates:** each reply is in the labelled language, and there are no duplicate examples.

The split keeps each English/Kiswahili translation pair on the same side.

**Kiswahili corrections:** run `python -m training.sw_review export`, edit `dataset/review/kiswahili_review.csv`, then run `python -m training.sw_review import`. The originals are kept next to each correction in `dataset/source/sw_corrections.json`.

## Train

```bash
.venv/bin/python -m training.train --run-name gemma12b-v6-lr1e-4 --data-version v4 --learning-rate 1e-4 \
    --model-path models/gemma-3-12b-it --upcast norms --selective-logits
.venv/bin/python -m training.smoke_check --run-name gemma12b-v6-lr1e-4   # reload is bit-exact, model learned to stop
```

Loss is computed on assistant replies only. The masking is verified end to end through TRL in `tests/test_masking.py`. Each epoch logs generated replies for the validation conversations to `logs/<run>/behaviour.jsonl`, because validation loss alone hid language flips and invented policies.

## Evaluate

```bash
cd ~/ab-store-ai && .venv/bin/python ~/ab-store-finetuning/evaluation/app_retrieval.py \
    --heldout ~/ab-store-finetuning/dataset/evaluation/heldout_v1.jsonl \
    --out ~/ab-store-finetuning/dataset/evaluation/retrieval_cache.json
cd ~/ab-store-finetuning && .venv/bin/python -m training.evaluate --run-name gemma12b-v6-lr1e-4
```

The evaluation covers the frozen 40-question benchmark plus 20 held-out conversations, in 4 configurations: base or fine-tuned, each with and without the app's retrieval. The automatic scores cannot judge Kiswahili grammar, so always read the Kiswahili replies in the report.

## Serve and connect the app

```bash
cd ~/ab-store-finetuning
AB_ADAPTER_RUN=gemma12b-v5-lr1e-4 .venv/bin/python -m serving.server     # 127.0.0.1:8100, ~1 min to load
curl -s 127.0.0.1:8100/health
```

Then set `LLM_BACKEND=local` (and `LOCAL_LLM_URL` if it is not the default) in `ab-store-ai/.env` and restart the app.

**Rollback:** set `LLM_BACKEND=euri` and restart the app.

The service owns the GPU, so only one model process can run at a time. Stop the notebook kernel and any training before starting it.

Guard events are logged to `logs/serving/guard_events.jsonl`, which contains customer messages and is not committed. Review it regularly.

End-to-end check through the app's real `/api/support/chat` (in-memory chat history, no database writes):
```bash
cd ~/ab-store-ai && .venv/bin/python ~/ab-store-finetuning/evaluation/e2e_app_test.py
```

## Results (December 2026)

| Same 60 items, same retrieved context | Pass rate | Escalation when needed | Ungrounded numbers |
|---|---|---|---|
| Gemma 3 12B base + RAG | 0.88 | 0.50 | 0.03 |
| Cloud model (current app, Euri) | 0.85 | 1.00 | 0.07 |
| **Fine-tuned v5 + RAG** | **0.95** | **1.00** | **0.02** |

Qwen3-4B was the first base model and was replaced. Its Kiswahili was ungrammatical even before fine-tuning (`reports/model_comparison.md`).

## Known limitations

- **Kiswahili naturalness:** the fine-tuned model follows the rules more reliably than the cloud model, but its Kiswahili is less natural. Native-speaker corrections (v6) are the main lever.
- **Without retrieved context it can invent figures:** 12% of replies in the no-RAG configuration. The number guard replaces these replies.
- **It sometimes calculates totals** ("20 × 25 kg = 500 kg … USD 6500"). The number guard catches these too.
- **Retrieval misses some follow-up questions:** questions that mention products as well as shipping can miss the shipping section with top-3 retrieval (`evaluation/retrieval_followups.py`).
- **Latency:** 10–20 s per reply on an RTX 3060, including the cloud rewrite and embedding calls.
