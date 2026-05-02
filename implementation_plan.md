# Election Chat Assistant — Implementation Plan

## Goal

Build a **mobile-first, persona-driven Election Assistant MVP** on Google Cloud that guides voters through the election lifecycle using a Gemini 2.5 Flash conversational agent, a dynamic visual timeline, and personalized onboarding.

---

## Architecture Review & Refinements

After reviewing the hackathon brief and scoring criteria, the following refinements were made to the initial ideation:

> [!IMPORTANT]
> **Key Architecture Decision**: Cloud Functions (Python 3.11+, 2nd gen) serve as the backend instead of a standalone server. This keeps the stack serverless and maximizes Google Services integration score.

> [!TIP]
> **SDK Choice**: Using `google-genai` SDK (not deprecated `vertexai.generative_models`) for Gemini 2.5 Flash function calling. This is the current recommended SDK as of 2026.

### Schema Refinements Made
- Added `knowledge_base` collection for GCS document metadata indexing
- Added `function_calls` array to message schema for audit trail of agent tool use
- Added `metadata.sources` to messages for grounding transparency
- Structured milestones as subcollection (not array) for real-time listener granularity
- Added composite Firestore indexes for query optimization

---

## Workstream Overview

| # | Agent | Folder | Key Deliverables |
|---|-------|--------|-----------------|
| 1 | **Data Agent** | `data-agent/` | Synthetic data generation script, GCS upload, Firestore seeding |
| 2 | **Backend Agent** | `backend-agent/` | Cloud Functions (Python), Gemini agent integration, function calling |
| 3 | **Frontend Agent** | `frontend-agent/` | Flutter Web app — onboarding, timeline, chat UI |
| 4 | **Main Agent** | Root | Firebase project config, Firestore rules, deployment, orchestration |

### Dependency Graph

```mermaid
graph LR
    A[Main Agent: Firebase Init] --> B[Data Agent: Generate & Seed]
    A --> C[Backend Agent: Cloud Functions]
    A --> D[Frontend Agent: Flutter Web]
    B --> C
    C --> D
```

---

## Workstream 1: Data Agent

**Prompt file**: [data_agent_prompt.md](file:///c:/Users/user/Documents/Hackathons/ElectionChatAssistant/docs/prompts/data_agent_prompt.md)

### Deliverables
- `data-agent/generate_data.py` — Main script using Gemini 2.5 Flash to generate synthetic election data
- `data-agent/seed_firestore.py` — Upload generated data to Firestore
- `data-agent/upload_to_gcs.py` — Upload knowledge base docs to Cloud Storage
- `data-agent/config.py` — Environment-based configuration (no hardcoded keys)
- `data-agent/requirements.txt`
- `data-agent/generated/` — Output directory for generated JSON files

### Data to Generate (via Gemini, NOT Faker)
1. **Election Phases** (8-10 entries) — realistic Indian election timeline
2. **FAQs** (30+ entries) — across 5 topics × 4 personas
3. **Document Checklists** (4 persona × 5 states) — region-specific requirements
4. **Knowledge Base Metadata** (10-15 entries) — document index entries
5. **Sample User Profiles** (5 entries) — one per persona for demo
6. **Milestone Templates** (8 entries per persona) — timeline step definitions

---

## Workstream 2: Backend Agent

**Prompt file**: [backend_agent_prompt.md](file:///c:/Users/user/Documents/Hackathons/ElectionChatAssistant/docs/prompts/backend_agent_prompt.md)

### Deliverables
- `backend-agent/functions/main.py` — Cloud Functions entry point
- `backend-agent/functions/agent.py` — Gemini agent with function calling
- `backend-agent/functions/tools.py` — Tool definitions (update_voter_milestone, get_election_faq, etc.)
- `backend-agent/functions/models.py` — Pydantic models for request/response typing
- `backend-agent/functions/config.py` — Environment config with Secret Manager
- `backend-agent/functions/requirements.txt`
- `backend-agent/firebase.json` — Functions deployment config
- `backend-agent/tests/` — Unit tests for agent and tools

### Cloud Functions to Implement
| Function | Type | Purpose |
|----------|------|---------|
| `chat_with_agent` | HTTPS Callable | Main chat endpoint — invokes Gemini with context |
| `on_user_create` | Auth Trigger | Initialize user profile + milestone template |
| `get_election_info` | HTTPS Callable | Return election phases for a region |

### Gemini Agent Design
- **Model**: `gemini-2.5-flash`
- **System Prompt**: Persona-aware, grounded, refuses political opinions
- **Tools** (4 function declarations):
  1. `update_voter_milestone` — mark timeline step complete
  2. `get_election_faq` — retrieve relevant FAQ
  3. `get_document_checklist` — get required docs for persona+state
  4. `get_timeline_status` — read user's current progress

---

## Workstream 3: Frontend Agent

**Prompt file**: [frontend_agent_prompt.md](file:///c:/Users/user/Documents/Hackathons/ElectionChatAssistant/docs/prompts/frontend_agent_prompt.md)

### Deliverables
- Full Flutter Web project in `frontend-agent/`
- **Screens**: Persona Selection → Timeline Dashboard → Chat Interface
- **Widgets**: TimelineStepper, PersonaCard, ChatBubble, FAQCard, MilestoneChip
- **Services**: AuthService, FirestoreService, ChatService, ThemeService
- **Theme**: Material 3, dark/light mode, WCAG 2.1 AA compliant colors

### Screen Specifications

#### 1. Persona Selection (Onboarding)
- 4 persona cards with icons and descriptions
- State/district selector dropdown
- Anonymous auth on selection → navigate to Timeline
- Animated entrance transitions

#### 2. Timeline Dashboard (Home)
- Vertical stepper showing 8 milestones
- Current milestone highlighted with pulse animation
- Completed milestones show ✅ with completion date
- Tap milestone → shows detail card with tips and required docs
- FAB button → opens Chat Interface
- Top bar: persona badge, progress percentage

#### 3. Chat Interface
- Full-screen chat with message bubbles
- Real-time message streaming from Firestore
- Typing indicator during agent processing
- Inline milestone-update notifications (when agent updates a step)
- Quick-action chips: "What do I need?", "Am I registered?", "Next deadline?"

---

## Workstream 4: Main Agent (Orchestration)

### Deliverables
- `firebase.json` — Root Firebase project configuration
- `firestore.rules` — Security rules (from schema.md)
- `firestore.indexes.json` — Composite indexes
- `.firebaserc` — Project alias config
- `README.md` — Project documentation
- `docs/` — All design documents (already created)

---

## Hackathon Scoring Alignment

| Criteria | How We Score |
|----------|-------------|
| **Code Quality** | Type-hinted Python 3.11+, Dart with null safety, docstrings on all public APIs, modular file structure |
| **Security** | Secret Manager for API keys, Firestore rules deny-by-default, Firebase Auth enforced, no hardcoded credentials |
| **Efficiency** | Subcollection queries (no full-collection scans), Gemini context windowing, lazy-loaded Flutter widgets |
| **Testing** | Unit tests for Cloud Functions tools, widget tests for Flutter, integration test for chat flow |
| **Accessibility** | WCAG 2.1 AA colors, semantic widgets, min 48dp touch targets, screen reader labels |
| **Google Services** | Vertex AI, Firestore, Cloud Functions, Firebase Auth, Firebase Hosting, Cloud Storage, Secret Manager (7 services) |

---

## Verification Plan

### Automated Tests
- `cd backend-agent && python -m pytest tests/` — unit tests for tools and agent
- `cd frontend-agent && flutter test` — widget tests

### Manual Verification
1. Run data generation script → verify Firestore populated
2. Call `chat_with_agent` with test message → verify Gemini response + function call
3. Open Flutter web → complete onboarding flow → verify timeline renders
4. Chat with agent → trigger milestone update → verify timeline updates in real-time
5. Test on mobile viewport (375px) → verify responsive layout

### Browser Testing
- Persona selection flow (end-to-end)
- Chat interaction with milestone update
- Timeline rendering and animation

---

## Resolved Decisions

| Question | Decision |
|----------|----------|
| **GCP Project** | User has an existing GCP project. Firebase project to be created by user (see Firebase Setup below). |
| **Region Focus** | **Karnataka, India** elections — all synthetic data targets this region. |
| **Authentication** | Anonymous Auth for MVP onboarding. |
| **Language** | English only for MVP. |

---

## Firebase Project Setup (User Action Required)

The user needs to set up a Firebase project with these services enabled:

1. **Firebase Console** → Create/link project to existing GCP project
2. **Authentication** → Enable **Anonymous** sign-in provider
3. **Cloud Firestore** → Create database in **Native mode**, region `asia-south1` (Mumbai)
4. **Cloud Storage** → Default bucket created automatically
5. **Firebase Hosting** → Will be initialized via CLI during deployment
6. **Enable APIs** in GCP Console:
   - Vertex AI API
   - Cloud Functions API
   - Secret Manager API
   - Cloud Build API

---

## Deployment Strategy

### GitHub
- All code pushed to a GitHub repository
- Standard `.gitignore` for Python, Dart/Flutter, Firebase, and generated data files
- `README.md` with setup and deployment instructions

### Cloud Run (Post-Build)
- Backend Cloud Functions deployed via `firebase deploy --only functions`
- Flutter Web build output deployed to **Cloud Run** (containerized):
  - `Dockerfile` in `frontend-agent/` serving Flutter web build via Nginx
  - `gcloud run deploy` for production hosting
- Alternative: Firebase Hosting for static Flutter web (simpler, also acceptable)

### Dockerfile for Flutter Web (Cloud Run)
```dockerfile
# Build stage
FROM ghcr.io/cirruslabs/flutter:stable AS build
WORKDIR /app
COPY . .
RUN flutter pub get
RUN flutter build web --release

# Serve stage
FROM nginx:alpine
COPY --from=build /app/build/web /usr/share/nginx/html
EXPOSE 8080
CMD ["nginx", "-g", "daemon off;"]
```
