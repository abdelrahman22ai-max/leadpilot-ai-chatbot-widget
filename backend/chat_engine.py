import os
import re

# Keyword mapping to business profile sections
SECTION_KEYWORDS = {
    "services": [
        "service", "checkup", "cleaning", "whitening", "implant", "emergency", 
        "invisalign", "offer", "treatment", "teeth", "care", "consultation", "do you do"
    ],
    "prices": [
        "price", "cost", "charge", "fee", "how much", "starts", "£", "payment", 
        "expensive", "cheap", "rates"
    ],
    "opening hours": [
        "hour", "open", "close", "time", "when", "saturday", "sunday", 
        "weekday", "mon", "fri", "sat", "days", "schedule"
    ],
    "location": [
        "location", "address", "where", "street", "london", "map", "find you", 
        "direction", "locate", "situated", "map", "directions"
    ],
    "contact info": [
        "contact", "email", "phone", "number", "call", "write to", "reach", 
        "hello", "support", "speak", "message", "details"
    ],
    "booking information": [
        "book", "appointment", "consultation", "schedule", "reserve", "slot", 
        "visit", "meeting", "register"
    ]
}

def get_profile_path(business_id: str) -> str:
    """Returns the path to the business profile markdown file."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_dir, "data", "businesses", business_id, "business_profile.md")

def parse_profile(profile_path: str) -> dict:
    """Parses a markdown profile into a dictionary of sections mapped by lowercased headers."""
    if not os.path.exists(profile_path):
        print(f"Warning: Profile path not found: {profile_path}")
        return {}

    with open(profile_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Match lines like "## Services" or "# Services"
    pattern = r'^##?\s+(.+)$'
    sections = {}
    current_header = None
    current_lines = []

    for line in content.splitlines():
        match = re.match(pattern, line)
        if match:
            # Save the previous section
            if current_header:
                sections[current_header.lower().strip()] = "\n".join(current_lines).strip()
            current_header = match.group(1).strip()
            current_lines = []
        else:
            current_lines.append(line)
            
    # Save the last section
    if current_header:
        sections[current_header.lower().strip()] = "\n".join(current_lines).strip()

    return sections

def query_chat_engine(business_id: str, message: str) -> str:
    """Queries the business profile to find the most relevant response for the user's message."""
    profile_path = get_profile_path(business_id)
    sections = parse_profile(profile_path)
    
    if not sections:
        return ("I'm sorry, I couldn't load the clinic profile. "
                "How can I help you today?")

    message_lower = message.lower()
    
    # Calculate matching score for each section based on keyword hits
    scores = {}
    for section_key, keywords in SECTION_KEYWORDS.items():
        score = 0
        for kw in keywords:
            if kw in message_lower:
                score += 1
        scores[section_key] = score
        
    # Find the section with the highest score
    best_section = None
    max_score = 0
    for section, score in scores.items():
        if score > max_score:
            max_score = score
            best_section = section

    # Return the section content if we have a match
    if best_section and best_section in sections:
        return sections[best_section]
        
    # Fallback message
    return ("I can help with services, prices, opening hours, location, or booking. "
            "Would you like to leave your contact details?")
