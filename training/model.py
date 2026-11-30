"""Load a chat model (Qwen3, Gemma 3, ...) in 4-bit and attach LoRA adapters.

    load_base_model()      4-bit NF4 base model (training and serving)
    prepare_for_training() k-bit prep + gradient checkpointing + LoRA
    load_for_inference()   base model + a saved adapter (Phase 9)
"""

import torch

from training.config import ModelSettings

DTYPES = {"bfloat16": torch.bfloat16, "float16": torch.float16}


def compute_dtype(settings: ModelSettings) -> torch.dtype:
    name = settings.quant.compute_dtype
    if name not in DTYPES:
        raise ValueError(f"compute_dtype must be one of {list(DTYPES)}, got {name!r}")
    if DTYPES[name] is torch.bfloat16 and not torch.cuda.is_bf16_supported():
        raise RuntimeError("This GPU does not support bfloat16; set compute_dtype='float16'")
    return DTYPES[name]


def quantization_config(settings: ModelSettings):
    from transformers import BitsAndBytesConfig

    q = settings.quant
    return BitsAndBytesConfig(
        load_in_4bit=q.load_in_4bit,
        bnb_4bit_quant_type=q.quant_type,
        bnb_4bit_use_double_quant=q.double_quant,
        bnb_4bit_compute_dtype=compute_dtype(settings),
    )


# Multimodal checkpoints store the language model under this prefix; the
# text-only class expects "model.". Without the mapping every weight is
# silently re-initialised at random (found while testing Gemma 3).
TEXT_ONLY_KEY_MAPPING = {r"^language_model\.model\.": "model."}


def load_base_model(settings: ModelSettings | None = None):
    from transformers import AutoConfig, AutoModelForCausalLM

    settings = settings or ModelSettings()
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA is required for 4-bit QLoRA")
    kwargs = dict(
        quantization_config=quantization_config(settings),
        dtype=compute_dtype(settings),
        device_map={"": 0},  # whole model on GPU 0; no CPU offload
        attn_implementation=settings.attn_implementation,
        output_loading_info=True,
    )
    config = AutoConfig.from_pretrained(settings.model_path)
    if settings.text_only and getattr(config, "text_config", None) is not None:
        kwargs.update(config=config.text_config, key_mapping=TEXT_ONLY_KEY_MAPPING)
    model, info = AutoModelForCausalLM.from_pretrained(settings.model_path, **kwargs)
    missing = [k for k in info["missing_keys"] if k != "lm_head.weight" or not getattr(model.config, "tie_word_embeddings", False)]
    if missing:
        raise RuntimeError(f"{len(missing)} weights missing from {settings.model_path} (would be random): {sorted(missing)[:5]}")
    return model


def lora_config(settings: ModelSettings):
    from peft import LoraConfig

    lora = settings.lora
    return LoraConfig(
        r=lora.r,
        lora_alpha=lora.alpha,
        lora_dropout=lora.dropout,
        bias=lora.bias,
        target_modules=list(lora.target_modules),
        task_type="CAUSAL_LM",
    )


def _should_upcast(name: str, param, rule: str) -> bool:
    if param.dtype not in (torch.float16, torch.bfloat16) or param.__class__.__name__ == "Params4bit":
        return False
    if rule == "all":
        return True
    if rule == "norms":
        return "norm" in name
    raise ValueError(f"upcast_to_fp32 must be 'all' or 'norms', got {rule!r}")


def prepare_for_training(model, settings: ModelSettings | None = None):
    from peft import get_peft_model, prepare_model_for_kbit_training

    settings = settings or ModelSettings()
    if settings.upcast_to_fp32 == "all":
        model = prepare_model_for_kbit_training(
            model,
            use_gradient_checkpointing=settings.gradient_checkpointing,
            # Non-reentrant checkpointing works with frozen inputs and PEFT.
            activation_checkpointing_kwargs={"use_reentrant": False},
        )
    else:
        # Same steps as prepare_model_for_kbit_training, but only norms go to fp32.
        for param in model.parameters():
            param.requires_grad = False
        match_training_precision(model, settings)
        if settings.gradient_checkpointing:
            enable = getattr(model, "activation_checkpointing_enable", None) or model.gradient_checkpointing_enable
            kwarg = "activation_checkpointing_kwargs" if hasattr(model, "activation_checkpointing_enable") else "gradient_checkpointing_kwargs"
            enable(**{kwarg: {"use_reentrant": False}})
        torch.cuda.empty_cache()
    model.config.use_cache = False  # the KV cache is useless (and wasteful) during training
    model = get_peft_model(model, lora_config(settings))
    return model


def trainable_parameters(model) -> dict:
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    # 4-bit weights are packed two per byte: count logical parameters.
    total = sum(p.numel() * (2 if p.__class__.__name__ == "Params4bit" else 1) for p in model.parameters())
    return {"trainable": trainable, "total": total, "trainable_percent": round(100 * trainable / total, 3)}


def match_training_precision(model, settings: ModelSettings | None = None):
    """Upcast non-quantized weights to fp32 exactly as training did
    (settings.upcast_to_fp32). Without this the served model differs
    numerically from the trained one (Phase 6 finding: up to 1.75 logits
    difference and a changed top-1 token)."""
    rule = (settings or ModelSettings()).upcast_to_fp32
    for name, param in model.named_parameters():
        if _should_upcast(name, param, rule):
            param.data = param.data.to(torch.float32)
    return model


def inference_autocast(settings: ModelSettings | None = None):
    """Training ran under Accelerate's mixed-precision autocast; run inference
    under the same autocast so outputs match the trained model bit for bit."""
    return torch.autocast("cuda", dtype=compute_dtype(settings or ModelSettings()))


def load_for_inference(adapter_dir: str, settings: ModelSettings | None = None):
    """Base model + LoRA adapter, numerically identical to the training run.
    Call the model inside `with inference_autocast():`."""
    from peft import PeftModel

    base = match_training_precision(load_base_model(settings), settings)
    model = PeftModel.from_pretrained(base, adapter_dir)
    model.eval()
    model.config.use_cache = True
    return model
