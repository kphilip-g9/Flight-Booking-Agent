from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from agent.agent import run_agent

app = FastAPI(
    title="Flight Booking Agent",
    description="A simple single-agent flight search and simulated booking application",
    version="1.0.0",
)

class ChatRequest(BaseModel):
    message: str

@app.get("/")
def home():
    return {"message": "Flight Booking Agent is running. Visit /docs to try it."}

@app.post("/chat")
def chat(request: ChatRequest):
    try:
        return run_agent(request.message)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
