# Election Chat Assistant — Firestore Schema

## Overview

All collections follow a flat + subcollection hybrid model optimized for Firestore's
strengths: fast reads, real-time listeners, and sub-document queries.

---

## 1. `/users/{userId}`

Stores the voter's profile. Created on first authentication.

```json
{
  "uid": "string",                          // Firebase Auth UID
  "display_name": "string | null",          // Optional display name
  "persona": "first_time_voter | returning_voter | election_worker | overseas_voter",
  "state": "string",                        // State/UT code, e.g., "KA", "MH", "DL"
  "district": "string | null",             // District name (optional)
  "language_pref": "en | hi | ta | te | kn | mr",  // UI language preference
  "age_group": "18-25 | 26-35 | 36-50 | 51+",
  "has_voter_id": "boolean",
  "onboarding_complete": "boolean",
  "created_at": "timestamp",
  "updated_at": "timestamp"
}
```

**Security Rule**: User can read/write only their own document.

---

## 2. `/users/{userId}/milestones/{milestoneId}`

Tracks the voter's progress through the election journey. Each milestone is a
sub-document for real-time listener granularity.

```json
{
  "milestone_id": "string",                 // e.g., "voter_registration", "know_your_candidate"
  "title": "string",                        // Display title, e.g., "Register to Vote"
  "description": "string",                  // Short description of this step
  "order": "number",                        // Sort order in timeline (1, 2, 3...)
  "status": "not_started | in_progress | completed",
  "icon": "string",                         // Material icon name
  "completed_at": "timestamp | null",
  "tips": ["string"],                       // Contextual tips for this milestone
  "documents_needed": ["string"],           // Required docs for this step
  "updated_at": "timestamp"
}
```

**Milestone IDs** (canonical order):
1. `voter_registration` — Check/complete voter registration
2. `voter_id_card` — Obtain or verify Voter ID (EPIC)
3. `know_your_constituency` — Understand your constituency and candidates
4. `polling_station_locator` — Find your polling station
5. `documents_preparation` — Gather required identity documents
6. `polling_day_prep` — Know what to expect on polling day
7. `cast_your_vote` — Voting process walkthrough
8. `post_voting` — Verify vote, understand counting process

**Security Rule**: User can read own milestones; only Cloud Functions can write (via Admin SDK).

---

## 3. `/users/{userId}/conversations/{sessionId}`

Groups messages into logical chat sessions.

```json
{
  "session_id": "string",
  "started_at": "timestamp",
  "last_message_at": "timestamp",
  "message_count": "number",
  "persona_at_start": "string",             // Snapshot of persona when session began
  "summary": "string | null"                // AI-generated session summary (optional)
}
```

---

## 4. `/users/{userId}/conversations/{sessionId}/messages/{messageId}`

Individual chat messages within a session.

```json
{
  "message_id": "string",
  "role": "user | assistant | system",
  "content": "string",                      // Message text (markdown supported)
  "timestamp": "timestamp",
  "function_calls": [                       // If Gemini invoked tools
    {
      "name": "string",
      "args": "map",
      "result": "map | null"
    }
  ] | null,
  "metadata": {                             // Optional metadata
    "milestone_updated": "string | null",   // If this message triggered a milestone update
    "confidence": "number | null",          // Agent confidence score
    "sources": ["string"] | null            // Referenced knowledge sources
  }
}
```

**Security Rule**: User can read own messages; only Cloud Functions can write.

---

## 5. `/election_phases/{phaseId}`

Master data: canonical election phases with dates. Populated by the data-agent.

```json
{
  "phase_id": "string",                     // e.g., "nomination", "campaigning", "polling_phase_1"
  "title": "string",                        // "Nomination Period"
  "description": "string",                  // Detailed description
  "start_date": "timestamp",
  "end_date": "timestamp",
  "region": "string",                       // "national" or state code
  "election_type": "general | state | local",
  "status": "upcoming | active | completed",
  "key_deadlines": [
    {
      "label": "string",
      "date": "timestamp",
      "description": "string"
    }
  ],
  "order": "number"
}
```

**Security Rule**: Read-only for all authenticated users; write by Admin SDK only.

---

## 6. `/faqs/{faqId}`

Curated FAQ entries, searchable by topic and persona.

```json
{
  "faq_id": "string",
  "question": "string",
  "answer": "string",                       // Markdown-formatted answer
  "topic": "registration | voting_process | documents | results | general",
  "applicable_personas": ["first_time_voter", "returning_voter", ...],
  "tags": ["string"],
  "priority": "number",                     // Higher = more commonly asked
  "region": "national | string",            // "national" or state code
  "language": "en",
  "created_at": "timestamp",
  "updated_at": "timestamp"
}
```

**Security Rule**: Read-only for all authenticated users.

---

## 7. `/document_checklists/{checklistId}`

Required documents per persona and state.

```json
{
  "checklist_id": "string",
  "persona": "first_time_voter | returning_voter | election_worker | overseas_voter",
  "state": "string",                        // State code or "national"
  "title": "string",                        // "Documents for First-Time Voter in Karnataka"
  "documents": [
    {
      "name": "string",                     // "Aadhaar Card"
      "description": "string",              // "12-digit unique ID issued by UIDAI"
      "mandatory": "boolean",
      "alternatives": ["string"] | null,    // Acceptable substitutes
      "how_to_obtain": "string"             // Brief instructions
    }
  ],
  "updated_at": "timestamp"
}
```

**Security Rule**: Read-only for all authenticated users.

---

## 8. `/knowledge_base/{docId}`

Metadata index for documents stored in Cloud Storage (GCS). Used by the agent
for grounded retrieval.

```json
{
  "doc_id": "string",
  "title": "string",
  "category": "guide | law | process | form",
  "gcs_uri": "string",                      // gs://bucket/path/to/file
  "content_summary": "string",              // LLM-generated summary for quick retrieval
  "tags": ["string"],
  "applicable_personas": ["string"],
  "region": "national | string",
  "language": "en",
  "uploaded_at": "timestamp"
}
```

**Security Rule**: Read-only for all authenticated users.

---

## Firestore Security Rules (Summary)

```javascript
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    
    // Users: own data only
    match /users/{userId} {
      allow read, write: if request.auth != null && request.auth.uid == userId;
      
      // Milestones: read own, write via admin only
      match /milestones/{milestoneId} {
        allow read: if request.auth != null && request.auth.uid == userId;
        allow write: if false; // Admin SDK bypasses rules
      }
      
      // Conversations & messages: read own, write via admin only
      match /conversations/{sessionId} {
        allow read: if request.auth != null && request.auth.uid == userId;
        allow write: if false;
        
        match /messages/{messageId} {
          allow read: if request.auth != null && request.auth.uid == userId;
          allow write: if false;
        }
      }
    }
    
    // Public read-only collections
    match /election_phases/{phaseId} {
      allow read: if request.auth != null;
      allow write: if false;
    }
    
    match /faqs/{faqId} {
      allow read: if request.auth != null;
      allow write: if false;
    }
    
    match /document_checklists/{checklistId} {
      allow read: if request.auth != null;
      allow write: if false;
    }
    
    match /knowledge_base/{docId} {
      allow read: if request.auth != null;
      allow write: if false;
    }
  }
}
```

---

## Indexes Required

| Collection | Fields | Type |
|------------|--------|------|
| `faqs` | `topic` ASC, `priority` DESC | Composite |
| `faqs` | `applicable_personas` ARRAY_CONTAINS, `priority` DESC | Composite |
| `election_phases` | `region` ASC, `order` ASC | Composite |
| `election_phases` | `status` ASC, `order` ASC | Composite |
| `messages` (subcollection) | `timestamp` ASC | Single-field |
| `milestones` (subcollection) | `order` ASC | Single-field |
