"""Retrieve context for ONE question with the app's real retriever; print JSON.

Runs in the ab-store-ai environment (it is called as a subprocess by
training/chat.py, which runs in this project's GPU environment):

    cd ~/ab-store-ai && .venv/bin/python ~/ab-store-finetuning/evaluation/app_retrieve_one.py "question"
"""

import json
import sys
from pathlib import Path

APP = Path.home() / "ab-store-ai"
sys.path.insert(0, str(APP))

from app.rag.hybrid_retriever import create_hybrid_retriever  # noqa: E402
from app.rag.loader import load_markdown_documents  # noqa: E402
from app.rag.splitter import split_documents  # noqa: E402
from app.rag.vector_store import create_vector_store  # noqa: E402

TOP_K = 3  # app/main.py RETRIEVAL_TOP_K

if __name__ == "__main__":
    query = " ".join(sys.argv[1:]).strip()
    if not query:
        sys.exit("usage: app_retrieve_one.py QUESTION")
    chunks = split_documents(load_markdown_documents(APP / "knowledge_base"))
    retriever = create_hybrid_retriever(create_vector_store(), chunks, top_k=TOP_K)
    documents = retriever.invoke(query)
    print(json.dumps([f"{d.metadata.get('filename')}#{d.metadata.get('section')}" for d in documents], ensure_ascii=False))
