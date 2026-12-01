"""Compare retrieval on two knowledge-base folders (e.g. original vs. edited copy).

Each folder gets its own TEMPORARY Chroma index (built with the app's
embeddings), so the app's real vector_store/ and knowledge_base/ are never
touched. Measures the mixed product+shipping follow-up questions and the
40-question benchmark (expected source file in the top 3).

    cd ~/ab-store-ai && .venv/bin/python ~/ab-store-finetuning/evaluation/kb_variant_test.py \\
        --kb original=/path/to/kb_original --kb variant=/path/to/kb_variant
"""

import argparse
import json
import sys
import tempfile
from pathlib import Path

APP = Path.home() / "ab-store-ai"
sys.path.insert(0, str(APP))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.rag.hybrid_retriever import create_hybrid_retriever  # noqa: E402
from app.rag.loader import load_markdown_documents  # noqa: E402
from app.rag.splitter import split_documents  # noqa: E402
from app.rag.vector_store import index_documents  # noqa: E402
from retrieval_followups import CASES  # noqa: E402

TOP_K = 3


def evaluate(name: str, kb_dir: Path) -> dict:
    chunks = split_documents(load_markdown_documents(kb_dir))
    with tempfile.TemporaryDirectory() as tmp:
        store = index_documents(chunks, persist_directory=tmp, collection_name=f"kbtest_{name}")
        retriever = create_hybrid_retriever(store, chunks, top_k=TOP_K)
        followup_hits, misses = 0, []
        for language, question, expected in CASES:
            sections = [d.metadata.get("section") for d in retriever.invoke(question)]
            if expected in sections:
                followup_hits += 1
            else:
                misses.append(f"{language}: {question[:60]} -> {sections}")
        bench = json.loads((APP / "evaluation" / "datasets" / "customer_questions.json").read_text())
        answerable = [q for q in bench if q.get("expected_source")]
        bench_hits = sum(any(d.metadata.get("filename") == q["expected_source"] for d in retriever.invoke(q["question"]))
                         for q in answerable)
    return {"followups": f"{followup_hits}/{len(CASES)}", "benchmark_source_hit": f"{bench_hits}/{len(answerable)}",
            "chunks": len(chunks), "misses": misses}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--kb", action="append", required=True, help="name=folder")
    args = parser.parse_args()
    for spec in args.kb:
        name, folder = spec.split("=", 1)
        result = evaluate(name, Path(folder))
        print(f"\n{name}: follow-ups {result['followups']}, benchmark source hit {result['benchmark_source_hit']} "
              f"({result['chunks']} chunks)")
        for miss in result["misses"]:
            print("   MISS", miss)
