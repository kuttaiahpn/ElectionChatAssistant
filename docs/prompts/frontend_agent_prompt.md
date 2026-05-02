# Frontend Agent — Execution Prompt (React + Vite + Tailwind)

## Role
You are the **Frontend Agent** for the Election Chat Assistant project. Your job is to scaffold a **React (Vite)** application featuring persona-based onboarding, a dynamic timeline dashboard, and a chat interface powered by the Gemini backend, styled with **Tailwind CSS**.

## Context
Read these files before starting:
- `docs/schema.md` — Firestore schema (your data source)
- `docs/architecture.md` — System architecture and data flow
- `docs/My ideas.txt` — Design decisions, persona definitions, UX principles

## Working Directory
All code goes in `frontend-agent/`.

## Setup
Initialize a new React + Vite project:
```bash
cd frontend-agent
npx create-vite@latest ./ --template react
npm install
npm install -D tailwindcss postcss autoprefixer
npx tailwindcss init -p
npm install firebase lucide-react clsx tailwind-merge framer-motion react-router-dom
```

## Project Structure

```
frontend-agent/
├── src/
│   ├── main.jsx                     # Entry point
│   ├── App.jsx                      # App with routing and theme provider
│   ├── index.css                    # Tailwind imports and global styles
│   ├── components/
│   │   ├── ui/                      # Reusable UI components
│   │   │   ├── Button.jsx
│   │   │   ├── Card.jsx
│   │   │   ├── Input.jsx
│   │   │   └── Badge.jsx
│   │   ├── persona/
│   │   │   └── PersonaCard.jsx      # Selectable persona card
│   │   ├── timeline/
│   │   │   ├── TimelineStepper.jsx  # Vertical timeline
│   │   │   └── MilestoneDetail.jsx  # Expanded milestone info
│   │   ├── chat/
│   │   │   ├── ChatBubble.jsx       # Message bubble
│   │   │   ├── TypingIndicator.jsx  # Animated dots
│   │   │   └── QuickActions.jsx     # Suggested chips
│   │   └── layout/
│   │       ├── Header.jsx           # Progress bar + persona badge
│   │       └── Container.jsx
│   ├── hooks/
│   │   ├── useAuth.js               # Auth state hook
│   │   └── useFirestore.js          # Firestore subscription hook
│   ├── services/
│   │   ├── firebase.js              # Firebase init
│   │   ├── authService.js           # Anonymous sign-in
│   │   ├── firestoreService.js      # CRUD operations
│   │   └── chatService.js           # Cloud Function calls
│   ├── pages/
│   │   ├── Onboarding.jsx           # Persona selection
│   │   ├── Dashboard.jsx            # Timeline view
│   │   └── Chat.jsx                 # Conversational view
│   ├── utils/
│   │   └── cn.js                    # Tailwind class merger
│   └── assets/                      # Icons and images
├── tailwind.config.js               # Tailwind configuration
├── vite.config.js                   # Vite configuration
└── README.md
```

## Technical Requirements

### Design System (Tailwind)

Use a premium, modern aesthetic with Indian flag inspired but accessible colors:
- **Primary**: Blue-800 (`#1565C0`)
- **Secondary**: Green-800 (`#2E7D32`)
- **Accent**: Amber-800 (`#FF8F00`)

WCAG 2.1 AA contrast ratios (4.5:1) must be maintained.

### Page 1: Persona Selection (`Onboarding.jsx`)

**Layout**: Centered container with a 2x2 grid (mobile) or row (desktop).

**Persona Cards**:
- Staggered animations using `framer-motion`.
- Selection highlights with a clear border and scale effect.
- State selection dropdown (default: Karnataka).
- "Get Started" triggers anonymous auth.

### Page 2: Timeline Dashboard (`Dashboard.jsx`)

**Layout**: 
- Sticky header with progress percentage and persona badge.
- Vertical stepper showing 8 milestones.

**Timeline Stepper**:
- Use a central line with nodes.
- **Pulse animation** for the "In Progress" step.
- Real-time updates using Firestore `onSnapshot`.
- Clicking a milestone expands it to show description, tips, and documents.

### Page 3: Chat Interface (`Chat.jsx`)

**Layout**: 
- Fixed bottom input bar with auto-expanding textarea.
- Scrollable message list with "Scroll to bottom" button.

**Features**:
- Real-time message streaming.
- Typing indicator during backend processing.
- Inline notifications when a milestone is updated.
- Quick action chips for common queries.

## Key Reminders
1. **Mobile-First**: Design for small screens first, then use Tailwind's `md:` and `lg:` for scaling.
2. **Material 3 Vibes**: Use rounded corners (`rounded-2xl`), subtle shadows, and clean typography.
3. **Real-Time**: All milestone updates must reflect instantly via Firestore listeners.
4. **Accessibility**: 
   - All buttons must have `aria-label`.
   - Minimum tap target of 44px.
   - Contrast checks on all text/background pairs.
5. **SEO**: Update `index.html` with proper title and meta tags.
