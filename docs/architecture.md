# Election Chat Assistant — Architecture

## 1. Overview

A **mobile-first, conversational Election Assistant** that guides citizens through the election lifecycle — from voter registration to result declaration. The system uses **persona-based onboarding** to tailor content, a **dynamic visual timeline** to show progress, and a **Gemini 2.5 Flash agent** to answer questions and proactively update the voter's journey.

---

## 2. High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     React (Vite) + Tailwind CSS                 │
│  ┌──────────┐  ┌────────────────┐  ┌─────────────────────────┐  │
│  │ Persona  │  │   Dynamic      │  │   Chat Interface        │  │
│  │ Selector │→ │   Timeline     │  │   (Gemini-powered)      │  │
│  └──────────┘  └────────────────┘  └─────────────────────────┘  │
│        │               │                      │                 │
│        └───────────────┼──────────────────────┘                 │
│                        │  Firebase SDK                          │
└────────────────────────┼────────────────────────────────────────┘
                         │
          ┌──────────────┼──────────────────┐
          │         Firebase Layer           │
          │  ┌──────────────────────────┐    │
          │  │  Firebase Authentication │    │
          │  │  (Anonymous + Google)    │    │
          │  └──────────────────────────┘    │
          │  ┌──────────────────────────┐    │
          │  │  Cloud Firestore        │    │
          │  │  (Users, Timelines,     │    │
          │  │   Conversations, FAQs)  │    │
          │  └──────────────────────────┘    │
          │  ┌──────────────────────────┐    │
          │  │  Cloud Functions (2nd gen│    │
          │  │  Python 3.11+)          │    │
          │  │  - chat_with_agent      │    │
          │  │  - onUserCreate trigger │    │
          │  └──────────────────────────┘    │
          └──────────────┬──────────────────┘
                         │
          ┌──────────────┼──────────────────┐
          │       Google Cloud Platform      │
          │  ┌──────────────────────────┐    │
          │  │  Vertex AI               │    │
          │  │  Gemini 2.5 Flash        │    │
          │  │  (Agent + Function Call) │    │
          │  └──────────────────────────┘    │
          │  ┌──────────────────────────┐    │
          │  │  Cloud Storage (GCS)     │    │
          │  │  (Election guides, PDFs, │    │
          │  │   knowledge base docs)   │    │
          │  └──────────────────────────┘    │
          │  ┌──────────────────────────┐    │
          │  │  Secret Manager          │    │
          │  │  (API keys, config)      │    │
          │  └──────────────────────────┘    │
          └─────────────────────────────────┘
```

---

## 3. Component Breakdown

### 3.1 Frontend — Flutter Web (Mobile-First)

| Component | Purpose |
|-----------|---------|
| **Persona Selector** | Onboarding screen: First-Time Voter, Returning Voter, Election Worker, Overseas/NRI Voter |
| **Dynamic Timeline** | Visual stepper showing election phases with the user's current milestone highlighted |
| **Chat Interface** | Full-screen conversational UI powered by Gemini through Cloud Functions |
| **Info Cards** | Quick-access cards for FAQs, deadlines, and document checklists |

**Key Libraries:** `firebase_core`, `firebase_auth`, `cloud_firestore`, `http` (for Cloud Function calls)

### 3.2 Backend — Cloud Functions (Python 3.11+, 2nd Gen)

| Function | Trigger | Purpose |
|----------|---------|---------|
| `chat_with_agent` | HTTPS callable | Receives user message + context, invokes Gemini agent, returns response + any function-call side effects |
| `on_user_create` | Auth trigger | Initializes user profile doc in Firestore with default persona and timeline |
| `get_election_info` | HTTPS callable | Returns region-specific election metadata (dates, phases, documents needed) |

### 3.3 AI Agent — Gemini 2.5 Flash via Vertex AI

- **System Prompt**: Persona-aware, grounded in official election data
- **Function Calling Tools**:
  - `update_voter_milestone(user_id, milestone_id, status)` — marks a timeline step as complete
  - `get_election_faq(topic)` — retrieves FAQ content from Firestore
  - `get_document_checklist(persona, state)` — returns required documents list
  - `get_timeline_status(user_id)` — reads current user progress
- **Grounding**: System instructions restrict responses to verified election data only

### 3.4 Data Layer — Cloud Firestore

- **users** — voter profiles with persona, state, language preference
- **timelines** — per-user election journey milestones
- **conversations** — chat history per user session
- **election_phases** — master data for election stages
- **faqs** — curated FAQ entries by topic and persona
- **document_checklists** — required documents by persona and state

### 3.5 Knowledge Base — Cloud Storage (GCS)

- Stores election guides, PDF documents, and reference materials
- Referenced by the agent for grounded responses
- Organized by: `gs://{bucket}/knowledge/{category}/{document}`

---

## 4. Data Flow

### 4.1 Onboarding Flow
```
User opens app → Anonymous Auth → Persona Selection Screen
    → User selects persona (e.g., "First-Time Voter")
    → Cloud Function: on_user_create
        → Creates /users/{uid} doc
        → Copies persona-specific timeline template to /users/{uid}/milestones
    → Redirect to Timeline Dashboard
```

### 4.2 Chat Flow
```
User types question → Flutter sends to chat_with_agent Cloud Function
    → Function builds context: {user_profile, current_milestones, persona}
    → Sends to Gemini 2.5 Flash with system prompt + tools
    → Gemini responds (text OR function_call)
        → If function_call: execute tool, return result to Gemini, get final text
        → If text: return directly
    → Save message pair to /users/{uid}/conversations/{session}/messages
    → Return response to Flutter
    → If milestone updated: Firestore listener auto-updates Timeline UI
```

### 4.3 Timeline Update Flow
```
During chat, Gemini decides user has completed a step
    → Calls update_voter_milestone(uid, "voter_registration", "completed")
    → Cloud Function writes to /users/{uid}/milestones/{milestone_id}
    → Firestore real-time listener in Flutter picks up change
    → Timeline UI animates the completed step
```

---

## 5. Security Architecture

| Layer | Mechanism |
|-------|-----------|
| **Authentication** | Firebase Auth (Anonymous + Google Sign-In) |
| **API Security** | Cloud Functions callable — Firebase App Check enforced |
| **Data Access** | Firestore Security Rules — users can only read/write own data |
| **Secrets** | Google Secret Manager for all API keys and config |
| **AI Safety** | System instructions restrict Gemini to factual election info only; no political opinions |

---

## 6. Deployment

| Component | Target |
|-----------|--------|
| Flutter Web | Firebase Hosting |
| Cloud Functions | Firebase Functions (2nd gen, Python) |
| Firestore | Firebase Firestore (Native mode) |
| AI Model | Vertex AI (us-central1) |
| Storage | Cloud Storage (multi-regional) |

---

## 7. Google Services Integration

| Service | Usage |
|---------|-------|
| **Vertex AI (Gemini 2.5 Flash)** | Core conversational agent with function calling |
| **Cloud Firestore** | Real-time data store for users, timelines, conversations |
| **Cloud Functions** | Serverless backend logic |
| **Firebase Authentication** | User identity management |
| **Firebase Hosting** | Flutter web deployment |
| **Cloud Storage** | Knowledge base document storage |
| **Secret Manager** | Secure credential management |
