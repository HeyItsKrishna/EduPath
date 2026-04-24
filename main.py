import os
import uuid
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from edupath_agent.agent import root_agent

session_service = InMemorySessionService()
APP_NAME = "edupath_agent"
runner = Runner(agent=root_agent, app_name=APP_NAME, session_service=session_service)

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("EduPath server started")
    yield

app = FastAPI(title="EduPath API", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class GenerateRequest(BaseModel):
    goal: str
    level: str = "beginner"
    duration_weeks: int = 3
    daily_hours: str = "2 hours"
    user_id: str = "user"
    session_id: str | None = None

class GenerateResponse(BaseModel):
    session_id: str
    result: str

@app.get("/health")
async def health():
    return {"status": "ok", "agent": APP_NAME}

@app.post("/generate", response_model=GenerateResponse)
async def generate(req: GenerateRequest):
    session_id = req.session_id or str(uuid.uuid4())
    await session_service.create_session(app_name=APP_NAME, user_id=req.user_id, session_id=session_id)
    prompt = (
        f"I want to learn: {req.goal}\n\n"
        f"Duration: {req.duration_weeks} week{'s' if req.duration_weeks > 1 else ''}\n"
        f"Experience level: {req.level}\n"
        f"Daily study time: {req.daily_hours}\n\n"
        "Please create a complete structured curriculum and a detailed day-by-day study schedule for this."
    )
    message = types.Content(role="user", parts=[types.Part(text=prompt)])
    final_text = ""
    try:
        async for event in runner.run_async(user_id=req.user_id, session_id=session_id, new_message=message):
            if event.is_final_response():
                for part in event.content.parts:
                    if hasattr(part, "text") and part.text:
                        final_text += part.text
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    if not final_text:
        raise HTTPException(status_code=500, detail="Agent returned no content")
    return GenerateResponse(session_id=session_id, result=final_text)

app.mount("/", StaticFiles(directory="static", html=True), name="static")
