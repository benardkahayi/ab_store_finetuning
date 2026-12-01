"""Retrieve context for the evaluation questions with the APP's real retriever.

Runs inside the ab-store-ai environment (Python 3.14, chromadb, Euri
embeddings), so "with RAG" in Phase 8 means exactly what production does:
hybrid vector + BM25 retrieval, top_k=3 (app/main.py RETRIEVAL_TOP_K).
Nothing in the app repo is modified.

    cd ~/ab-store-ai && .venv/bin/python \\
        ~/ab-store-finetuning/evaluation/app_retrieval.py \\
        --heldout ~/ab-store-finetuning/dataset/evaluation/heldout_v1.jsonl \\
        --out ~/ab-store-finetuning/dataset/evaluation/retrieval_cache.json

Retrieval query: the benchmark question, or the FINAL customer message of a
held-out conversation (the app would first rewrite multi-turn follow-ups with
an LLM; that rewrite step is not reproduced here and is noted in the report).
"""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

APP = Path.home() / "ab-store-ai"
sys.path.insert(0, str(APP))

from app.rag.hybrid_retriever import create_hybrid_retriever  # noqa: E402
from app.rag.loader import load_markdown_documents  # noqa: E402
from app.rag.splitter import split_documents  # noqa: E402
from app.rag.vector_store import create_vector_store  # noqa: E402

TOP_K = 3


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--benchmark", default=str(APP / "evaluation" / "datasets" / "customer_questions.json"))
    parser.add_argument("--heldout", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--top-k", type=int, default=TOP_K)
    args = parser.parse_args()

    items = [{"id": q["id"], "query": q["question"]} for q in json.loads(Path(args.benchmark).read_text())]
    for line in Path(args.heldout).read_text().splitlines():
        if line.strip():
            record = json.loads(line)
            last_user = [m["content"] for m in record["messages"] if m["role"] == "user"][-1]
            items.append({"id": record["id"], "query": last_user})

    chunks = split_documents(load_markdown_documents(APP / "knowledge_base"))
    retriever = create_hybrid_retriever(create_vector_store(), chunks, top_k=args.top_k)
    results = {}
    for item in items:
        documents = retriever.invoke(item["query"])
        results[item["id"]] = {
            "query": item["query"],
            "documents": [{"filename": d.metadata.get("filename"), "section": d.metadata.get("section"),
                           "content": d.page_content} for d in documents],
        }
        print(item["id"], [f"{d.metadata.get('filename')}#{d.metadata.get('section')}" for d in documents], flush=True)

    Path(args.out).write_text(json.dumps({
        "retrieved_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "retriever": "app hybrid (vector 0.3 + BM25 0.7, RRF)", "top_k": args.top_k, "results": results,
    }, indent=1, ensure_ascii=False) + "\n")
    print(f"Saved {len(results)} retrievals to {args.out}")


if __name__ == "__main__":
    main()
