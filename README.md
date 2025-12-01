# 🛡️ GuardianAngel - DMHPSS

## Digital Mental Health and Psychological Support System for Students in Higher Education

[![SIH 2025](https://img.shields.io/badge/SIH-2025-blue.svg)](https://www.sih.gov.in/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.12+-blue.svg)](https://python.org)
[![React Native](https://img.shields.io/badge/React%20Native-0.81-61DAFB.svg)](https://reactnative.dev)
[![Next.js](https://img.shields.io/badge/Next.js-15-black.svg)](https://nextjs.org)

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Problem Statement](#-problem-statement)
- [Solution](#-solution)
- [Architecture](#-architecture)
- [Technology Stack](#-technology-stack)
- [Features](#-features)
- [Repository Structure](#-repository-structure)
- [Getting Started](#-getting-started)
- [API Documentation](#-api-documentation)
- [Screenshots](#-screenshots)
- [Team](#-team)
- [License](#-license)

---

## 🎯 Overview

**GuardianAngel** is a comprehensive Digital Mental Health and Psychological Support System designed specifically for students in higher education institutions. The platform leverages AI-powered early detection and intervention mechanisms to address rising mental health challenges including stress, anxiety, bullying, and burnout among college students.

### Key Objectives

1. **Early Detection**: AI-powered analysis of audio conversations and health data to identify potential mental health concerns
2. **Real-time Intervention**: Immediate alerts and recommendations when concerning patterns are detected
3. **Stigma-free Support**: Anonymous, accessible mental health support through mobile and web platforms
4. **Institutional Integration**: Dashboards and reports for counselors, parents, and administrators

---

## 🔴 Problem Statement

Mental health challenges among students in higher education are at an all-time high:

- **📈 Rising Issues**: Stress, anxiety, depression, bullying, and academic burnout
- **🚫 Lack of Intervention**: No structured, stigma-free mental health support in most colleges
- **⏰ Late Detection**: Mental health issues often go unnoticed until they become severe
- **🔒 Privacy Concerns**: Students hesitate to seek help due to stigma and privacy fears

---

## ✅ Solution

GuardianAngel provides a multi-layered approach to student mental health:

```
┌─────────────────────────────────────────────────────────────────┐
│                    GUARDIAN ANGEL ECOSYSTEM                      │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  📱 Mobile App          🌐 Web Dashboard         🤖 AI Agent     │
│  ─────────────          ───────────────          ──────────      │
│  • Audio Recording      • Admin Dashboard        • Google ADK    │
│  • Health Tracking      • Incident Reports       • NLP Analysis  │
│  • Real-time Alerts     • Student Analytics      • Trigger Word  │
│  • Chat Support         • Counselor Portal         Detection     │
│                                                                  │
├─────────────────────────────────────────────────────────────────┤
│                         BACKEND SERVICES                         │
│  ─────────────────────────────────────────────────────────────  │
│  Django API (Port 8000)  │  Flask Audio API (Port 5001)         │
│  • RESTful Endpoints     │  • Audio Processing                   │
│  • ADK Agent Integration │  • Speech-to-Text                     │
│  • Data Management       │  • Bullying Detection                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🏗️ Architecture

### System Architecture Diagram

```
                                    ┌──────────────────┐
                                    │   Firebase Auth  │
                                    │   & Firestore    │
                                    └────────┬─────────┘
                                             │
┌─────────────┐    ┌─────────────┐    ┌─────┴─────┐    ┌─────────────┐
│   Mobile    │───▶│   Django    │───▶│  Pinecone │◀───│  Google ADK │
│    App      │    │   Backend   │    │  Vector   │    │  AI Agent   │
│  (Expo/RN)  │    │  (Port 8000)│    │    DB     │    │             │
└─────────────┘    └──────┬──────┘    └───────────┘    └─────────────┘
                          │
┌─────────────┐    ┌──────┴──────┐
│    Web      │───▶│   Flask     │
│  Frontend   │    │  Audio API  │
│  (Next.js)  │    │ (Port 5001) │
└─────────────┘    └─────────────┘
```

### Data Flow

1. **Audio Capture** → Mobile app records audio when trigger words detected
2. **Transcription** → Audio converted to text using Google Speech Recognition
3. **Analysis** → AI agent analyzes text for bullying/mental health indicators
4. **Vectorization** → Data stored in Pinecone for pattern detection
5. **Alert Generation** → Real-time alerts sent to relevant stakeholders
6. **Report Generation** → Comprehensive incident reports for follow-up

---

## 🛠️ Technology Stack

### Backend

| Technology | Purpose | Version |
|------------|---------|---------|
| **Python** | Primary backend language | 3.12+ |
| **Django** | Web framework | 5.x |
| **Django-Ninja** | Fast API endpoints | Latest |
| **Flask** | Audio processing microservice | 3.x |
| **Google ADK** | AI Agent Development Kit | 1.19.0 |
| **SpeechRecognition** | Audio transcription | 3.14+ |
| **Pydub** | Audio format conversion | 0.25+ |
| **FFmpeg** | Media processing | 8.x |

### Frontend - Web

| Technology | Purpose | Version |
|------------|---------|---------|
| **Next.js** | React framework | 15.2.3 |
| **TypeScript** | Type-safe JavaScript | 5.x |
| **Tailwind CSS** | Utility-first CSS | 3.x |
| **Shadcn/UI** | Component library | Latest |
| **Firebase** | Authentication | 11.x |

### Frontend - Mobile

| Technology | Purpose | Version |
|------------|---------|---------|
| **React Native** | Mobile framework | 0.81.5 |
| **Expo** | Development platform | SDK 53 |
| **TypeScript** | Type-safe JavaScript | 5.x |
| **Expo AV** | Audio recording | Latest |

### Data & AI

| Technology | Purpose |
|------------|---------|
| **Pinecone** | Vector database for embeddings |
| **Firebase/Firestore** | Structured data storage |
| **Google Gemini** | LLM for analysis |
| **Google ADK** | Agent orchestration |

---

## ✨ Features

### 🎤 Audio Analysis & Bullying Detection

- Real-time audio recording with trigger word detection
- Speech-to-text transcription using Google Speech Recognition
- AI-powered sentiment and bullying analysis
- Automatic incident report generation

### 📊 Health Data Integration

- Samsung Health CSV data import and analysis
- Mental health pattern detection from biometric data
- Sleep, heart rate, and activity correlation
- Anomaly detection for early intervention

### 💬 AI Chat Support

- Google ADK-powered conversational AI
- Mental health-focused responses
- Resource recommendations
- Crisis intervention protocols

### 📈 Dashboard & Analytics

- Real-time incident monitoring
- Student wellness trends
- Institutional analytics
- Counselor workload management

### 🔔 Alert System

- Multi-tier severity levels (Low, Medium, High, Critical)
- Push notifications to relevant stakeholders
- Escalation protocols for emergencies
- Anonymous reporting options

---

## 📁 Repository Structure

This repository is organized into multiple branches for different components:

```
GuardianAngel-DMHPSS/
│
├── main                    # Backend (Django + Flask) + Documentation
│   ├── backend/
│   │   ├── api/           # Django API endpoints
│   │   ├── ai_agent/      # Google ADK agent
│   │   ├── audio_api.py   # Flask audio service
│   │   └── ...
│   ├── docs/              # Documentation
│   └── README.md          # This file
│
├── web-frontend           # Next.js Web Application
│   ├── src/
│   │   ├── app/          # Next.js app router
│   │   ├── components/   # React components
│   │   └── lib/          # Utilities
│   └── README.md         # Web-specific docs
│
└── mobile-app             # React Native Mobile App
    ├── src/
    │   ├── screens/      # App screens
    │   ├── services/     # API services
    │   └── components/   # RN components
    └── README.md         # Mobile-specific docs
```

### Branch Overview

| Branch | Description | Status |
|--------|-------------|--------|
| `main` | Backend services + Documentation | ✅ Active |
| `web-frontend` | Next.js web application | ✅ Active |
| `mobile-app` | React Native mobile app | ✅ Active |

---

## 🚀 Getting Started

### Prerequisites

- Python 3.12+
- Node.js 20.x+
- FFmpeg (for audio processing)
- Git

### Quick Start

#### 1. Clone the Repository

```bash
git clone https://github.com/chiraghontec/GuardianAngel-DMHPSS.git
cd GuardianAngel-DMHPSS
```

#### 2. Backend Setup

```bash
# Install Python dependencies
pip install -r requirements.txt

# Start Django server
python manage.py runserver 0.0.0.0:8000

# In another terminal, start Flask audio API
python audio_api.py
```

#### 3. Web Frontend Setup

```bash
# Switch to web branch
git checkout web-frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

#### 4. Mobile App Setup

```bash
# Switch to mobile branch
git checkout mobile-app

# Install dependencies
npm install

# Start Expo
npx expo start
```

### Environment Variables

Create `.env` files in respective directories:

**Backend (.env)**
```env
GOOGLE_API_KEY=your_gemini_api_key
PINECONE_API_KEY=your_pinecone_key
PINECONE_INDEX=guardian-angel-dev
```

**Web Frontend (.env.local)**
```env
NEXT_PUBLIC_FIREBASE_API_KEY=your_firebase_key
NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN=your_domain
NEXT_PUBLIC_FIREBASE_PROJECT_ID=your_project_id
```

**Mobile App (config)**
```typescript
// Update src/config/index.ts
const LOCAL_IP = 'your_local_ip';
```

---

## 📚 API Documentation

### Django API Endpoints (Port 8000)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/health` | GET | Health check |
| `/api/adk/chat` | POST | AI chat interaction |
| `/api/adk/chat/history` | GET | Chat history |
| `/api/incidents` | GET/POST | Incident management |
| `/api/reports` | GET/POST | Report generation |
| `/api/alerts` | GET | Alert notifications |

### Flask Audio API Endpoints (Port 5001)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/audio/health` | GET | Service health check |
| `/api/audio/upload` | POST | Upload & analyze audio |
| `/api/audio/analyze-text` | POST | Analyze text for triggers |
| `/api/audio/emergency-alert` | POST | Create emergency alert |

---

## 📸 Screenshots

### Mobile App

| Dashboard | Audio Recording | Analysis Results |
|-----------|-----------------|------------------|
| ![Dashboard](docs/screenshots/mobile-dashboard.png) | ![Recording](docs/screenshots/mobile-recording.png) | ![Analysis](docs/screenshots/mobile-analysis.png) |

### Web Dashboard

| Admin Dashboard | Incident Reports | Analytics |
|-----------------|------------------|-----------|
| ![Admin](docs/screenshots/web-dashboard.png) | ![Reports](docs/screenshots/web-reports.png) | ![Analytics](docs/screenshots/web-analytics.png) |

---

## 🔧 Configuration

### Trigger Words

The system uses configurable trigger words for detection. Edit `trigger_words.json`:

```json
{
  "bullying_triggers": ["stupid", "idiot", "loser", "hate you"],
  "severe_triggers": ["kill yourself", "die", "suicide"],
  "depression_triggers": ["hopeless", "depressed", "worthless"],
  "anxiety_triggers": ["anxious", "worried", "panic", "scared"]
}
```

### Severity Levels

| Level | Score Range | Action |
|-------|-------------|--------|
| Low | 1-3 | Log & Monitor |
| Medium | 4-6 | Alert Counselor |
| High | 7-8 | Immediate Notification |
| Critical | 9-10 | Emergency Protocol |

---

## 👥 Team

**Smart India Hackathon 2025**

| Role | Name |
|------|------|
| Team Lead | [Your Name] |
| Backend Developer | [Name] |
| Frontend Developer | [Name] |
| Mobile Developer | [Name] |
| AI/ML Engineer | [Name] |
| UI/UX Designer | [Name] |

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- Smart India Hackathon 2025 organizers
- Google for ADK and Gemini API
- Pinecone for vector database
- Firebase for authentication services

---

<div align="center">

**Made with ❤️ for Student Mental Health**

[Report Bug](https://github.com/chiraghontec/GuardianAngel-DMHPSS/issues) · [Request Feature](https://github.com/chiraghontec/GuardianAngel-DMHPSS/issues)

</div>
