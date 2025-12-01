# 🌐 GuardianAngel Web Frontend

<div align="center">
  <img src="docs/screenshots/web-dashboard.png" alt="Web Dashboard" width="800"/>
  
  **Next.js 15 + React + TypeScript + Tailwind CSS + ShadcnUI**
  
  A modern, responsive web interface for the Digital Mental Health and Psychological Support System
</div>

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Setup & Installation](#setup--installation)
- [Environment Variables](#environment-variables)
- [Running the Application](#running-the-application)
- [Pages & Routes](#pages--routes)
- [Components](#components)
- [API Integration](#api-integration)
- [Styling Guide](#styling-guide)
- [Screenshots](#screenshots)

---

## 🎯 Overview

The GuardianAngel Web Frontend is a Next.js 15 application that provides:

- **Dashboard** for monitoring student mental health metrics
- **AI Chat Interface** for supportive conversations
- **Health Data Visualization** with charts and analytics
- **Incident Reports** for counselors and administrators
- **Admin Panel** for institutional management

---

## ✨ Features

### 🏠 Dashboard
- Real-time mental health metrics overview
- Quick access to recent alerts and incidents
- Summary cards for key statistics
- Activity timeline

### 💬 AI Guardian Chat
- Natural language conversation interface
- Real-time AI responses using Google ADK
- Conversation history
- Mood tracking integration

### 📊 Health Analytics
- Interactive charts (line, bar, pie)
- Sleep pattern analysis
- Stress level trends
- Heart rate variability insights

### 📝 Incident Management
- Bullying incident reports
- Alert severity classification
- Action tracking
- Export capabilities

### 👤 User Management
- Student profiles
- Counselor assignment
- Privacy-compliant data access
- Role-based permissions

---

## 🛠️ Tech Stack

| Technology | Version | Purpose |
|------------|---------|---------|
| **Next.js** | 15.2.3 | React framework with App Router |
| **React** | 19.0.0 | UI library |
| **TypeScript** | 5.x | Type safety |
| **Tailwind CSS** | 3.4.17 | Utility-first styling |
| **ShadcnUI** | Latest | Component library |
| **Firebase** | 11.7.1 | Authentication & database |
| **Recharts** | 2.x | Data visualization |
| **Axios** | 1.x | HTTP client |
| **Lucide React** | 0.x | Icons |

---

## 📁 Project Structure

```
src/
├── app/                    # Next.js App Router
│   ├── (app)/              # Authenticated routes
│   │   ├── chat/           # AI Chat page
│   │   ├── dashboard/      # Main dashboard
│   │   ├── health/         # Health analytics
│   │   ├── incidents/      # Incident reports
│   │   └── settings/       # User settings
│   ├── (auth)/             # Authentication routes
│   │   ├── login/          # Login page
│   │   └── signup/         # Registration page
│   ├── globals.css         # Global styles
│   ├── layout.tsx          # Root layout
│   └── page.tsx            # Landing page
│
├── components/             # Reusable components
│   ├── ui/                 # ShadcnUI components
│   │   ├── button.tsx
│   │   ├── card.tsx
│   │   ├── input.tsx
│   │   └── ...
│   ├── guardian-chat.tsx   # AI Chat component
│   ├── health-charts.tsx   # Health visualization
│   ├── incident-list.tsx   # Incident display
│   └── sidebar.tsx         # Navigation sidebar
│
├── contexts/               # React contexts
│   └── auth-context.tsx    # Authentication state
│
├── hooks/                  # Custom React hooks
│   ├── use-auth.ts         # Auth hook
│   └── use-health-data.ts  # Health data hook
│
├── lib/                    # Utility libraries
│   ├── backend-api.ts      # Backend API service
│   ├── firebase.ts         # Firebase configuration
│   ├── utils.ts            # Helper functions
│   └── validations.ts      # Form validations
│
├── types/                  # TypeScript definitions
│   └── index.ts            # Type exports
│
└── ai/                     # AI-related utilities
    └── genkit.ts           # AI client setup
```

---

## 🚀 Setup & Installation

### Prerequisites

- **Node.js** 20.x or higher
- **npm** or **yarn** or **pnpm**
- **Firebase** project configured

### Installation Steps

```bash
# 1. Clone the repository (if not already)
git clone https://github.com/chiraghontec/GuardianAngel-DMHPSS.git
cd GuardianAngel-DMHPSS

# 2. Switch to web-frontend branch
git checkout web-frontend

# 3. Install dependencies
npm install

# 4. Set up environment variables (see below)
cp .env.example .env.local

# 5. Run development server
npm run dev
```

---

## 🔐 Environment Variables

Create a `.env.local` file in the root directory:

```env
# Firebase Configuration
NEXT_PUBLIC_FIREBASE_API_KEY=your_firebase_api_key
NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN=your_project.firebaseapp.com
NEXT_PUBLIC_FIREBASE_PROJECT_ID=your_project_id
NEXT_PUBLIC_FIREBASE_STORAGE_BUCKET=your_project.appspot.com
NEXT_PUBLIC_FIREBASE_MESSAGING_SENDER_ID=your_sender_id
NEXT_PUBLIC_FIREBASE_APP_ID=your_app_id

# Backend API URLs
NEXT_PUBLIC_DJANGO_API_URL=http://localhost:8000
NEXT_PUBLIC_FLASK_API_URL=http://localhost:5001

# Optional: Pinecone (if using vector search from frontend)
PINECONE_API_KEY=your_pinecone_key
PINECONE_INDEX=guardian-angel-dev
```

---

## 🏃 Running the Application

### Development Mode

```bash
# Standard development server
npm run dev

# With Turbopack (faster)
npm run dev -- --turbo
```

The app will be available at `http://localhost:3000`

### Production Build

```bash
# Build for production
npm run build

# Start production server
npm start
```

### Linting & Type Checking

```bash
# Run ESLint
npm run lint

# Type check
npx tsc --noEmit
```

---

## 📄 Pages & Routes

| Route | Description | Auth Required |
|-------|-------------|---------------|
| `/` | Landing page | No |
| `/login` | User login | No |
| `/signup` | User registration | No |
| `/dashboard` | Main dashboard | Yes |
| `/chat` | AI Guardian chat | Yes |
| `/health` | Health analytics | Yes |
| `/incidents` | Incident reports | Yes |
| `/settings` | User settings | Yes |

---

## 🧩 Components

### Core Components

#### `<GuardianChat />`
AI-powered chat interface for supportive conversations.

```tsx
import { GuardianChat } from '@/components/guardian-chat';

export default function ChatPage() {
  return <GuardianChat userId="user_123" />;
}
```

#### `<HealthCharts />`
Interactive health data visualization.

```tsx
import { HealthCharts } from '@/components/health-charts';

export default function HealthPage() {
  return <HealthCharts data={healthData} />;
}
```

### UI Components (ShadcnUI)

All ShadcnUI components are in `src/components/ui/`:

- `Button` - Action buttons with variants
- `Card` - Content containers
- `Input` - Form inputs
- `Dialog` - Modal dialogs
- `Dropdown` - Dropdown menus
- `Tabs` - Tabbed navigation
- `Toast` - Notifications

---

## 🔌 API Integration

### Backend API Service (`src/lib/backend-api.ts`)

```typescript
import { backendApi } from '@/lib/backend-api';

// Chat with AI
const response = await backendApi.chat(userId, message);

// Get health analysis
const analysis = await backendApi.getHealthAnalysis(userId);

// Get incidents
const incidents = await backendApi.getIncidents();
```

### API Endpoints Used

| Method | Endpoint | Service | Description |
|--------|----------|---------|-------------|
| POST | `/api/chat/` | Django | Send chat message |
| GET | `/api/health-analysis/` | Django | Get health analysis |
| GET | `/api/incidents/` | Django | List incidents |
| POST | `/upload` | Flask | Upload audio file |
| GET | `/analyze/{id}` | Flask | Get audio analysis |

---

## 🎨 Styling Guide

### Tailwind CSS Configuration

The project uses a custom Tailwind configuration with:

- **Custom Colors**: Brand colors for consistent theming
- **Dark Mode**: Class-based dark mode support
- **Animations**: Smooth transitions and animations

### Color Palette

```css
/* Primary Colors */
--primary: 222.2 47.4% 11.2%;
--primary-foreground: 210 40% 98%;

/* Accent Colors */
--accent: 210 40% 96.1%;
--accent-foreground: 222.2 47.4% 11.2%;

/* Status Colors */
--destructive: 0 84.2% 60.2%;  /* Red - alerts */
--warning: 38 92% 50%;          /* Orange - warnings */
--success: 142 76% 36%;         /* Green - positive */
```

### Responsive Breakpoints

```css
sm: 640px   /* Mobile landscape */
md: 768px   /* Tablet */
lg: 1024px  /* Desktop */
xl: 1280px  /* Large desktop */
2xl: 1536px /* Extra large */
```

---

## 📸 Screenshots

### Dashboard
<img src="docs/screenshots/web-dashboard.png" alt="Dashboard" width="700"/>

*Main dashboard showing mental health metrics and recent activity*

### AI Chat Interface
<img src="docs/screenshots/web-chat.png" alt="Chat Interface" width="700"/>

*Supportive AI conversation interface*

### Health Analytics
<img src="docs/screenshots/web-health.png" alt="Health Analytics" width="700"/>

*Interactive health data visualization*

### Incident Reports
<img src="docs/screenshots/web-incidents.png" alt="Incidents" width="700"/>

*Bullying incident management interface*

---

## 🔗 Related Branches

- **`main`** - Backend services (Django + Flask)
- **`mobile-app`** - React Native mobile application
- **`docs`** - Documentation and assets

---

## 📝 License

This project is part of SIH 2025 submission.

---

<div align="center">
  <p>Built with ❤️ for student mental health support</p>
  <p>
    <a href="https://github.com/chiraghontec/GuardianAngel-DMHPSS">Main Repository</a> •
    <a href="https://github.com/chiraghontec/GuardianAngel-DMHPSS/tree/main">Backend</a> •
    <a href="https://github.com/chiraghontec/GuardianAngel-DMHPSS/tree/mobile-app">Mobile App</a>
  </p>
</div>
