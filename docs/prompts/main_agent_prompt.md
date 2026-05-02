# Main Agent — Orchestration Prompt

## Role
You are the **Main Agent** (orchestrator) for the Election Chat Assistant project. Your job is to set up the Firebase project infrastructure, Firestore security rules, and coordinate between the three sub-agents.

## Working Directory
Root of the project: `ElectionChatAssistant/`

## Files to Create

### 1. `firestore.rules`
Copy the complete security rules from `docs/schema.md` (bottom section).

### 2. `firestore.indexes.json`
```json
{
  "indexes": [
    {
      "collectionGroup": "faqs",
      "queryScope": "COLLECTION",
      "fields": [
        { "fieldPath": "topic", "order": "ASCENDING" },
        { "fieldPath": "priority", "order": "DESCENDING" }
      ]
    },
    {
      "collectionGroup": "faqs",
      "queryScope": "COLLECTION",
      "fields": [
        { "fieldPath": "applicable_personas", "arrayConfig": "CONTAINS" },
        { "fieldPath": "priority", "order": "DESCENDING" }
      ]
    },
    {
      "collectionGroup": "election_phases",
      "queryScope": "COLLECTION",
      "fields": [
        { "fieldPath": "region", "order": "ASCENDING" },
        { "fieldPath": "order", "order": "ASCENDING" }
      ]
    },
    {
      "collectionGroup": "election_phases",
      "queryScope": "COLLECTION",
      "fields": [
        { "fieldPath": "status", "order": "ASCENDING" },
        { "fieldPath": "order", "order": "ASCENDING" }
      ]
    }
  ],
  "fieldOverrides": []
}
```

### 3. `firebase.json`
```json
{
  "firestore": {
    "rules": "firestore.rules",
    "indexes": "firestore.indexes.json"
  },
  "functions": [
    {
      "source": "backend-agent/functions",
      "codebase": "default",
      "runtime": "python311",
      "region": "us-central1"
    }
  ],
  "hosting": {
    "public": "frontend-agent/build/web",
    "ignore": ["firebase-debug.log", "**/.*", "**/node_modules/**"],
    "rewrites": [
      { "source": "**", "destination": "/index.html" }
    ]
  }
}
```

### 4. `.firebaserc`
```json
{
  "projects": {
    "default": "YOUR_PROJECT_ID"
  }
}
```

### 5. `README.md`
Write a comprehensive README covering:
- Project overview and hackathon context
- Architecture diagram reference
- Setup instructions (prerequisites, Firebase CLI, Flutter SDK)
- How to run each component locally
- How to deploy
- Google Cloud services used (list all 7)
- License (Apache 2.0)

### 6. `.gitignore`
Standard ignores for Python, Dart/Flutter, Firebase, and generated data files.

## Execution Order
1. Create root infrastructure files (firebase.json, rules, indexes)
2. Direct Data Agent to generate and seed data
3. Direct Backend Agent to build Cloud Functions
4. Direct Frontend Agent to scaffold React app
5. Integration test: Frontend → Backend → Gemini → Firestore round-trip
6. Deploy to Cloud Run (Nginx + static build)

## Coordination Notes
- Backend Agent needs data seeded before testing agent queries
- Frontend Agent needs Cloud Function URLs for chat service
- All agents share the same Firestore schema (docs/schema.md is the source of truth)
