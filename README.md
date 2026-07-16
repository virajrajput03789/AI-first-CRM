# AI-First CRM: HCP Module "Log Interaction Screen"

This is an AI-first CRM module for pharmaceutical field representatives to log interactions with Healthcare Professionals (HCPs). It features a standard structured form alongside an intelligent LangGraph-powered chat assistant that can parse natural language to auto-populate the form, edit interactions, and proactively suggest follow-ups.

## Architecture

The application is built using a modern full-stack architecture:

- **Frontend**: React (Vite), Redux Toolkit, Tailwind CSS. Provides a responsive split-screen layout with a form on the left and a chat interface on the right.
- **Backend**: Python, FastAPI, SQLAlchemy. Exposes REST APIs for the form and a chat endpoint that streams interactions to the LangGraph agent.
- **AI Orchestration**: LangGraph, executing via the Groq API (using `llama-3.1-8b-instant`).

> **Note on model choice:** The assignment brief specifies Groq's `gemma2-9b-it` model. However, Groq officially deprecated `gemma2-9b-it` on August 8, 2025, in favor of `llama-3.1-8b-instant` (same speed class, improved price-performance) — see [Groq's deprecation docs](https://console.groq.com/docs/deprecations). This project uses `llama-3.1-8b-instant` as the primary model accordingly, with `llama-3.3-70b-versatile` retained as a secondary model for higher-reasoning tool calls, as originally specified.
- **Database**: PostgreSQL (via SQLAlchemy models). Can default to SQLite for local development.

```
┌─────────────────┐       REST API (/chat)       ┌────────────────────────┐
│                 │ ───────────────────────────► │                        │
│   Frontend      │                              │    FastAPI Backend     │
│  (React/Redux)  │ ◄─────────────────────────── │      (LangGraph)       │
│                 │      Sync state & Text       │                        │
└───────┬─────────┘                              └─────────┬──────────────┘
        │                                                  │
        │ CRUD (/interactions)                             │ Tool execution (DB ops)
        ▼                                                  ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                                                                         │
│                              PostgreSQL DB                              │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

## LangGraph Tools

The agent leverages 5 custom LangGraph tools to perform its tasks:

1. **`log_interaction`**: Parses natural language to extract HCP name, interaction type, topics, sentiment, and materials. Creates a new interaction record in the database.
2. **`edit_interaction`**: Modifies an existing interaction (e.g., "Change the sentiment to neutral").
3. **`schedule_followup`**: Schedules a follow-up action for a specific interaction.
4. **`fetch_hcp_history`**: Retrieves past interactions for an HCP to provide context.
5. **`sentiment_compliance_check`**: Automatically checks for negative sentiments or risky keywords (e.g., "off-label", "adverse event") and flags them for compliance.

### Compliance & Audit Logging

To meet strict pharmaceutical compliance requirements, every action taken by the AI agent (e.g., logging an interaction, editing details, flagging compliance issues) is recorded in an `agent_audit_log` table. This ensures full traceability of the AI's decisions, detailing the exact input payload, output payload, and the specific tool used, providing a transparent record for audit purposes.

## Setup Instructions

### 1. Database Configuration
By default, the backend uses SQLite (`sqlite:///./crm.db`) for easy local setup. For production, update the `DATABASE_URL` in `.env` to a PostgreSQL connection string (e.g., `postgresql+psycopg2://user:password@localhost/dbname`).

### 2. Backend Setup
```bash
cd backend
python -m venv venv
# Windows
.\venv\Scripts\activate
# Mac/Linux
source venv/bin/activate

pip install -r requirements.txt

# Create .env file and add your GROQ_API_KEY
cp .env.example .env

# Run database migrations / seed
python -c "from database import engine; import models; models.Base.metadata.create_all(bind=engine)"
python -c "import requests; requests.get('http://localhost:8000/seed')" & # Requires server running

# Start the FastAPI server
uvicorn main:app --reload
```
*Note: Make sure to start the server first before running the seed script, or just run the seed script directly from python if preferred.*

### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

## Environment Variables

- `GROQ_API_KEY`: Your Groq API key for the LLM.
- `DATABASE_URL`: Connection string for your database.

## Known Limitations & Future Improvements
- **Voice Notes**: The voice note feature is currently a stub UI element. Integration with a transcription service (like Whisper) would be needed.
- **Advanced Entity Resolution**: Currently uses simple fuzzy matching. Could be improved with vector search or more sophisticated string matching algorithms.
- **Robustness**: The schema parsing from the LLM could be further hardened with explicit Pydantic structured outputs (`with_structured_output` from LangChain).
