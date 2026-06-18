import os
import sys

# Ensure backend modules can be imported
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from backend.chat_engine import parse_profile, query_chat_engine, get_profile_path
from backend.lead_capture import process_chat_message, SESSIONS, reset_session
from backend.database import init_db, get_all_leads

def test_rag_parser():
    print("--- Testing Markdown Profile RAG Parser ---")
    profile_path = get_profile_path("demo")
    print(f"Loading profile from: {profile_path}")
    
    sections = parse_profile(profile_path)
    print("Parsed sections keys:", list(sections.keys()))
    
    assert "services" in sections, "Failed to parse 'services' section"
    assert "prices" in sections, "Failed to parse 'prices' section"
    assert "opening hours" in sections, "Failed to parse 'opening hours' section"
    
    print("✅ RAG Markdown Parser parsed sections successfully.")

def test_chat_queries():
    print("\n--- Testing Q&A Keyword Queries ---")
    
    # Query opening hours
    reply1, _ = process_chat_message("demo", "test-session", "What are your opening hours?")
    print("Q: What are your opening hours?")
    print(f"A:\n{reply1}\n")
    assert "Monday to Friday" in reply1, "RAG failed to match opening hours"
    
    # Query prices
    reply2, _ = process_chat_message("demo", "test-session", "How much does whitening cost?")
    print("Q: How much does whitening cost?")
    print(f"A:\n{reply2}\n")
    assert "£250" in reply2, "RAG failed to match prices"
    
    # Query fallback
    reply3, _ = process_chat_message("demo", "test-session", "Tell me a joke")
    print("Q: Tell me a joke")
    print(f"A:\n{reply3}\n")
    assert "Would you like to leave your contact details?" in reply3, "Fallback did not fire correctly"
    
    print("✅ Chat queries matched correctly.")

def test_conversational_state_machine():
    print("\n--- Testing Conversational Lead Capture State Machine ---")
    session_id = "test-lead-session"
    reset_session(session_id)
    
    # 1. Trigger lead intent
    reply, is_active = process_chat_message("demo", session_id, "I want to book teeth whitening")
    print("Visitor: I want to book teeth whitening")
    print("Bot:", reply)
    print("Lead Capture Active:", is_active)
    assert is_active == True, "Failed to activate lead capture"
    assert "name" in reply.lower(), "Failed to ask for name"
    
    # 2. Provide name
    reply, is_active = process_chat_message("demo", session_id, "Sarah")
    print("Visitor: Sarah")
    print("Bot:", reply)
    print("Lead Capture Active:", is_active)
    assert is_active == True, "Lead capture should remain active"
    assert "phone number or email" in reply.lower(), "Failed to ask for contact info"
    
    # 3. Provide contact details
    reply, is_active = process_chat_message("demo", session_id, "sarah@email.com")
    print("Visitor: sarah@email.com")
    print("Bot:", reply)
    print("Lead Capture Active:", is_active)
    assert is_active == True, "Lead capture should remain active"
    assert "service" in reply.lower(), "Failed to ask for service"
    
    # 4. Provide service
    reply, is_active = process_chat_message("demo", session_id, "Teeth Whitening")
    print("Visitor: Teeth Whitening")
    print("Bot:", reply)
    print("Lead Capture Active:", is_active)
    assert is_active == False, "Lead capture should be complete and inactive"
    assert "saved" in reply.lower(), "Failed to confirm saved request"
    
    # 5. Check if lead exists in database
    leads = get_all_leads()
    print("Current leads in database:")
    for l in leads:
        if l['name'] == 'Sarah':
            print(f"- Lead found: ID {l['id']}, Name {l['name']}, Contact {l['email_or_phone']}, Service {l['service_needed']}")
            assert l['email_or_phone'] == 'sarah@email.com', "Incorrect contact in saved lead"
            assert l['service_needed'] == 'Teeth Whitening', "Incorrect service in saved lead"
            break
    else:
        raise AssertionError("Saved lead not found in database")
        
    print("✅ Conversational state machine transitions verified and lead saved successfully.")

if __name__ == "__main__":
    init_db()
    test_rag_parser()
    test_chat_queries()
    test_conversational_state_machine()
    print("\n🎉 ALL TESTS PASSED SUCCESSFULLY! 🎉")
