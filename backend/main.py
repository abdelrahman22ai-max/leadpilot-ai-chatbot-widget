import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

# Import database, chat, and lead modules
from backend.database import init_db, save_lead
from backend.lead_capture import process_chat_message
from backend.emailer import send_lead_notification

# Initialize FastAPI App
app = FastAPI(title="LeadPilot AI API", version="1.0.0")

# Enable CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request and Response models
class ChatRequest(BaseModel):
    business_id: str = Field(..., example="demo")
    message: str = Field(..., example="What are your hours?")
    session_id: str = Field(..., example="session-12345")

class ChatResponse(BaseModel):
    reply: str
    lead_capture: bool

class LeadRequest(BaseModel):
    business_id: str = Field(..., example="demo")
    name: str = Field(..., example="Sarah")
    email_or_phone: str = Field(..., example="sarah@email.com")
    service_needed: str = Field(..., example="Teeth Whitening")
    message: str = Field("", example="Interested in booking teeth whitening next week.")

# Startup database initialization
@app.on_event("startup")
def on_startup():
    init_db()
    print("Database initialized successfully.")

# Health check endpoint
@app.get("/health")
def health_check():
    return {"status": "ok", "app": "LeadPilot AI API"}

# Conversational chat endpoint
@app.post("/api/chat", response_model=ChatResponse)
def api_chat(payload: ChatRequest):
    try:
        reply, lead_capture = process_chat_message(
            business_id=payload.business_id,
            session_id=payload.session_id,
            message=payload.message
        )
        return ChatResponse(reply=reply, lead_capture=lead_capture)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Direct lead form capture endpoint
@app.post("/api/lead")
def api_lead(payload: LeadRequest):
    try:
        lead_id = save_lead(
            business_id=payload.business_id,
            name=payload.name,
            email_or_phone=payload.email_or_phone,
            service_needed=payload.service_needed,
            message=payload.message
        )
        
        # Prepare lead dictionary for notifications
        lead_data = {
            "id": lead_id,
            "business_id": payload.business_id,
            "name": payload.name,
            "email_or_phone": payload.email_or_phone,
            "service_needed": payload.service_needed,
            "message": payload.message,
        }
        
        # Dispatch notification logs / SMTP email
        send_lead_notification(lead_data)
        
        return {"status": "success", "lead_id": lead_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Dynamically resolve and mount static files directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC_DIR = os.path.join(BASE_DIR, "static")

if not os.path.exists(STATIC_DIR):
    os.makedirs(STATIC_DIR)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
print(f"Static files mounted from: {STATIC_DIR}")
