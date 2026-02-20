import json
import os

REGISTRY_PATH = os.path.join(
    os.path.dirname(__file__),
    "models.json"
)

def load_registry():
    with open(REGISTRY_PATH, "r") as f:
        return json.load(f)

def save_registry(data):
    with open(REGISTRY_PATH, "w") as f:
        json.dump(data, f, indent=4)

def register_model(key, metadata):
    data = load_registry()
    data[key] = metadata
    save_registry(data)

def remove_model(key):
    data = load_registry()
    if key in data:
        del data[key]
        save_registry(data)

def update_latency(key, new_latency):
    data = load_registry()
    if key in data:
        old = data[key]["avg_latency"]
        data[key]["avg_latency"] = (
            (old + new_latency) / 2 if old else new_latency
        )
        save_registry(data)

def get_model_metadata(key):
    data = load_registry()
    return data.get(key)
