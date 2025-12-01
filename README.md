# 🛡️ GuardianAngel - DMHPSS

<div align="center">
  <img src="docs/architecture-diagram.png" alt="GuardianAngel Architecture" width="800"/>
  
  ### Digital Mental Health and Psychological Support System for Students
  
  [![SIH 2025](https://img.shields.io/badge/SIH-2025-blue.svg)](https://sih.gov.in)
  [![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
  [![React Native](https://img.shields.io/badge/React_Native-0.81.5-61DAFB.svg)](https://reactnative.dev)
  [![Next.js](https://img.shields.io/badge/Next.js-15.2.3-black.svg)](https://nextjs.org)
  [![Django](https://img.shields.io/badge/Django-5.x-092E20.svg)](https://djangoproject.com)
  
  **An AI-powered platform for early detection and intervention of mental health challenges in higher education**
</div>

---

## 📋 Table of Contents

- [Problem Statement](#problem-statement)
- [Solution Overview](#solution-overview)
- [Key Features](#key-features)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Repository Structure](#repository-structure)
- [Quick Start](#quick-start)
- [Branch Guide](#branch-guide)
- [API Documentation](#api-documentation)
- [Screenshots](#screenshots)
- [Team](#team)
- [License](#license)

---

## 🎯 Problem Statement

Mental health challenges among students in higher education are on the rise:

- **Stress & Anxiety**: Academic pressure, career concerns, and social challenges
- **Bullying & Harassment**: Including cyberbullying across digital platforms
- **Lack of Support**: Stigma prevents students from seeking help
- **Limited Intervention**: Institutions lack tools for early detection

**GuardianAngel addresses these challenges through AI-powered detection and support.**

---

## 💡 Solution Overview

GuardianAngel is a comprehensive mental health support platform that:

1. **🎙️ Detects Bullying** - Real-time audio analysis with trigger word detection
2. **📊 Monitors Health** - Integration with wearables for stress indicators
3. **💬 Provides Support** - AI-powered chat for immediate assistance
4. **📝 Generates Reports** - Incident reports for counselors and parents
5. **🔒 Ensures Privacy** - Anonymous insights with data protection

---

## ✨ Key Features

### For Students
| Feature | Description |
|---------|-------------|
| 🎙️ **Audio Recording** | Record conversations with automatic bullying detection |
| 📱 **Mobile App** | Always-accessible support on iOS and Android |
| 💬 **AI Chat** | 24/7 supportive conversations with Guardian AI |
| 😊 **Mood Tracking** | Daily check-ins with trend visualization |
| 🆘 **Emergency Help** | One-tap access to crisis resources |

### For Counselors & Institutions
| Feature | Description |
|---------|-------------|
| 📊 **Dashboard** | Real-time overview of student wellness |
| 🚨 **Alert System** | Automatic notifications for incidents |
| 📈 **Analytics** | Trends and patterns across student body |
| 📝 **Reports** | Detailed incident reports with recommendations |
| 🔐 **Privacy Controls** | Role-based access to sensitive data |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                          CLIENT LAYER                                │
├──────────────────────────────┬──────────────────────────────────────┤
│      📱 Mobile App           │         🌐 Web Dashboard              │
│   (React Native + Expo)      │       (Next.js 15 + React)           │
│   - Audio Recording          │       - Admin Dashboard               │
│   - Health Tracking          │       - Incident Management           │
│   - Mood Journaling          │       - Health Analytics              │
└──────────────────────────────┴──────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────┐
│                          API LAYER                                   │
├──────────────────────────────┬──────────────────────────────────────┤
│      🐍 Django API           │         🧪 Flask Audio API            │
│   (Port 8000)                │       (Port 5001)                     │
│   - Authentication           │       - Audio Upload                  │
│   - Chat API                 │       - Speech-to-Text                │
│   - Health Analysis          │       - Trigger Detection             │
│   - Incident Management      │       - Sentiment Analysis            │
└──────────────────────────────┴──────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────┐
│                          AI/ML LAYER                                 │
├──────────────────────────────┬──────────────────────────────────────┤
│    🤖 Google ADK Agent       │         🧠 Analysis Engine            │
│   - Conversational AI        │       - NLP Processing                │
│   - Context Management       │       - Sentiment Classification      │
│   - Report Generation        │       - Pattern Recognition           │
└──────────────────────────────┴──────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────┐
│                          DATA LAYER                                  │
├────────────────┬───────────────────┬────────────────────────────────┤
│   🔥 Firebase  │   🌲 Pinecone     │        📁 Local Storage        │
│   - Auth       │   - Vector DB     │        - Audio Files           │
│   - Firestore  │   - Similarity    │        - Reports               │
│   - Storage    │   - Embeddings    │        - Processed Data        │
└────────────────┴───────────────────┴────────────────────────────────┘
```

---

## 🛠️ Tech Stack

### Frontend
| Technology | Version | Purpose |
|------------|---------|---------|
| **React Native** | 0.81.5 | Mobile app framework |
| **Expo** | ~53.0.0 | Development platform |
| **Next.js** | 15.2.3 | Web dashboard framework |
| **TypeScript** | 5.x | Type safety |
| **Tailwind CSS** | 3.4.17 | Styling |
| **ShadcnUI** | Latest | UI components |

### Backend
| Technology | Version | Purpose |
|------------|---------|---------|
| **Django** | 5.x | Main API framework |
| **Django-Ninja** | Latest | Fast API endpoints |
| **Flask** | 3.x | Audio processing API |
| **Python** | 3.11+ | Backend language |

### AI/ML
| Technology | Purpose |
|------------|---------|
| **Google ADK** | Agent Development Kit |
| **SpeechRecognition** | Audio transcription |
| **pydub + ffmpeg** | Audio processing |
| **Gemini** | LLM for chat |

### Data
| Technology | Purpose |
|------------|---------|
| **Firebase** | Auth, Firestore, Storage |
| **Pinecone** | Vector database |
| **SQLite** | Local development DB |

---

## 📂 Repository Structure

This repository uses a **branch-based organization**:

```
GuardianAngel-DMHPSS/
│
├── main                    # 🐍 Backend Services (Django + Flask)
│   ├── backend/
│   │   ├── ai_agent/       # Google ADK agent
│   │   ├── api/            # Django REST APIs
│   │   ├── guardian_angel/ # Django settings
│   │   └── audio_api.py    # Flask audio API
│   └── docs/
│
├── web-frontend            # 🌐 Next.js Web Application
│   ├── src/
│   │   ├── app/            # Next.js App Router
│   │   ├── components/     # React components
│   │   └── lib/            # Utilities
│   └── package.json
│
└── mobile-app              # 📱 React Native Application
    ├── src/
    │   ├── screens/        # App screens
    │   ├── services/       # API services
    │   └── config/         # Configuration
    ├── App.tsx
    └── package.json
```

---

## 🚀 Quick Start

### Prerequisites

- **Node.js** 20.x or higher
- **Python** 3.11+
- **ffmpeg** (for audio processing)
- **Firebase** project configured
- **Pinecone** account (optional)

### 1. Clone Repository

```bash
git clone https://github.com/chiraghontec/GuardianAngel-DMHPSS.git
cd GuardianAngel-DMHPSS
```

### 2. Start Backend Services

```bash
# Stay on main branch
git checkout main

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r backend/requirements.txt

# Start Django API (Terminal 1)
cd backend
python manage.py runserver 8000

# Start Flask Audio API (Terminal 2)
python audio_api.py  # Runs on port 5001
```

### 3. Start Web Frontend

```bash
# Switch to web-frontend branch
git checkout web-frontend

# Install dependencies
npm install

# Create .env.local (see .env.example)
cp .env.example .env.local

# Start development server
npm run dev  # Runs on port 3000
```

### 4. Start Mobile App

```bash
# Switch to mobile-app branch
git checkout mobile-app

# Install dependencies
npm install

# Configure backend IP in src/config/index.ts
# Use your computer's local IP address

# Start Expo
npx expo start
```

---

## 🌿 Branch Guide

| Branch | Content | Port | Command |
|--------|---------|------|---------|
| **`main`** | Backend (Django + Flask) | 8000, 5001 | `git checkout main` |
| **`web-frontend`** | Next.js Web App | 3000 | `git checkout web-frontend` |
| **`mobile-app`** | React Native App | 8081 | `git checkout mobile-app` |

### Switching Branches

```bash
# To work on backend
git checkout main

# To work on web dashboard
git checkout web-frontend

# To work on mobile app
git checkout mobile-app
```

---

## 📡 API Documentation

### Django API (Port 8000)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/chat/` | POST | Send message to AI |
| `/api/health-analysis/` | GET | Get health insights |
| `/api/incidents/` | GET/POST | Manage incidents |
| `/api/reports/` | GET | Get generated reports |
| `/api/adk/query` | POST | Query ADK agent |

### Flask Audio API (Port 5001)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/upload` | POST | Upload audio file |
| `/analyze/<id>` | GET | Get analysis results |
| `/health` | GET | API health check |

### Example: Upload Audio

```bash
curl -X POST http://localhost:5001/upload \
  -F "audio=@recording.m4a" \
  -H "Content-Type: multipart/form-data"
```

### Example: Chat with AI

```bash
curl -X POST http://localhost:8000/api/chat/ \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user123", "message": "I feel stressed today"}'
```

---

## 📸 Screenshots

### Mobile App

<div align="center">
  <img src="docs/screenshots/mobile-home.png" alt="Home Screen" width="250"/>
  <img src="docs/screenshots/mobile-recording.png" alt="Recording" width="250"/>
  <img src="docs/screenshots/mobile-health.png" alt="Health" width="250"/>
</div>

### Web Dashboard

<div align="center">
  <img src="docs/screenshots/web-dashboard.png" alt="Dashboard" width="800"/>
</div>

<div align="center">
  <img src="docs/screenshots/web-chat.png" alt="Chat" width="400"/>
  <img src="docs/screenshots/web-incidents.png" alt="Incidents" width="400"/>
</div>

---

## 🔧 Configuration

### Environment Variables

#### Backend (.env)
```env
# Firebase
FIREBASE_PROJECT_ID=your_project_id
FIREBASE_PRIVATE_KEY=your_private_key

# Pinecone
PINECONE_API_KEY=your_pinecone_key
PINECONE_INDEX=guardian-angel-dev

# Google AI
GOOGLE_API_KEY=your_google_api_key
```

#### Web Frontend (.env.local)
```env
NEXT_PUBLIC_FIREBASE_API_KEY=your_api_key
NEXT_PUBLIC_FIREBASE_PROJECT_ID=your_project_id
NEXT_PUBLIC_DJANGO_API_URL=http://localhost:8000
NEXT_PUBLIC_FLASK_API_URL=http://localhost:5001
```

#### Mobile App (src/config/index.ts)
```typescript
const LOCAL_IP = '192.168.1.3'; // Your computer's IP
export const config = {
  DJANGO_API_URL: `http://${LOCAL_IP}:8000`,
  FLASK_API_URL: `http://${LOCAL_IP}:5001`,
};
```

---

## 👥 Team

| Role | Responsibility |
|------|----------------|
| **Full Stack Developer** | Frontend & Backend integration |
| **AI/ML Engineer** | Agent development & NLP |
| **Mobile Developer** | React Native app |
| **UI/UX Designer** | User experience design |

---

## 📄 License

This project is developed for **Smart India Hackathon 2025**.

---

<div align="center">
  <h3>🌟 Built with ❤️ for Student Mental Health 🌟</h3>
  
  <p>
    <a href="https://github.com/chiraghontec/GuardianAngel-DMHPSS/tree/main">Backend</a> •
    <a href="https://github.com/chiraghontec/GuardianAngel-DMHPSS/tree/web-frontend">Web App</a> •
    <a href="https://github.com/chiraghontec/GuardianAngel-DMHPSS/tree/mobile-app">Mobile App</a>
  </p>
  
  <p>⭐ Star this repo if you find it helpful!</p>
</div>
