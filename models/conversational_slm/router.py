import time
from typing import Optional

from models.conversational_slm.serve import generate
from models.conversational_slm.prompts import build_prompt
from models.conversational_slm.memory import add_message, build_context
from models.conversational_slm.logger import log_request
from models.conversational_slm.metrics import measure_latency, estimate_tokens

from models.analyzer.context_analyzer import analyze_context
from models.registry.model_registry import load_registry, update_latency
from models.composer.output_composer import stitch_outputs



# SAFETY LAYER


BLOCKED_KEYWORDS = ["kill", "hack", "bomb", "terrorist"]

def is_safe(text: str) -> bool:
    lowered = text.lower()
    return not any(word in lowered for word in BLOCKED_KEYWORDS)



# SMART CACHE (TTL Ready)


CACHE = {}
CACHE_TTL = 300  # seconds


def get_cache(key):
    item = CACHE.get(key)
    if not item:
        return None

    value, timestamp = item
    if time.time() - timestamp > CACHE_TTL:
        del CACHE[key]
        return None

    return value


def set_cache(key, value):
    CACHE[key] = (value, time.time())



# LATENCY WRAPPER


@measure_latency
def run_generation(prompt: str, model_key: str, max_tokens: int):
    return generate(prompt, model_key, max_tokens)


# SMART MODEL SELECTION (COST + LATENCY OPTIMIZED)


def select_model(analysis: dict) -> Optional[str]:
    registry = load_registry()

    domain = analysis.get("domain")
    complexity = analysis.get("complexity")
    confidence = analysis.get("domain_confidence", 0.5)

    best_model = None
    lowest_score = float("inf")

    for key, metadata in registry.items():

        if not metadata.get("enabled", True):
            continue

        latency = metadata.get("avg_latency", 1.0)
        cost = metadata.get("token_cost", 0.001)
        specialization = metadata.get("specialization", [])
        size = metadata.get("size", "medium")

        score = 0

        # If domain confidence is low, avoid heavy/specialized models
        # if confidence < 0.4 and size == "large":
        #     score += 2  # penalize large models if unsure
        if confidence > 0.8 and domain in specialization:
            score -= 2

        # Domain specialization bonus
        if domain in specialization:
            score -= 4

        # Complexity alignment
        if complexity == size:
            score -= 1

        # Penalize slow models (low latency objective)
        score += latency * 0.4

        # Penalize expensive models (cost optimization)
        score += cost * 0.6

        if score < lowest_score:
            lowest_score = score
            best_model = key

    return best_model



# FALLBACK STRATEGY


def fallback_model():
    registry = load_registry()

    # choose smallest enabled model
    smallest = None
    for key, meta in registry.items():
        if not meta.get("enabled", True):
            continue
        if meta.get("size") == "small":
            smallest = key
            break

    return smallest



# MAIN ROUTER

def route_request(
    task: str,
    user_input: str,
    model_key: Optional[str] = None,
    max_tokens: int = 120,
    session_id: str = "default"
):

    # ---------------- SAFETY ----------------
    if not is_safe(user_input):
        return {"error": "Request violates safety rules"}

    # ---------------- ANALYSIS ----------------
    analysis = analyze_context(user_input)

    # ---------------- MODEL SELECTION ----------------
    if model_key is None:
        model_key = select_model(analysis)

    if model_key is None:
        model_key = fallback_model()

    if model_key is None:
        return {"error": "No enabled models available"}

    
    # CHAT MODE
    

    if task == "chat":

        context_prompt = build_context(session_id, user_input)
        cache_key = f"{model_key}:{session_id}:{context_prompt}"

        cached = get_cache(cache_key)
        if cached:
            return {
                "response": cached,
                "cached": True,
                "mode": "chat",
                "analysis": analysis,
                "model_used": model_key
            }

        try:
            output, latency = run_generation(
                context_prompt,
                model_key,
                max_tokens
            )
        except Exception:
            model_key = fallback_model()
            output, latency = run_generation(
                context_prompt,
                model_key,
                max_tokens
            )

        add_message(session_id, "user", user_input)
        add_message(session_id, "assistant", output)

        set_cache(cache_key, output)

        update_latency(model_key, latency)

        log_request({
            "task": "chat",
            "session_id": session_id,
            "model": model_key,
            "analysis": analysis,
            "input_tokens": estimate_tokens(user_input),
            "output_tokens": estimate_tokens(output),
            "latency_seconds": latency
        })

        return {
            "response": output,
            "cached": False,
            "latency": latency,
            "mode": "chat",
            "analysis": analysis,
            "model_used": model_key
        }

        
    # STANDARD TASK MODE
    

    prompt = build_prompt(task, user_input)

    outputs = []
    latencies = []
    models_used = []

    # If HIGH complexity → run all enabled models
    if analysis["complexity"] == "high":

        registry = load_registry()

        if "tinyllama" not in registry or "phi" not in registry:
            return {"error": "Required models not available"}

        total_latency = 0
        models_used = []

        
        # Stage 1: Fast Draft
        

        draft, latency1 = run_generation(prompt, "tinyllama", 80)
        update_latency("tinyllama", latency1)

        total_latency += latency1
        models_used.append("tinyllama")

        # Preserve context state
        extended_prompt = prompt + "\n\nDraft Answer:\n" + draft + "\n\nRefine and expand:\n"

        
        # Stage 2: Deep Refinement
        

        refined, latency2 = run_generation(extended_prompt, "phi", 120)
        update_latency("phi", latency2)

        total_latency += latency2
        models_used.append("phi")

        final_output = stitch_outputs([draft, refined])

        return {
            "response": final_output,
            "cached": False,
            "latency": round(total_latency, 3),
            "mode": "standard",
            "analysis": analysis,
            "models_used": models_used
        }


    # ---------------- LOW / MEDIUM → single model ----------------

    cache_key = f"{model_key}:{task}:{user_input}"
    cached = get_cache(cache_key)

    if cached:
        return {
            "response": cached,
            "cached": True,
            "mode": "standard",
            "analysis": analysis,
            "models_used": model_key
        }

    try:
        output, latency = run_generation(
            prompt,
            model_key,
            max_tokens
        )
    except Exception:
        model_key = fallback_model()
        output, latency = run_generation(
            prompt,
            model_key,
            max_tokens
        )

    output = output.strip()

    set_cache(cache_key, output)
    update_latency(model_key, latency)

    return {
        "response": output,
        "cached": False,
        "latency": latency,
        "mode": "standard",
        "analysis": analysis,
        "models_used": model_key
    }

