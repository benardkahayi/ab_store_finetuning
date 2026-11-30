"""Project paths and shared settings.

Every path can be overridden with an environment variable so the pipeline
runs from any working directory (notebook, terminal, tests).
QLoRA / LoRA / trainer settings are added in Phase 5.
"""

import os
from dataclasses import asdict, dataclass, field
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]

MODEL_PATH = Path(os.getenv("AB_MODEL_PATH", PROJECT_DIR / "models" / "Qwen3-4B-Instruct-2507"))

DATASET_DIR = PROJECT_DIR / "dataset"
RAW_DATA_DIR = DATASET_DIR / "raw"
PROCESSED_DATA_DIR = DATASET_DIR / "processed"
EVAL_DATA_DIR = DATASET_DIR / "evaluation"

ADAPTERS_DIR = PROJECT_DIR / "adapters"
LOGS_DIR = PROJECT_DIR / "logs"
REPORTS_DIR = PROJECT_DIR / "reports"

# The FastAPI app repo owns the knowledge base and the frozen benchmark.
APP_REPO_DIR = Path(os.getenv("AB_APP_REPO", Path.home() / "ab-store-ai"))
KNOWLEDGE_BASE_DIR = Path(os.getenv("AB_KB_DIR", APP_REPO_DIR / "knowledge_base"))

# Frozen 40-question benchmark: read for leakage checks and final evaluation ONLY.
BENCHMARK_PATH = Path(
    os.getenv("AB_BENCHMARK", APP_REPO_DIR / "evaluation" / "datasets" / "customer_questions.json")
)

LANGUAGES = ("en", "sw")

CATEGORIES = (
    "business",
    "sourcing",
    "ordering",
    "pricing",
    "shipping",
    "collection",
    "unknown_information",
    "clarification",
    "escalation",
    "conversation",
)

# Older labels used in v3, mapped to the categories above.
CATEGORY_ALIASES = {
    "product_sourcing": "sourcing",
    "platforms": "sourcing",
    "customer_support": "sourcing",
    "follow_up": "clarification",
}


# --------------------------------------------------------------------------
# QLoRA settings (Phase 5). Every run writes these to <run_dir>/run_config.json.
# --------------------------------------------------------------------------


@dataclass
class QuantSettings:
    load_in_4bit: bool = True
    quant_type: str = "nf4"
    double_quant: bool = True
    # "bfloat16" or "float16". The RTX 3060 (compute capability 8.6) supports
    # bf16, which has fp32's exponent range and so cannot overflow like fp16.
    # The choice is made from measurements: see reports/qlora_memory_check.md.
    compute_dtype: str = "bfloat16"


@dataclass
class LoraSettings:
    r: int = 16
    alpha: int = 32
    dropout: float = 0.05
    bias: str = "none"
    target_modules: list[str] = field(default_factory=lambda: [
        "q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj",
    ])


@dataclass
class ModelSettings:
    model_path: str = str(MODEL_PATH)
    attn_implementation: str = "sdpa"
    gradient_checkpointing: bool = True
    # Which non-quantized weights are kept in fp32 during training. Inference
    # MUST use the same rule (training.model.match_training_precision).
    #   "all"   = peft.prepare_model_for_kbit_training default (embeddings + norms)
    #   "norms" = norm weights only; spares large-vocabulary embeddings
    #             (Gemma 3: 262k x 3840 = 1.0 B params = 4 GB in fp32)
    upcast_to_fp32: str = "all"
    # Multimodal checkpoints (e.g. Gemma 3): load only the language model.
    text_only: bool = True
    quant: QuantSettings = field(default_factory=QuantSettings)
    lora: LoraSettings = field(default_factory=LoraSettings)

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "ModelSettings":
        """Rebuild the exact settings a run was trained with (run_config.json["model"])."""
        data = dict(data)
        quant = QuantSettings(**data.pop("quant", {}))
        lora = LoraSettings(**data.pop("lora", {}))
        return cls(quant=quant, lora=lora, **data)


@dataclass
class TrainSettings:
    train_file: str = str(PROCESSED_DATA_DIR / "train_v2.jsonl")
    validation_file: str = str(PROCESSED_DATA_DIR / "validation_v2.jsonl")
    max_length: int = 2048
    # Batch 1 + accumulation: batch 2 at ~1,440 tokens does not fit in 12 GB
    # because of the 151,936-way logits (reports/qlora_memory_check.md).
    per_device_batch_size: int = 1
    gradient_accumulation_steps: int = 8
    learning_rate: float = 2e-4
    lr_scheduler: str = "cosine"
    warmup: float = 0.1  # fraction of total optimizer steps
    weight_decay: float = 0.0
    max_grad_norm: float = 1.0
    epochs: float = 3.0
    max_steps: int = -1  # > 0 overrides epochs (smoke test)
    eval_every_steps: int = 0  # 0 = evaluate and save once per epoch
    logging_steps: int = 1
    save_total_limit: int = 4  # keep every epoch's checkpoint so selection can use behaviour, not only eval_loss
    seed: int = 42
    train_subset: int = 0  # > 0: use only the first N training examples (smoke test)
    validation_subset: int = 0
    # Compute logits only where labels are trained (training/loss.py). Needed for
    # large-vocabulary models (Gemma 3: 262k) to fit 12 GB; same loss and gradients.
    selective_logits: bool = False
