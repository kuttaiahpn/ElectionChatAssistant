# Data Agent — Execution Prompt

## Role
You are the **Data Agent** for the Election Chat Assistant project. Your job is to generate realistic synthetic election data using **Gemini 2.5 Flash** (not Faker) and seed it into **Cloud Firestore** and **Cloud Storage (GCS)**.

## Context
Read these files before starting:
- `docs/schema.md` — Complete Firestore schema with all collection structures
- `docs/architecture.md` — System architecture and data flow
- `docs/My ideas.txt` — Design decisions and persona definitions

## Working Directory
All code goes in `data-agent/`.

## Project Structure to Create

```
data-agent/
├── config.py              # Environment-based configuration (NEVER hardcode keys)
├── generate_data.py       # Main orchestrator — calls Gemini to generate all data
├── generators/
│   ├── __init__.py
│   ├── election_phases.py # Generate election phase master data
│   ├── faqs.py            # Generate FAQ entries by topic × persona
│   ├── checklists.py      # Generate document checklists by persona × state
│   ├── milestones.py      # Generate milestone templates per persona
│   ├── knowledge_base.py  # Generate knowledge base metadata entries
│   └── sample_users.py    # Generate sample user profiles for demo
├── seed_firestore.py      # Upload generated JSON to Firestore collections
├── upload_to_gcs.py       # Upload knowledge base files to Cloud Storage
├── generated/             # Output directory (JSON files, gitignored)
│   └── .gitkeep
├── requirements.txt
├── tests/
│   ├── __init__.py
│   └── test_generators.py # Unit tests for generator functions
└── README.md
```

## Technical Requirements

### Python Standards
- **Python 3.11+** with strict type hinting on ALL functions
- Every file must have a module-level docstring
- Every public function must have a docstring with Args/Returns
- Use `dataclasses` or `pydantic` for data models
- Use `logging` module (not print statements)

### Configuration (`config.py`)
```python
"""Configuration management using environment variables."""
import os
from dataclasses import dataclass

@dataclass(frozen=True)
class Config:
    """Application configuration loaded from environment variables."""
    gcp_project_id: str = os.environ.get("GCP_PROJECT_ID", "pwvirtualweek2")
    gcp_location: str = os.environ.get("GCP_LOCATION", "us-central1")
    gcs_bucket_name: str = os.environ.get("GCS_BUCKET_NAME", "electiondocuments-agent")
    gemini_model: str = "gemini-2.5-flash"
    firestore_database: str = "voteragent"
```
- **NEVER** hardcode API keys, project IDs, or bucket names
- All secrets via environment variables (placeholder for Secret Manager)

### Gemini Data Generation Approach
Use `google-genai` SDK (NOT the deprecated `vertexai` package):

```python
from google import genai
from google.genai import types

client = genai.Client(vertexai=True, project=config.gcp_project_id, location=config.gcp_location)
```

For each data type, send a structured prompt to Gemini asking it to generate
JSON-formatted data matching the schema. Example pattern:

```python
async def generate_election_phases(client: genai.Client) -> list[dict]:
    """Generate realistic Karnataka state election phase data using Gemini."""
    prompt = """Generate 8 realistic election phases for a Karnataka State Legislative Assembly Election in India.
    Return as a JSON array matching this schema: ...
    Include realistic dates, descriptions, and key deadlines specific to Karnataka."""
    
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
        ),
    )
    return json.loads(response.text)
```

### Data to Generate

#### 1. Election Phases (`election_phases` collection) — 8-10 entries
- Realistic **Karnataka State Legislative Assembly** election timeline
- Include: notification, nomination, scrutiny, campaigning, polling, counting, results
- Each with start_date, end_date, key_deadlines, status
- Mix of "completed", "active", and "upcoming" statuses
- Region should be "KA" (Karnataka)

#### 2. FAQs (`faqs` collection) — 30+ entries
- Topics: registration, voting_process, documents, results, general
- Tag with applicable_personas
- Vary priority (commonly asked = higher)
- Region: "KA" for Karnataka-specific, "national" for general
- Realistic questions a first-time voter in Karnataka would actually ask

#### 3. Document Checklists (`document_checklists` collection) — 4-8 entries
- 4 personas × Karnataka ("KA") state focus (add 1-2 "national" entries)
- Realistic Indian identity documents (Aadhaar, PAN, Voter ID/EPIC, etc.)
- Include alternatives and how_to_obtain instructions specific to Karnataka

#### 4. Milestone Templates — 8 entries per persona
- Follow the canonical milestone IDs from schema.md
- Customize tips and documents_needed per persona
- All start with status "not_started"

#### 5. Knowledge Base Metadata (`knowledge_base` collection) — 10-15 entries
- Reference documents: voter guides, ECI handbooks, form instructions
- Generate realistic summaries and GCS URIs
- Categories: guide, law, process, form

#### 6. Sample Users — 5 entries (one per persona + one extra)
- Realistic Kannada/Karnataka names and demographics
- All in state "KA", different districts (Bengaluru Urban, Mysuru, Mangaluru, Dharwad, Hubli)
- Different age groups

### Firestore Seeding (`seed_firestore.py`)
- Use `google-cloud-firestore` SDK with Admin credentials
- Read JSON files from `generated/` directory
- Batch write to appropriate collections
- Log progress with counts
- Handle existing data gracefully (overwrite or skip)

### GCS Upload (`upload_to_gcs.py`)
- Upload placeholder knowledge base docs to `gs://{bucket}/knowledge/{category}/`
- Create simple markdown files for each knowledge_base entry
- Use `google-cloud-storage` SDK

### requirements.txt
```
google-genai>=1.0.0
google-cloud-firestore>=2.16.0
google-cloud-storage>=2.16.0
pydantic>=2.0.0
python-dotenv>=1.0.0
pytest>=8.0.0
```

## Testing
- Write unit tests in `tests/test_generators.py`
- Test that generated data matches expected schema structure
- Test that JSON output is valid and non-empty
- Mock the Gemini client for unit tests

## Key Reminders
1. **Gemini generates ALL data** — do NOT use Faker or random data
2. **JSON output format** — use `response_mime_type="application/json"` in Gemini config
3. **Type hints everywhere** — `def func(arg: str) -> list[dict[str, Any]]:`
4. **Logging, not print** — `logger = logging.getLogger(__name__)`
5. **Karnataka election context** — all data should be realistic for Karnataka state elections in India
6. **Schema compliance** — generated data MUST match the field names and types in schema.md exactly
7. **GCP Location** — use `asia-south1` (Mumbai) for Vertex AI calls
