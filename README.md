# Election Chat Assistant

A persona-driven, AI-powered election guide that transforms the complex election process into a personalized, step-by-step journey using Gemini 2.5 Flash, Flutter Web, and Firebase.

## Architecture & Design
Refer to the `docs/` folder for detailed system documentation:
- [Architecture](docs/architecture.md)
- [Firestore Schema](docs/schema.md)
- [Design Decisions](docs/My%20ideas.txt)

## Project Details
- **GCP Project ID**: `pwvirtualweek2`
- **Firestore DB**: `voteragent` (Region: `nam5`)
- **GCS Bucket**: `electiondocuments-agent`
- **Focus Region**: Karnataka, India

## Manual Setup Steps (Firebase Console)
Since Firebase CLI is not being used locally, perform these steps in the Firebase Console:

### 1. Firestore Rules
Go to **Firestore Database** > **Rules** and paste the contents of `firestore.rules`.

### 2. Firestore Indexes
Go to **Firestore Database** > **Indexes** > **Composite** and manually create these indexes:
- Collection: `faqs`, Fields: `topic` (Ascending), `priority` (Descending)
- Collection: `faqs`, Fields: `applicable_personas` (Arrays), `priority` (Descending)
- Collection: `election_phases`, Fields: `region` (Ascending), `order` (Ascending)
- Collection: `election_phases`, Fields: `status` (Ascending), `order` (Ascending)

## Workstreams
This repository is broken into three agent workstreams:
1. `data-agent/`: Synthetic data generation with Gemini 2.5 Flash
2. `backend-agent/`: Firebase Cloud Functions powering the Gemini agent & function calling
3. `frontend-agent/`: React (Vite) UI with Tailwind CSS (Persona Onboarding, Timeline Dashboard, Chat)

## Deployment (Cloud Run)
Both the backend functions and the React frontend will be containerized and deployed using Google Cloud Run. Deployment instructions will be provided via `gcloud` CLI commands.

## License
Apache 2.0
