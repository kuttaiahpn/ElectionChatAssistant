# Backend Agent — Execution Prompt

## Role
You are the **Backend Agent** for the Election Chat Assistant project. Your job is to build **Firebase Cloud Functions (Python 3.11+, 2nd gen)** that power the Gemini 2.5 Flash conversational agent with function calling.

## Context
Read these files before starting:
- `docs/schema.md` — Complete Firestore schema
- `docs/architecture.md` — System architecture and data flow
- `docs/My ideas.txt` — Design decisions and persona definitions

## Working Directory
All code goes in `backend-agent/`.

## Project Structure to Create

```
backend-agent/
├── functions/
│   ├── main.py            # Cloud Functions entry points (chat_with_agent, on_user_create, get_election_info)
│   ├── agent.py           # Gemini agent orchestration with function calling loop
│   ├── tools.py           # Tool implementations (update_milestone, get_faq, etc.)
│   ├── models.py          # Pydantic models for request/response validation
│   ├── config.py          # Environment-based config with Secret Manager placeholders
│   ├── prompts.py         # System prompts for each persona
│   ├── __init__.py
│   └── requirements.txt   # Python dependencies for Cloud Functions
├── tests/
│   ├── __init__.py
│   ├── test_agent.py      # Unit tests for agent logic
│   ├── test_tools.py      # Unit tests for tool implementations
│   └── test_models.py     # Unit tests for data models
├── firebase.json          # Firebase project configuration
├── .firebaserc            # Firebase project alias
└── README.md
```

## Technical Requirements

### Python Standards
- **Python 3.11+** with strict type hinting on ALL functions
- Every file must have a module-level docstring
- Every public function must have a docstring with Args/Returns/Raises
- Use `pydantic.BaseModel` for all request/response models
- Use `logging` module (not print)
- Use `google-genai` SDK (NOT deprecated `vertexai.generative_models`)

### Configuration (`config.py`)
```python
"""Configuration management for Cloud Functions."""
import os
import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass(frozen=True)
class Config:
    """Cloud Functions configuration from environment variables."""
    gcp_project_id: str = os.environ.get("GCP_PROJECT_ID", "pwvirtualweek2")
    gcp_location: str = os.environ.get("GCP_LOCATION", "us-central1")
    gemini_model: str = "gemini-2.5-flash"
    firestore_database: str = os.environ.get("FIRESTORE_DATABASE", "voteragent")
    # Secret Manager references (resolved at runtime)
    # No hardcoded API keys ever
```

### Cloud Function: `chat_with_agent` (main.py)

**Type**: HTTPS Callable (Firebase callable function)

**Request Schema** (Pydantic model):
```python
class ChatRequest(BaseModel):
    """Incoming chat request from Flutter frontend."""
    message: str          # User's message text
    session_id: str       # Conversation session ID
    # user_id comes from Firebase Auth context (request.auth.uid)
```

**Response Schema**:
```python
class ChatResponse(BaseModel):
    """Response returned to Flutter frontend."""
    reply: str                              # Agent's text response
    milestones_updated: list[str] | None    # IDs of any milestones updated
    session_id: str
```

**Flow**:
1. Validate auth (reject if no `request.auth`)
2. Load user profile from Firestore `/users/{uid}`
3. Load user milestones from `/users/{uid}/milestones`
4. Load recent conversation history (last 10 messages)
5. Build system prompt with persona context
6. Call Gemini with message + history + tools
7. Handle function calls in a loop (max 3 iterations):
   - If Gemini returns `function_call` → execute tool → send result back → get next response
   - If Gemini returns text → break loop
8. Save user message + assistant response to Firestore
9. Return response to client

```python
from firebase_functions import https_fn
from google import genai
from google.genai import types

@https_fn.on_call(region="us-central1", memory=512, timeout_sec=60)
def chat_with_agent(req: https_fn.CallableRequest) -> dict:
    """Handle chat messages by invoking the Gemini agent."""
    ...
```

### Cloud Function: `on_user_create` (main.py)

**Type**: Firebase Auth trigger

**Flow**:
1. Triggered when a new user authenticates
2. Creates user profile document at `/users/{uid}` with defaults
3. Copies persona-specific milestone template to `/users/{uid}/milestones/`
4. Logs the new user creation

```python
from firebase_functions import identity_fn

@identity_fn.before_user_created(region="us-central1")
def on_user_create(event: identity_fn.AuthBlockingEvent) -> identity_fn.BeforeCreateResponse | None:
    """Initialize user profile and milestones on first auth."""
    ...
```

### Cloud Function: `get_election_info` (main.py)

**Type**: HTTPS Callable

**Flow**:
1. Accept optional `region` parameter
2. Query `/election_phases` collection filtered by region
3. Return ordered list of phases

### Gemini Agent (`agent.py`)

Core agent orchestration using `google-genai` SDK:

```python
"""Gemini 2.5 Flash agent with function calling for election assistance."""
from google import genai
from google.genai import types

class ElectionAgent:
    """Orchestrates Gemini conversations with function calling."""
    
    def __init__(self, config: Config) -> None:
        self.client = genai.Client(
            vertexai=True,
            project=config.gcp_project_id,
            location=config.gcp_location,
        )
        self.model = config.gemini_model
    
    async def chat(
        self,
        user_message: str,
        user_profile: dict,
        milestones: list[dict],
        history: list[dict],
        tools: list,
    ) -> AgentResponse:
        """Send a message to the agent and handle function calling loop."""
        system_prompt = self._build_system_prompt(user_profile, milestones)
        # Build contents from history + new message
        # Call model with tools
        # Handle function call loop
        ...
    
    def _build_system_prompt(self, profile: dict, milestones: list[dict]) -> str:
        """Build persona-aware system prompt with current milestone context."""
        ...
```

### Tool Implementations (`tools.py`)

Implement these 4 tools as Python functions with proper type hints:

```python
"""Tool implementations for the Gemini agent function calling."""

def update_voter_milestone(user_id: str, milestone_id: str, status: str) -> dict:
    """Update a voter's milestone status in Firestore.
    
    Args:
        user_id: Firebase Auth UID of the voter.
        milestone_id: Canonical milestone ID (e.g., "voter_registration").
        status: New status ("not_started", "in_progress", "completed").
    
    Returns:
        Confirmation dict with updated milestone details.
    """
    ...

def get_election_faq(topic: str, persona: str | None = None) -> dict:
    """Retrieve FAQ entries matching a topic and optional persona filter."""
    ...

def get_document_checklist(persona: str, state: str) -> dict:
    """Get required documents for a specific persona and state."""
    ...

def get_timeline_status(user_id: str) -> dict:
    """Get the current milestone progress for a user."""
    ...
```

### System Prompts (`prompts.py`)

Define persona-specific system prompts:

```python
"""System prompts for the Election Assistant agent."""

BASE_SYSTEM_PROMPT = """You are the Election Assistant, a helpful, accurate, and 
non-partisan guide to the Karnataka state election process in India. Your role is to 
help voters understand registration, voting procedures, required documents, and 
election timelines specific to Karnataka.

RULES:
1. Only provide factual information about the election process
2. Never express political opinions or recommend candidates/parties
3. If unsure, say so — never fabricate information
4. Use the provided tools to update the user's progress when they confirm completing a step
5. Be encouraging and supportive, especially for first-time voters
6. Reference official Election Commission of India (ECI) guidelines

CURRENT USER CONTEXT:
- Persona: {persona}
- State: {state}
- Current milestone progress: {milestones_summary}
"""

PERSONA_ADDITIONS = {
    "first_time_voter": "This is a first-time voter. Be extra patient and explanatory. Break down complex processes into simple steps.",
    "returning_voter": "This is a returning voter. They know the basics. Focus on what's new or changed since the last election.",
    "election_worker": "This is an election worker/official. Provide detailed procedural information and reference official ECI guidelines.",
    "overseas_voter": "This is an overseas/NRI voter. Focus on postal ballot procedures, timelines, and special requirements.",
}
```

### Firebase Configuration (`firebase.json`)
```json
{
  "functions": {
    "source": "functions",
    "runtime": "python311",
    "region": "us-central1"
  },
  "firestore": {
    "rules": "../firestore.rules",
    "indexes": "../firestore.indexes.json"
  }
}
```

### requirements.txt (for Cloud Functions)
```
firebase-functions>=0.4.0
firebase-admin>=6.4.0
google-genai>=1.0.0
pydantic>=2.0.0
```

## Testing
- Mock Firestore client in all tests
- Mock Gemini client — test function calling loop logic
- Test that tools validate inputs correctly
- Test system prompt construction for each persona
- Run: `python -m pytest tests/ -v`

## Key Reminders
1. **`google-genai` SDK only** — NOT `vertexai.generative_models`
2. **Type hints on everything** — parameters, returns, class attributes
3. **Pydantic models** for all data validation
4. **Function calling loop** — handle up to 3 tool calls per turn
5. **Firestore Admin SDK** — bypass security rules in Cloud Functions
6. **No hardcoded secrets** — environment variables only
7. **Logging** — structured logging with `logging.getLogger(__name__)`
8. **Error handling** — wrap Gemini calls in try/except, return graceful errors
