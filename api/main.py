# from fastapi import FastAPI

# app = FastAPI()

# @app.get("/")
# def health():
#     return {"status": "orchestrator running"}

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from models.conversational_slm.router import route_request  # adjust import if needed

# ---------------------------------------------------
# APP INIT
# ---------------------------------------------------

app = FastAPI(title="AI Orchestration System")

# Static + Templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


# ---------------------------------------------------
# REQUEST SCHEMA
# ---------------------------------------------------

class GenerateRequest(BaseModel):
    prompt: str
    task: str = "standard"
    session_id: str = "default"
    max_tokens: int = 120


# ---------------------------------------------------
# UI ROUTE
# ---------------------------------------------------

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {"request": request}
    )


# ---------------------------------------------------
# GENERATION ENDPOINT
# ---------------------------------------------------

@app.post("/generate")
async def generate_text(request: GenerateRequest):

    try:
        result = route_request(
            task=request.task,
            user_input=request.prompt,
            session_id=request.session_id,
            max_tokens=request.max_tokens
        )

        return JSONResponse(result)

    except Exception as e:
        return JSONResponse(
            {"error": str(e)},
            status_code=500
        )
