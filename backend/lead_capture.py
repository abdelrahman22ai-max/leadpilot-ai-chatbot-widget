import re
from typing import Dict, Tuple
from backend.chat_engine import query_chat_engine
from backend.database import save_lead
from backend.emailer import send_lead_notification

# List of keywords indicating lead/booking intent
LEAD_INTENT_KEYWORDS = [
    "book", "appointment", "consultation", "price", "quote", 
    "call me", "contact me", "interested", "i want", "need service",
    "schedule", "visit", "sign up", "reserve"
]

# Simple in-memory session store
# Key: session_id, Value: Dict containing state and lead_data
SESSIONS: Dict[str, dict] = {}

def get_or_create_session(session_id: str) -> dict:
    """Retrieves an existing session or initializes a new one."""
    if session_id not in SESSIONS:
        SESSIONS[session_id] = {
            "state": "NORMAL",  # States: NORMAL, COLLECTING_NAME, COLLECTING_CONTACT, COLLECTING_SERVICE
            "lead_data": {
                "name": "",
                "email_or_phone": "",
                "service_needed": "",
                "message": "Captured via chatbot conversation"
            }
        }
    return SESSIONS[session_id]

def reset_session(session_id: str):
    """Resets session back to NORMAL state."""
    if session_id in SESSIONS:
        SESSIONS[session_id] = {
            "state": "NORMAL",
            "lead_data": {
                "name": "",
                "email_or_phone": "",
                "service_needed": "",
                "message": "Captured via chatbot conversation"
            }
        }

def has_lead_intent(message: str) -> bool:
    """Checks if the user's message matches any of the lead/booking intent keywords."""
    msg_lower = message.lower()
    for kw in LEAD_INTENT_KEYWORDS:
        if kw in msg_lower:
            return True
    return False

def process_chat_message(business_id: str, session_id: str, message: str) -> Tuple[str, bool]:
    """Processes a message through the state machine.
    
    Returns:
        Tuple[str, bool]: (bot_reply, lead_capture_active)
    """
    session = get_or_create_session(session_id)
    state = session["state"]
    lead_data = session["lead_data"]
    
    clean_msg = message.strip()
    msg_lower = clean_msg.lower()
    
    # Graceful escape hatch
    if msg_lower in ["cancel", "exit", "reset", "stop"]:
        reset_session(session_id)
        return "I've cancelled the registration process. How else can I help you today?", False

    if state == "NORMAL":
        if has_lead_intent(clean_msg):
            # Transition to name collection
            session["state"] = "COLLECTING_NAME"
            
            # Pre-fill service if they mentioned one of the primary ones
            services = ["whitening", "checkup", "cleaning", "implant", "emergency", "invisalign"]
            for s in services:
                if s in msg_lower:
                    if s == "whitening":
                        lead_data["service_needed"] = "Teeth Whitening"
                    elif s == "checkup":
                        lead_data["service_needed"] = "General Checkup"
                    elif s == "cleaning":
                        lead_data["service_needed"] = "Teeth Cleaning"
                    elif s == "implant":
                        lead_data["service_needed"] = "Dental Implants"
                    elif s == "emergency":
                        lead_data["service_needed"] = "Emergency Dental Care"
                    elif s == "invisalign":
                        lead_data["service_needed"] = "Invisalign Consultation"
                    break
                    
            return "Sure, I can help with that. What is your name?", True
        else:
            # Simple Q&A RAG matching
            reply = query_chat_engine(business_id, clean_msg)
            return reply, False

    elif state == "COLLECTING_NAME":
        lead_data["name"] = clean_msg
        session["state"] = "COLLECTING_CONTACT"
        return f"Thanks {clean_msg}. What is the best phone number or email to contact you?", True

    elif state == "COLLECTING_CONTACT":
        lead_data["email_or_phone"] = clean_msg
        session["state"] = "COLLECTING_SERVICE"
        
        # If we already extracted a service from the first message, let's pre-populate the prompt
        default_prompt = "Great. What service are you interested in?"
        if lead_data["service_needed"]:
            default_prompt = f"Great. What service are you interested in? (Default: {lead_data['service_needed']})"
        return default_prompt, True

    elif state == "COLLECTING_SERVICE":
        # If user pressed enter/submitted empty and we have a default service, use it
        if not clean_msg and lead_data["service_needed"]:
            pass # Keep default
        else:
            lead_data["service_needed"] = clean_msg
            
        # Complete the capture process
        try:
            lead_id = save_lead(
                business_id=business_id,
                name=lead_data["name"],
                email_or_phone=lead_data["email_or_phone"],
                service_needed=lead_data["service_needed"],
                message=lead_data["message"]
            )
            # Add database generated ID to lead data for emailer
            lead_data["id"] = lead_id
            lead_data["business_id"] = business_id
            
            # Send notification (console print + SMTP if configured)
            send_lead_notification(lead_data)
        except Exception as e:
            print(f"ERROR saving lead: {e}")
            
        # Reset state back to NORMAL
        reset_session(session_id)
        
        return "Perfect. I have saved your request. The clinic team will contact you soon.", False

    # Default fallback safety
    reset_session(session_id)
    return "Something went wrong in the chat session. Let's start over. How can I help you?", False
