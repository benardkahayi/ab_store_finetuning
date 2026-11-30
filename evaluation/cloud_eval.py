"""Answer the Phase 8 items with the app's CURRENT production model (Euri cloud).

Uses the app's own RAG_CHAT_PROMPT (SYSTEM_PROMPT + history + question),
format_retrieved_context() and create_chat_model(), fed with the SAME retrieved
documents as the local evaluation (retrieval_cache.json), so only the model
and its prompt differ. Runs in the ab-store-ai environment; modifies nothing.

    cd ~/ab-store-ai && .venv/bin/python ~/ab-store-finetuning/evaluation/cloud_eval.py \\
        --cache ~/ab-store-finetuning/dataset/evaluation/retrieval_cache.json \\
        --heldout ~/ab-store-finetuning/dataset/evaluation/heldout_v1.jsonl \\
        --out ~/ab-store-finetuning/reports/eval_cloud_raw.jsonl
"""

import argparse
import json
import sys
import time
from pathlib import Path

APP = Path.home() / "ab-store-ai"
sys.path.insert(0, str(APP))

from langchain_core.documents import Document  # noqa: E402
from langchain_core.messages import AIMessage, HumanMessage  # noqa: E402

from app.rag.llm import DEFAULT_CHAT_MODEL, create_chat_model  # noqa: E402
from app.rag.prompts import RAG_CHAT_PROMPT, format_retrieved_context  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache", required=True)
    parser.add_argument("--heldout", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--benchmark", default=str(APP / "evaluation" / "datasets" / "customer_questions.json"))
    args = parser.parse_args()

    cache = json.loads(Path(args.cache).read_text())["results"]
    items = [{"id": q["id"], "language": q["language"], "turns": [{"role": "user", "content": q["question"]}]}
             for q in json.loads(Path(args.benchmark).read_text())]
    for line in Path(args.heldout).read_text().splitlines():
        if line.strip():
            h = json.loads(line)
            items.append({"id": h["id"], "language": h["language"], "turns": h["messages"]})

    model = create_chat_model()
    with open(args.out, "w", encoding="utf-8") as out:
        for item in items:
            docs = [Document(page_content=d["content"], metadata={"filename": d["filename"], "section": d["section"]})
                    for d in cache[item["id"]]["documents"]]
            history = [HumanMessage(t["content"]) if t["role"] == "user" else AIMessage(t["content"]) for t in item["turns"][:-1]]
            prompt = RAG_CHAT_PROMPT.invoke({"context": format_retrieved_context(docs), "language": item["language"],
                                             "chat_history": history, "question": item["turns"][-1]["content"]})
            started = time.time()
            try:
                message = model.invoke(prompt)
                reply = str(message.content).strip()
                finish = (message.response_metadata or {}).get("finish_reason", "stop")
            except Exception as exc:  # record the failure, keep going
                reply, finish = "", f"error: {type(exc).__name__}"
            row = {"id": item["id"], "model": DEFAULT_CHAT_MODEL, "reply": reply, "finish_reason": finish,
                   "seconds": round(time.time() - started, 1),
                   "context_refs": [f"{d['filename']}#{d['section']}" for d in cache[item["id"]]["documents"]]}
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
            out.flush()
            print(f"{item['id']} ({row['seconds']}s, {finish}): {reply[:90]!r}", flush=True)


if __name__ == "__main__":
    main()
