from transformers import AutoModelForCausalLM, AutoTokenizer
import torch
from models.registry.model_registry import get_model_metadata

# MODEL_REGISTRY = {
#     "phi": "microsoft/phi-2",
#     "tinyllama": "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
# }

_loaded_models = {}

def load_model(model_key: str):

    # If already loaded, return from cache
    if model_key in _loaded_models:
        return _loaded_models[model_key]

    # 🔥 Get metadata from registry
    metadata = get_model_metadata(model_key)

    if not metadata:
        raise ValueError(f"Model '{model_key}' not registered")

    model_name = metadata["name"]

    print(f"Loading model: {model_name}")

    tokenizer = AutoTokenizer.from_pretrained(model_name)

    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
        device_map="auto"
    )

    _loaded_models[model_key] = (tokenizer, model)

    return tokenizer, model