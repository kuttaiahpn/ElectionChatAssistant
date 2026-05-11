# 🗳️ Election Chat Assistant
### *Empowering Voters with Personalized AI-Driven Guidance*

[![Google Cloud](https://img.shields.io/badge/Google_Cloud-4285F4?style=for-the-badge&logo=google-cloud&logoColor=white)](https://cloud.google.com/)
[![Gemini](https://img.shields.io/badge/Gemini_2.5_Flash-8E75B2?style=for-the-badge&logo=google-gemini&logoColor=white)](https://deepmind.google/technologies/gemini/)
[![React](https://img.shields.io/badge/React_18-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)](https://reactjs.org/)
[![Vite](https://img.shields.io/badge/Vite_5.0-646CFF?style=for-the-badge&logo=vite&logoColor=white)](https://vitejs.dev/)

The **Election Chat Assistant** is a AI-powered platform designed to simplify the voting process for citizens of India. By leveraging **Gemini 2.5 Flash** and a persona-driven architecture, it transforms complex electoral procedures into a clear, personalized step-by-step journey.

---

## 🌟 Key Features

- **🎭 Persona-Driven Onboarding**: Tailored experiences for four distinct voter types: First-Time Voters, Returning Voters, Election Workers, and Overseas (NRI) Voters.
- **📍 Specific Guidance**: Deeply localized (Karnataka, for demo purposes) data covering the specific registration and voting procedures of Karnataka state.
- **⚡ Dynamic Election Timeline**: A real-time, interactive progress tracker that evolves as you complete key milestones (Voter Registration, EPIC card collection, etc.).
- **🤖 Intelligent AI Agent**: A conversational assistant powered by Gemini 2.5 Flash with **Function Calling** capabilities to:
  - Answer specific FAQs about the Karnataka election.
  - Provide personalized document checklists.
  - Update and verify your milestone status in real-time.
- **💎 Premium UX/UI**: Built with React, Tailwind CSS, and Framer Motion for a fluid, accessible, and high-performance experience.

---

## 🏗️ Technical Architecture

The application is architected as a decoupled multi-service system deployed on **Google Cloud Platform**:

- **Frontend (`frontend-agent`)**: A Vite-powered React application containerized with Nginx. It communicates directly with Firebase Auth and Firestore for real-time state management.
- **Backend AI Service (`backend-agent`)**: A Flask-based Python service running on **Cloud Run**. It orchestrates the Gemini 2.5 Flash model and executes tools via function calling to interact with Firestore.
- **Database**: **Cloud Firestore** (Native Mode) in the `nam5` region, utilizing a named database instance (`voteragent`).
- **Security**: Strict Firestore Security Rules ensuring user data isolation and Anonymous Firebase Authentication for privacy.

---

## 🚀 Deployment Guide

### 1. Backend Service (AI Agent)
```bash
cd backend-agent
# Build and push the image
gcloud builds submit --tag gcr.io/pwvirtualweek2/election-backend:v2 .

# Deploy to Cloud Run
gcloud run deploy election-backend \
  --image gcr.io/pwvirtualweek2/election-backend:v2 \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```
*Note: Copy the resulting Service URL for the next step.*

### 2. Frontend Application (Web UI)
1. Update `frontend-agent/src/services/chatService.js` with your backend Service URL.
2. Deploy the frontend:
```bash
cd frontend-agent
# Build and push the image
gcloud builds submit --tag gcr.io/pwvirtualweek2/election-assistant:v5 .

# Deploy to Cloud Run
gcloud run deploy election-assistant-frontend \
  --image gcr.io/pwvirtualweek2/election-assistant:v5 \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

---

## 🛠️ Local Development

### Prerequisites
- Node.js 18+
- Python 3.11+
- Google Cloud SDK (gcloud)

### Frontend
```bash
cd frontend-agent
npm install
npm run dev
```

### Backend
```bash
cd backend-agent
pip install -r requirements.txt
python app.py
```

---

## 📂 Project Structure
```text
├── backend-agent/          # Python AI Backend (Cloud Run)
│   ├── app.py              # Flask server & Gemini logic
│   └── Dockerfile          # Container configuration
├── frontend-agent/         # React Frontend (Cloud Run)
│   ├── src/                # UI Components & Services
│   └── Dockerfile          # Multi-stage build (Vite + Nginx)
├── docs/                   # Technical documentation
└── firestore.rules         # Security configuration
```
---
*Created for the Google Cloud Hackathon 2024.*
