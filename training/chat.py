"""Talk to the fine-tuned assistant the way the app would use it.

Each customer message: detect language -> retrieve 3 knowledge-base sections
with the APP's real retriever -> render the training prompt -> generate with
the adapter (same precision path and sampling as training/evaluation).

Terminal:
    .venv/bin/python -m training.chat --run-name gemma12b-v5-lr1e-4
    (type a message; /reset clears history, /norag toggles retrieval, /quit exits)

Notebook:
    from training.chat import Assistant
    bot = Assistant("gemma12b-v5-lr1e-4")
    bot.ask("Habari, mnaweza kuniagizia viatu kutoka China?")
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

import torch

from training.behaviour import generate_reply
from training.config import ADAPTERS_DIR, ModelSettings
from training.kb import KnowledgeBase
from training.language import detect_language
from training.model import inference_autocast, load_base_model, match_training_precision
from training.prompts import render_system

APP_PYTHON = Path.home() / "ab-store-ai" / ".venv" / "bin" / "python"
RETRIEVE_SCRIPT = Path(__file__).resolve().parents[1] / "evaluation" / "app_retrieve_one.py"
MIN_FREE_GIB = 8.0


def app_retrieve(question: str) -> list[str]:
    """Knowledge-base refs from the app's hybrid retriever (separate Python 3.14 env)."""
    result = subprocess.run([str(APP_PYTHON), str(RETRIEVE_SCRIPT), question], cwd=APP_PYTHON.parents[2],
                            capture_output=True, text=True, timeout=120)
    if result.returncode != 0:
        raise RuntimeError(f"app retrieval failed: {result.stderr.strip()[-500:]}")
    return json.loads(result.stdout.strip().splitlines()[-1])


class Assistant:
    def __init__(self, run_name: str, use_rag: bool = True):
        from peft import PeftModel
        from transformers import AutoTokenizer

        free_gib = torch.cuda.mem_get_info()[0] / 2**30
        if free_gib < MIN_FREE_GIB:
            raise RuntimeError(f"Only {free_gib:.1f} GiB GPU memory free; is training or evaluation still running?")
        run_dir = next(iter(ADAPTERS_DIR.glob(f"*/{run_name}")), None)
        if run_dir is None:
            raise FileNotFoundError(f"No run {run_name!r} under {ADAPTERS_DIR}")
        run_config = json.loads((run_dir / "run_config.json").read_text())
        self.settings = ModelSettings.from_dict(run_config["model"])
        self.sampling = run_config.get("sampling")
        self.tokenizer = AutoTokenizer.from_pretrained(self.settings.model_path)
        base = match_training_precision(load_base_model(self.settings), self.settings)
        self.model = PeftModel.from_pretrained(base, str(run_dir / "adapter")).eval()
        self.kb = KnowledgeBase()
        self.use_rag = use_rag
        self.history: list[dict] = []
        print(f"Loaded {Path(self.settings.model_path).name} + {run_name} "
              f"({torch.cuda.memory_allocated() / 2**30:.1f} GiB GPU).")

    def reset(self):
        self.history = []

    def ask(self, message: str, language: str | None = None, show: bool = True) -> str:
        detected = detect_language(message)
        language = language or (detected if detected != "unknown" else self._last_language())
        refs = app_retrieve(message) if self.use_rag else []
        context = self.kb.render_context(refs) if refs else ""
        messages = [{"role": "system", "content": render_system(language, context)},
                    *self.history, {"role": "user", "content": message}]
        out = generate_reply(self.model, self.tokenizer, messages, seed=len(self.history),
                             autocast=inference_autocast(self.settings), sampling=self.sampling)
        self.history += [{"role": "user", "content": message}, {"role": "assistant", "content": out["text"]}]
        if show:
            print(f"[language: {language} | context: {', '.join(refs) if refs else 'none'}"
                  f"{'' if out['stopped'] else ' | DID NOT STOP'}]")
            print(out["text"])
        return out["text"]

    def _last_language(self) -> str:
        for message in reversed(self.history):
            if message["role"] == "user":
                detected = detect_language(message["content"])
                if detected != "unknown":
                    return detected
        return "en"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run-name", default="gemma12b-v5-lr1e-4")
    parser.add_argument("--no-rag", action="store_true")
    args = parser.parse_args(argv)
    bot = Assistant(args.run_name, use_rag=not args.no_rag)
    print("Type a customer message. /reset = new conversation, /norag = toggle retrieval, /quit = exit.")
    while True:
        try:
            message = input("\nCustomer> ").strip()
        except (EOFError, KeyboardInterrupt):
            return 0
        if message in ("/quit", "/exit"):
            return 0
        if message == "/reset":
            bot.reset()
            print("(new conversation)")
            continue
        if message == "/norag":
            bot.use_rag = not bot.use_rag
            print(f"(retrieval {'on' if bot.use_rag else 'off'})")
            continue
        if message:
            bot.ask(message)


if __name__ == "__main__":
    sys.exit(main())
