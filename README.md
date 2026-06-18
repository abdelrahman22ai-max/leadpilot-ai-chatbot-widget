# LeadPilot AI - Local AI Lead-Capture Chatbot Widget

LeadPilot AI is a local, self-contained MVP of an AI-powered lead-capture chatbot widget designed for local business websites. This implementation features a demo website for **BrightSmile Dental Clinic**, demonstrating how the widget answers patient questions using a local markdown-based knowledge profile and dynamically captures customer leads (booking details and contact info).

Captured leads are automatically stored in a local SQLite database and printed/logged directly to the terminal console (with SMTP hooks ready for production emails).

## Features

1. **Rule-Based Local RAG**: The bot answers questions about services, prices, opening hours, location, and booking directly from a structured Markdown profile without calling external paid APIs.
2. **Conversational Lead Capture**: A dynamic state machine on the backend detects when a visitor wants to book an appointment or check a price, guiding them through a natural chat flow to collect their Name, Contact Information, and Service.
3. **Interactive Inline Lead Form**: Inside the chat window, users can trigger or click "Book Appointment" to fill in a premium card-style lead form directly.
4. **Isolated Widget Script**: The widget compiles into a single Javascript file (`widget.js`) and CSS file (`widget.css`) that can be embedded on any host page with a simple `<script>` tag.
5. **No Domain/Paid Hosting Needed**: Runs completely locally on `localhost`.


---

## Screenshots

### 1. Landing Page
![Landing Page](assets/screenshots/01-home-page.png)

### 2. Chatbot Confirmation
![Chatbot Confirmation](assets/screenshots/02-chatbot-confirmation.png)

### 3. Conversational Lead Capture
![Lead Capture Flow](assets/screenshots/03-chatbot-lead-capture-flow.png)

### 4. Inline Lead Form
![Lead Form](assets/screenshots/04-lead-form.png)

### 5. Lead Form Dropdown
![Lead Form Dropdown](assets/screenshots/05-lead-form-dropdown.png)

### 6. Lead Form With Chat
![Lead Form With Chat](assets/screenshots/06-lead-form-with-chat.png)

### 7. Chatbot Contact Flow
![Chatbot Contact Flow](assets/screenshots/07-chatbot-contact-flow.png)

### 8. Services and Pricing Section
![Services and Pricing](assets/screenshots/08-services-pricing-section.png)

### 9. Contact Section
![Contact Section](assets/screenshots/09-contact-section.png)

---

## Tech Stack

* **Backend**: Python FastAPI, SQLite (for lead storage)
* **Frontend**: Vanilla HTML5, Vanilla CSS3 (custom styling), Vanilla JavaScript
* **Dependencies**: `fastapi`, `uvicorn`, `python-dotenv`, `pydantic`

---

## Project Structure

```
leadpilot-ai/
├── backend/
│   ├── main.py            # FastAPI entry point, CORS configuration & routes
│   ├── chat_engine.py     # Local Markdown RAG parsing & keyword matching
│   ├── lead_capture.py    # Conversational state manager & lead database saver
│   ├── database.py        # SQLite connection, schema, and queries
│   └── emailer.py         # Terminal logging fallback & SMTP email dispatcher
├── data/
│   └── businesses/
│       └── demo/
│           └── business_profile.md  # BrightSmile Dental Clinic profile data
├── static/
│   ├── demo.html          # Main BrightSmile fake landing page
│   ├── widget.js          # Main embed script (dynamically injects chatbot elements)
│   └── widget.css         # Self-contained chatbot widget styles (isolated)
├── leads.db               # Local SQLite database (created automatically on startup)
├── requirements.txt       # Project dependencies
├── .env.example           # Environment template (SMTP keys)
└── README.md              # Documentation
```

---

## Installation & Setup

### 1. Prerequisites
Ensure you have Python 3.8 or higher installed on your system.

### 2. Clone/Navigate to the Directory
Open your terminal and navigate to the project directory:
```bash
cd leadpilot-ai
```

### 3. Install Dependencies
Create a virtual environment (optional but recommended) and install requirements:
```bash
# Create virtual env
python3 -m venv venv
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

---

## How to Run

Start the FastAPI application using `uvicorn`:
```bash
uvicorn backend.main:app --reload
```

You will see logs indicating the database was initialized and the server is running:
```
Database initialized successfully.
Static files mounted from: /Users/abdelrahmanhatem/Desktop/AI_Agency/Projects/untitled folder/leadpilot-ai/static
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

---

## How to Test the Demo Page & Chatbot

### 1. Open the Landing Page
Visit the dental clinic landing page in your browser:
[http://localhost:8000/static/demo.html](http://localhost:8000/static/demo.html)

### 2. Chat Widget Interactions
* **Toggle Open/Close**: Click the orange/teal floating chat button in the bottom-right corner to expand or collapse the window.
* **Quick Action Chips**: Click on the chips at the bottom of the chat window:
  - **Services**, **Prices**, or **Opening Hours** will trigger automatic queries to the Local RAG and output the exact text from the markdown profile.
  - **Book Appointment** will inject the **Inline Lead Form Card** inside the chat. Fill it out and click "Send Request" to test form capture.
* **Q&A Matching**: Type free-form questions in the input field:
  - *"Where are you guys located?"* (matches Location)
  - *"How much is teeth whitening?"* (matches Prices/Services)
  - *"Are you open on Saturdays?"* (matches Opening Hours)
* **Conversational Lead Capture**: 
  1. Type *"I want to book an appointment"* or *"I'm interested in checkup"* in the chat input.
  2. The bot will reply: *"Sure, I can help with that. What is your name?"*
  3. Walk through the conversational steps typing details one by one (Name -> Phone/Email -> Service).
  4. The bot will finish with: *"Perfect. I have saved your request..."*

---

## Where Leads are Saved

Captured leads are persisted in a local SQLite file: `leadpilot-ai/leads.db`.

### 1. Viewing Leads in the Terminal
Whenever a lead is completed, a formatted block prints immediately to your uvicorn terminal console:
```
============================================================
              ✉️ NEW LEAD CAPTURED ✉️
============================================================
Business ID:    demo
Lead ID:        1
Name:           Sarah
Contact:        sarah@email.com
Service:        Teeth Whitening
Message:        Captured via chatbot conversation
Timestamp:      2026-06-14 01:23:45
============================================================
```

### 2. Reading SQLite Database
You can query the database directly using any SQLite viewer or the command line:
```bash
sqlite3 leads.db "SELECT * FROM leads;"
```

---

## Customizing the Business Profile

You can modify the chatbot's knowledge by changing the Markdown file at:
`data/businesses/demo/business_profile.md`

Any header prefixed with `## ` represents a topic section (e.g. `## Services`, `## Prices`, `## Opening Hours`). The keyword matching in `backend/chat_engine.py` maps user input keywords to these headers. If you add or edit information under those headers, the bot will immediately start returning the updated info.

---

## How the Widget Embed Script Works

To include this chatbot on any other page of your web application, add the following script tag before the closing `</body>` tag:

```html
<script src="http://localhost:8000/static/widget.js" data-business-id="demo"></script>
```

When the page loads, `widget.js`:
1. Reads `data-business-id` (e.g., `"demo"`).
2. Dynamically pulls and appends the widget CSS (`widget.css`) to the document's `<head>`.
3. Injects the widget container, trigger button, and hidden chat window into the `<body>`.
4. Establishes fetch-based POST calls to `http://localhost:8000/api/chat` and `http://localhost:8000/api/lead`.
