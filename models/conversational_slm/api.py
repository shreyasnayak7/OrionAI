from fastapi import FastAPI
from pydantic import BaseModel
from models.conversational_slm.router import route_request
import time

app = FastAPI(title="Micro-SLM Orchestration Engine")

class Request(BaseModel):
    input: str
    max_tokens: int = 120
    task: str = "general"


@app.post("/generate")
def generate_text(req: Request):
    return route_request(
        user_input=req.input,
        max_tokens=req.max_tokens,
        task=req.task
    )


@app.get("/health")
def health():
    return {"status": "smart-router-alive"}


@app.get("/benchmark")
def benchmark():
    start = time.time()

    route_request(
        user_input="Explain artificial intelligence briefly.",
        max_tokens=60,
        task="general"
    )

    end = time.time()

    return {
        "latency_seconds": round(end - start, 3)
    }
