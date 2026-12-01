"""Retrieval test for mixed product + shipping questions (the end-to-end failure).

Follow-up rewriting adds product words ("ship 20 kg of shoes from China by
air"), and the BM25 half of the hybrid retriever then favours product
sections over the shipping section that holds the answer. This measures the
app's retriever settings on such questions; it changes nothing in the app.

    cd ~/ab-store-ai && .venv/bin/python ~/ab-store-finetuning/evaluation/retrieval_followups.py
"""

import sys
from pathlib import Path

APP = Path.home() / "ab-store-ai"
sys.path.insert(0, str(APP))

from app.rag.hybrid_retriever import create_hybrid_retriever  # noqa: E402
from app.rag.loader import load_markdown_documents  # noqa: E402
from app.rag.splitter import split_documents  # noqa: E402
from app.rag.vector_store import create_vector_store  # noqa: E402

AIR, SEA, COL = "1. Air Shipping", "2. Sea Shipping", "3. Collection Period"
CASES = [
    ("en", "How much will it cost me to ship 20 kg of shoes from China by air?", AIR),
    ("en", "What is the price to bring my phone accessories by plane?", AIR),
    ("en", "How many days will my clothes take to arrive by air?", AIR),
    ("en", "How long will my furniture take by sea to Dar es Salaam?", SEA),
    ("en", "Is customs included if I send my kitchen utensils by ship?", SEA),
    ("en", "When must I pick up my electronics after they arrive?", COL),
    ("sw", "Gharama ya kusafirisha kilo 20 za viatu kutoka China kwa ndege ni kiasi gani?", AIR),
    ("sw", "Simu zangu zitachukua muda gani kufika kwa ndege?", AIR),
    ("sw", "Nikiagiza nguo kwa ndege, nitalipa kiasi gani kwa kilo?", AIR),
    ("sw", "Samani zangu zitachukua siku ngapi kwa meli?", SEA),
    ("sw", "Nikiagiza vyombo vya jikoni kwa meli, forodha imejumuishwa?", SEA),
    ("sw", "Vifaa vyangu vya kielektroniki vikifika, nina muda gani wa kuvichukua?", COL),
]
CONFIGS = {
    "current: top3, cand4, vec0.3/bm25 0.7": dict(top_k=3, candidate_k=4, vector_weight=0.3, bm25_weight=0.7),
    "top5, cand4, vec0.3/bm25 0.7": dict(top_k=5, candidate_k=4, vector_weight=0.3, bm25_weight=0.7),
    "top3, cand4, vec0.5/bm25 0.5": dict(top_k=3, candidate_k=4, vector_weight=0.5, bm25_weight=0.5),
    "top3, cand6, vec0.5/bm25 0.5": dict(top_k=3, candidate_k=6, vector_weight=0.5, bm25_weight=0.5),
    "top5, cand6, vec0.5/bm25 0.5": dict(top_k=5, candidate_k=6, vector_weight=0.5, bm25_weight=0.5),
}

if __name__ == "__main__":
    chunks = split_documents(load_markdown_documents(APP / "knowledge_base"))
    vector_store = create_vector_store()
    for name, params in CONFIGS.items():
        retriever = create_hybrid_retriever(vector_store, chunks, **params)
        hits, misses = 0, []
        for language, question, expected in CASES:
            sections = [d.metadata.get("section") for d in retriever.invoke(question)]
            if expected in sections:
                hits += 1
            else:
                misses.append(f"{language}: {question[:60]} -> {sections}")
        print(f"\n{name}: {hits}/{len(CASES)} found the answer section")
        for miss in misses:
            print("   MISS", miss)
