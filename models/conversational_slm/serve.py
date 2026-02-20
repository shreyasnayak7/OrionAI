import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

# -------------------------
# MODEL REGISTRY
# -------------------------

MODEL_PATHS = {
    "tinyllama": "TinyLlama/TinyLlama-1.1B-Chat-v1.0",
    "phi": "microsoft/phi-2",
    "mistral": "mistralai/Mistral-7B-Instruct-v0.1"
}

# Cache loaded models
LOADED_MODELS = {}
LOADED_TOKENIZERS = {}


# -------------------------
# LOAD MODEL
# -------------------------

def load_model(model_key: str):
    if model_key in LOADED_MODELS:
        return LOADED_MODELS[model_key], LOADED_TOKENIZERS[model_key]

    model_name = MODEL_PATHS[model_key]

    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32
    )

    model.eval()

    LOADED_MODELS[model_key] = model
    LOADED_TOKENIZERS[model_key] = tokenizer

    return model, tokenizer


# -------------------------
# SAFE GENERATION
# -------------------------

def generate(prompt: str, model_key: str, max_tokens: int = 120):

    model, tokenizer = load_model(model_key)

    inputs = tokenizer(prompt, return_tensors="pt")

    if torch.cuda.is_available():
        inputs = {k: v.cuda() for k, v in inputs.items()}
        model = model.cuda()

    with torch.no_grad():
        output = model.generate(
            **inputs,
            max_new_tokens=max_tokens,
            do_sample=True,
            temperature=0.7,
            eos_token_id=tokenizer.eos_token_id
        )


    decoded = tokenizer.decode(output[0], skip_special_tokens=True)

    # -------------------------
    # CLEAN OUTPUT
    # -------------------------

    # Remove original prompt
    generated_text = decoded[len(prompt):]

    # Stop at fake conversation continuation
    stop_tokens = ["USER:", "ASSISTANT:"]

    for token in stop_tokens:
        if token in generated_text:
            generated_text = generated_text.split(token)[0]

    return generated_text.strip()
