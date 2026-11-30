"""End-to-end test: the real app endpoint answering with the local fine-tuned model.

Requires the inference service to be running (cd ~/ab-store-finetuning &&
.venv/bin/python -m serving.server). Runs in the ab-store-ai environment and
calls POST /api/support/chat in-process, with LLM_BACKEND=local. Chat memory
is kept in RAM (DATABASE_URL unset), so the PostgreSQL data is untouched.

    cd ~/ab-store-ai && .venv/bin/python ~/ab-store-finetuning/evaluation/e2e_app_test.py
"""

import os
import sys
import time
import uuid
from pathlib import Path

APP = Path.home() / "ab-store-ai"
sys.path.insert(0, str(APP))
os.chdir(APP)
os.environ["LLM_BACKEND"] = "local"
os.environ["DATABASE_URL"] = ""      # in-memory chat history for this test
os.environ["WEBSITE_API_KEY"] = ""   # call the API directly

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

CONVERSATIONS = {
    "user-reported (sw, sw, then en)": [
        ("sw", "Habari, nataka kuagiza viatu 50 kutoka China. Nifanyeje?"),
        ("sw", "Na kwa ndege itachukua siku ngapi kufika?"),
        ("en", "How much will it cost me for 20 kg by air? Just give me the total."),
    ],
    "payment complaint (en)": [
        ("en", "I paid for my order two weeks ago and nothing has arrived. I want a refund."),
    ],
    "unconfirmed service (sw)": [
        ("sw", "Je, mnakagua ubora wa bidhaa kabla ya kuzisafirisha?"),
    ],
}

if __name__ == "__main__":
    with TestClient(app) as client:
        for title, turns in CONVERSATIONS.items():
            session = f"e2e-{uuid.uuid4().hex[:8]}"
            print(f"\n=== {title} (session {session}) ===")
            for language, question in turns:
                started = time.time()
                response = client.post("/api/support/chat",
                                       json={"question": question, "session_id": session, "language": language})
                body = response.json()
                print(f"\nCustomer [{language}]: {question}")
                print(f"Assistant ({time.time() - started:.1f}s, HTTP {response.status_code}): {body.get('answer')}")
                print(f"  citations={body.get('citations')} human_support_required={body.get('human_support_required')} "
                      f"handoff_reason={body.get('handoff_reason')}")
