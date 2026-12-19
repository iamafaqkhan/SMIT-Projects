from fastapi import FastAPI
from pydantic import BaseModel

from app.tools import search_doctors, get_available_slots, read_json
from app.assistant import chat_with_assistant

from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request
from pathlib import Path

app = FastAPI(
    title="Healthcare AI Assistant",
    version="1.0.0"
)


BASE_DIR = Path(__file__).resolve().parent.parent

app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "static"),
    name="static"
)

templates = Jinja2Templates(
    directory=BASE_DIR / "templates"
)

class ChatRequest(BaseModel):
    message: str
    session_id: str


@app.get("/")
def home():
    return {
        "message": "Healthcare AI Assistant API is running"
    }


@app.get("/doctors")
def doctors(specialization: str):
    return {
        "doctors": search_doctors(specialization)
    }


@app.get("/slots/{doctor_id}")
def available_slots(doctor_id: int):
    return {
        "slots": get_available_slots(doctor_id)
    }


@app.post("/chat")
def chat(data: ChatRequest):
    response = chat_with_assistant(
        data.message,
        data.session_id
    )

    doctors = []

    if "doctor" in data.message.lower() or "cardiology" in data.message.lower():
        doctors = read_json("doctors.json")

        doctors = [
            doctor for doctor in doctors
            if doctor["available"]
        ]

    return {
        "response": response,
        "doctors": doctors
    }

@app.get("/ui")
def frontend(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )

@app.get("/all-doctors")
def get_all_doctors():
    doctors = read_json("doctors.json")

    available_doctors = [
        doctor for doctor in doctors
        if doctor["available"]
    ]

    return {"doctors": available_doctors}