"""Local inference service for the AB Store assistant (Phase 9).

Loads the base model + LoRA adapter ONCE, exactly as training/evaluation did
(same precision path, prompt, sampling), and answers the app's requests.
The app keeps doing retrieval, memory, query rewriting and human handoff;
this service only turns {question, language, history, documents} into a reply.

    cd ~/ab-store-finetuning
    AB_ADAPTER_RUN=gemma12b-v5-lr1e-4 .venv/bin/python -m serving.server
    # listens on 127.0.0.1:8100

Endpoints:
    GET  /health                -> model, adapter, prompt version, ready
    POST /v1/assistant/reply    -> {"answer", "guard", "model", "adapter", "seconds"}
"""

import json
import logging
from contextlib import asynccontextmanager
import os
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator

from serving.guard import SAFE_REPLIES, check_reply
from training.config import LOGS_DIR
from training.prompts import PROMPT_VERSION, render_documents, render_system

logger = logging.getLogger("ab_store.serving")

ADAPTER_RUN = os.getenv("AB_ADAPTER_RUN", "gemma12b-v5-lr1e-4")
MAX_HISTORY_MESSAGES = 8  # training used up to 3 turns; longer history only adds noise and memory
MAX_NEW_TOKENS = 256
SEEDS = (0, 1)  # a guarded reply is regenerated once with another seed before falling back
GUARD_LOG = LOGS_DIR / "serving" / "guard_events.jsonl"
CONTROL_TOKENS = ("<|im_start|>", "<|im_end|>", "<start_of_turn>", "<end_of_turn>", "<bos>", "<eos>")


class Document(BaseModel):
    filename: str | None = None
    section: str | None = None
    content: str


class Turn(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ReplyRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)
    language: Literal["en", "sw"] = "en"
    history: list[Turn] = []
    documents: list[Document] = []

    @field_validator("question")
    @classmethod
    def not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("question must not be blank")
        return value


class ReplyResponse(BaseModel):
    answer: str
    guard: dict | None = None  # set when the raw reply was replaced
    model: str
    adapter: str
    seconds: float


def _clean(text: str) -> str:
    for token in CONTROL_TOKENS:
        text = text.replace(token, " ")
    return text.strip()


def build_messages(request: ReplyRequest) -> tuple[list[dict], str]:
    """Prompt in the training layout. Returns (messages, context)."""
    context = render_documents([d.model_dump() for d in request.documents])
    history = [{"role": t.role, "content": _clean(t.content)} for t in request.history if _clean(t.content)]
    history = history[-MAX_HISTORY_MESSAGES:]
    # Chat templates require the conversation to start with a customer turn.
    while history and history[0]["role"] != "user":
        history.pop(0)
    messages = [{"role": "system", "content": render_system(request.language, context)}, *history,
                {"role": "user", "content": _clean(request.question)}]
    return messages, context


class Generator:
    """Owns the GPU model. One request at a time (single 12 GB GPU)."""

    def __init__(self, run_name: str):
        import torch
        from peft import PeftModel
        from transformers import AutoTokenizer

        from training.config import ADAPTERS_DIR, ModelSettings
        from training.model import inference_autocast, load_base_model, match_training_precision

        run_dir = next(iter(ADAPTERS_DIR.glob(f"*/{run_name}")), None)
        if run_dir is None:
            raise FileNotFoundError(f"No adapter run {run_name!r} under {ADAPTERS_DIR}")
        config = json.loads((run_dir / "run_config.json").read_text())
        self.settings = ModelSettings.from_dict(config["model"])
        self.sampling = config.get("sampling")
        self.model_name = Path(self.settings.model_path).name
        self.adapter = run_name
        self.tokenizer = AutoTokenizer.from_pretrained(self.settings.model_path)
        base = match_training_precision(load_base_model(self.settings), self.settings)
        self.model = PeftModel.from_pretrained(base, str(run_dir / "adapter")).eval()
        self._autocast = lambda: inference_autocast(self.settings)
        self._lock = threading.Lock()
        logger.info("Loaded %s + %s (%.1f GiB GPU)", self.model_name, run_name, torch.cuda.memory_allocated() / 2**30)

    def __call__(self, messages: list[dict], seed: int = 0) -> dict:
        from training.behaviour import generate_reply

        with self._lock:
            return generate_reply(self.model, self.tokenizer, messages, seed=seed, max_new_tokens=MAX_NEW_TOKENS,
                                  autocast=self._autocast(), sampling=self.sampling)


def log_guard_event(request: ReplyRequest, raw: str, guard: dict) -> None:
    GUARD_LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(GUARD_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps({"time_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                            "language": request.language, "question": request.question, "raw_reply": raw,
                            "sources": [d.filename for d in request.documents], **guard}, ensure_ascii=False) + "\n")


def create_app(generator=None) -> FastAPI:
    """generator: callable(messages) -> {"text", "stopped", ...}; tests inject a fake."""
    state = {"generator": generator}

    def get_generator():
        if state["generator"] is None:
            state["generator"] = Generator(ADAPTER_RUN)
        return state["generator"]

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        # Load the model before accepting requests (about 1 minute), not on the first customer message.
        if os.getenv("AB_LAZY_LOAD") != "1":
            get_generator()
        yield

    app = FastAPI(title="AB Store assistant inference", version="1.0.0", lifespan=lifespan)

    @app.get("/health")
    def health():
        gen = state["generator"]
        return {"status": "ready" if gen is not None else "loading", "prompt_version": PROMPT_VERSION,
                "model": getattr(gen, "model_name", None), "adapter": getattr(gen, "adapter", ADAPTER_RUN)}

    @app.post("/v1/assistant/reply", response_model=ReplyResponse)
    def reply(request: ReplyRequest):
        generator = get_generator()
        messages, context = build_messages(request)
        started = time.time()
        conversation = " ".join([request.question, *[t.content for t in request.history]])
        answer, guard, attempts = None, None, []
        for seed in SEEDS:
            try:
                out = generator(messages, seed=seed)
            except Exception as exc:  # never leak internals to the caller
                logger.exception("generation failed")
                raise HTTPException(status_code=503, detail="generation failed") from exc
            verdict = check_reply(out["text"], out["stopped"], context, conversation, request.language)
            if verdict["ok"]:
                answer = out["text"]
                break
            attempts.append({"seed": seed, **{k: v for k, v in verdict.items() if k != "ok"}})
            log_guard_event(request, out["text"], {"seed": seed, **verdict})
        if attempts:
            guard = {"reason": attempts[-1]["reason"], "ungrounded": attempts[-1].get("ungrounded", []),
                     "attempts": len(attempts), "replaced": answer is None}
        if answer is None:
            answer = SAFE_REPLIES[request.language]
        return ReplyResponse(answer=answer, guard=guard, model=getattr(generator, "model_name", "unknown"),
                             adapter=getattr(generator, "adapter", ADAPTER_RUN), seconds=round(time.time() - started, 2))

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
    uvicorn.run("serving.server:app", host=os.getenv("AB_SERVING_HOST", "127.0.0.1"),
                port=int(os.getenv("AB_SERVING_PORT", "8100")), workers=1)
