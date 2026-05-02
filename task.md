# Election Chat Assistant — Build Task List

> **Region**: Karnataka, India | **Auth**: Anonymous | **Language**: English | **Deploy**: Cloud Run

---

## Phase 0: Firebase Project Setup ⚙️ (User Action)

- [ ] Link existing GCP project to Firebase Console (https://console.firebase.google.com)
- [ ] Enable **Anonymous** sign-in in Firebase Auth
- [ ] Create Cloud Firestore database in **Native mode**, region `asia-south1`
- [ ] Create Cloud Storage default bucket
- [ ] Enable GCP APIs:
  - [ ] Vertex AI API
  - [ ] Cloud Functions API
  - [ ] Secret Manager API
  - [ ] Cloud Build API
  - [ ] Cloud Run API
  - [ ] Artifact Registry API
- [ ] Install Firebase CLI: `npm install -g firebase-tools`
- [ ] Login: `firebase login`
- [ ] Initialize project: `firebase init` (select Firestore, Functions, Hosting)
- [ ] Share Project ID and GCS bucket name for use in environment variables

---

## Phase 1: Root Infrastructure (Main Agent)

**Prompt**: [main_agent_prompt.md](file:///c:/Users/user/Documents/Hackathons/ElectionChatAssistant/docs/prompts/main_agent_prompt.md)

- [ ] Create `firestore.rules` (from schema.md security rules section)
- [ ] Create `firestore.indexes.json` (composite indexes for faqs, election_phases)
- [ ] Create `firebase.json` (functions + hosting + firestore config)
- [ ] Create `.firebaserc` (project alias placeholder)
- [ ] Create `.gitignore` (Python, Dart, Firebase, generated data)
- [ ] Create `README.md` (project overview, setup, deploy, services used)
- [ ] Deploy Firestore rules: `firebase deploy --only firestore:rules`
- [ ] Deploy Firestore indexes: `firebase deploy --only firestore:indexes`

---

## Phase 2: Data Agent — Synthetic Data Generation

**Prompt**: [data_agent_prompt.md](file:///c:/Users/user/Documents/Hackathons/ElectionChatAssistant/docs/prompts/data_agent_prompt.md)

### Scaffold
- [ ] Create `data-agent/config.py` (env-based config, no hardcoded keys)
- [ ] Create `data-agent/requirements.txt`
- [ ] Create `data-agent/generators/__init__.py`
- [ ] Create `data-agent/README.md`

### Generators (Gemini 2.5 Flash)
- [ ] `generators/election_phases.py` — 8-10 Karnataka election phases
- [ ] `generators/faqs.py` — 30+ FAQs across 5 topics × 4 personas
- [ ] `generators/checklists.py` — 4-8 doc checklists (4 personas × KA)
- [ ] `generators/milestones.py` — 8 milestone templates per persona
- [ ] `generators/knowledge_base.py` — 10-15 knowledge base metadata entries
- [ ] `generators/sample_users.py` — 5 sample Karnataka user profiles

### Orchestration & Seeding
- [ ] Create `data-agent/generate_data.py` (main orchestrator)
- [ ] Create `data-agent/seed_firestore.py` (batch write to Firestore)
- [ ] Create `data-agent/upload_to_gcs.py` (upload knowledge docs to GCS)

### Testing
- [ ] Create `data-agent/tests/test_generators.py`
- [ ] Run generation script → verify JSON output in `generated/`
- [ ] Run seeding script → verify data in Firestore Console
- [ ] Run GCS upload → verify files in Cloud Storage

---

## Phase 3: Backend Agent — Cloud Functions + Gemini Agent

**Prompt**: [backend_agent_prompt.md](file:///c:/Users/user/Documents/Hackathons/ElectionChatAssistant/docs/prompts/backend_agent_prompt.md)

### Scaffold
- [ ] Create `backend-agent/functions/__init__.py`
- [ ] Create `backend-agent/functions/config.py` (env config + Secret Manager)
- [ ] Create `backend-agent/functions/requirements.txt`
- [ ] Create `backend-agent/firebase.json`
- [ ] Create `backend-agent/.firebaserc`
- [ ] Create `backend-agent/README.md`

### Data Models
- [ ] Create `backend-agent/functions/models.py` (ChatRequest, ChatResponse, Pydantic)

### Gemini Agent
- [ ] Create `backend-agent/functions/prompts.py` (persona-aware system prompts)
- [ ] Create `backend-agent/functions/tools.py` (4 tool implementations):
  - [ ] `update_voter_milestone` — write milestone status to Firestore
  - [ ] `get_election_faq` — query FAQs collection
  - [ ] `get_document_checklist` — query checklists collection
  - [ ] `get_timeline_status` — read user milestones
- [ ] Create `backend-agent/functions/agent.py` (ElectionAgent class with function calling loop)

### Cloud Functions
- [ ] Create `backend-agent/functions/main.py`:
  - [ ] `chat_with_agent` — HTTPS callable, invokes Gemini agent
  - [ ] `on_user_create` — Auth trigger, init user profile + milestones
  - [ ] `get_election_info` — HTTPS callable, return election phases

### Testing
- [ ] Create `backend-agent/tests/test_tools.py`
- [ ] Create `backend-agent/tests/test_agent.py`
- [ ] Create `backend-agent/tests/test_models.py`
- [ ] Run `python -m pytest tests/ -v` → all pass
- [ ] Deploy functions: `firebase deploy --only functions`
- [ ] Manually test `chat_with_agent` with curl/Postman

---

## Phase 4: Frontend Agent — Flutter Web App

**Prompt**: [frontend_agent_prompt.md](file:///c:/Users/user/Documents/Hackathons/ElectionChatAssistant/docs/prompts/frontend_agent_prompt.md)

### Scaffold
- [ ] Initialize Flutter project: `flutter create --project-name election_assistant --platforms web .`
- [ ] Configure Firebase: `flutterfire configure`
- [ ] Add dependencies to `pubspec.yaml`
- [ ] Create `lib/config/theme.dart` (Material 3, WCAG AA colors)
- [ ] Create `lib/config/routes.dart`
- [ ] Create `lib/config/constants.dart`

### Models
- [ ] Create `lib/models/user_profile.dart`
- [ ] Create `lib/models/milestone.dart`
- [ ] Create `lib/models/chat_message.dart`
- [ ] Create `lib/models/election_phase.dart`
- [ ] Create `lib/models/faq.dart`

### Services
- [ ] Create `lib/services/auth_service.dart` (Anonymous auth)
- [ ] Create `lib/services/firestore_service.dart` (CRUD + streams)
- [ ] Create `lib/services/chat_service.dart` (Cloud Function calls)

### Screens
- [ ] Create `lib/screens/splash/splash_screen.dart`
- [ ] Create `lib/screens/onboarding/persona_selection_screen.dart`:
  - [ ] 4 persona cards (First-Time, Returning, Worker, Overseas)
  - [ ] State selector (default: Karnataka)
  - [ ] Animated entrance + selection transitions
  - [ ] Anonymous auth on "Get Started"
- [ ] Create `lib/screens/home/timeline_dashboard_screen.dart`:
  - [ ] Vertical timeline stepper with 8 milestones
  - [ ] Real-time StreamBuilder on milestones subcollection
  - [ ] Progress header with completion percentage
  - [ ] FAB → navigate to chat
- [ ] Create `lib/screens/chat/chat_screen.dart`:
  - [ ] Message bubbles (user/assistant)
  - [ ] Typing indicator animation
  - [ ] Quick action chips
  - [ ] Inline milestone-update notifications

### Widgets
- [ ] Create `lib/widgets/persona_card.dart`
- [ ] Create `lib/widgets/timeline_stepper.dart`
- [ ] Create `lib/widgets/milestone_detail_card.dart`
- [ ] Create `lib/widgets/chat_bubble.dart`
- [ ] Create `lib/widgets/typing_indicator.dart`
- [ ] Create `lib/widgets/quick_action_chips.dart`
- [ ] Create `lib/widgets/progress_header.dart`

### Wire Up
- [ ] Update `lib/main.dart` (Firebase init, routing, theme)
- [ ] Update `lib/app.dart` (MaterialApp with GoRouter)
- [ ] Update `web/index.html` (SEO meta tags, title, description)

### Testing & Polish
- [ ] Create `test/widgets/timeline_stepper_test.dart`
- [ ] Create `test/screens/persona_selection_test.dart`
- [ ] Run `flutter test` → all pass
- [ ] Test on 375px mobile viewport → responsive
- [ ] Verify WCAG contrast ratios
- [ ] Run `flutter build web --release`

---

## Phase 5: Deployment & GitHub

- [ ] Create GitHub repository
- [ ] Push all code to GitHub
- [ ] Create `frontend-agent/Dockerfile` (Flutter web build + Nginx serve)
- [ ] Create `frontend-agent/nginx.conf` (custom config with port 8080)
- [ ] Build container: `gcloud builds submit --tag gcr.io/{PROJECT_ID}/election-assistant`
- [ ] Deploy to Cloud Run: `gcloud run deploy election-assistant --image gcr.io/{PROJECT_ID}/election-assistant --platform managed --region asia-south1 --allow-unauthenticated`
- [ ] Deploy Cloud Functions: `firebase deploy --only functions`
- [ ] Verify live URL works end-to-end
- [ ] Update README.md with live URL and demo instructions

---

## Execution Order

```
Phase 0 (User) ──→ Phase 1 (Main) ──→ Phase 2 (Data) ──→ Phase 3 (Backend) ──→ Phase 4 (Frontend) ──→ Phase 5 (Deploy)
                         │                                       │                      │
                         └── can run in parallel ────────────────┘                      │
                                                                                        │
                                  Phase 3 must complete before Phase 4 chat integration─┘
```

> [!TIP]
> **Parallel execution**: Phases 2 (Data) and 3 (Backend scaffold) can start in parallel after Phase 1. Phase 4 (Frontend) can scaffold in parallel but needs Backend function URLs for chat integration.

---

## Sub-Agent Prompt Files

| Agent | Prompt File | Give to |
|-------|------------|---------|
| Data Agent | [data_agent_prompt.md](file:///c:/Users/user/Documents/Hackathons/ElectionChatAssistant/docs/prompts/data_agent_prompt.md) | Sub-agent working in `data-agent/` |
| Backend Agent | [backend_agent_prompt.md](file:///c:/Users/user/Documents/Hackathons/ElectionChatAssistant/docs/prompts/backend_agent_prompt.md) | Sub-agent working in `backend-agent/` |
| Frontend Agent | [frontend_agent_prompt.md](file:///c:/Users/user/Documents/Hackathons/ElectionChatAssistant/docs/prompts/frontend_agent_prompt.md) | Sub-agent working in `frontend-agent/` |
| Main Agent | [main_agent_prompt.md](file:///c:/Users/user/Documents/Hackathons/ElectionChatAssistant/docs/prompts/main_agent_prompt.md) | Orchestrator at project root |
