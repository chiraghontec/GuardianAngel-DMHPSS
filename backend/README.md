# 🔧 GuardianAngel Backend

Backend services for the Digital Mental Health and Psychological Support System.

## 📋 Overview

The backend consists of two main services:

1. **Django API Server** (Port 8000) - Main REST API with Google ADK agent integration
2. **Flask Audio API** (Port 5001) - Audio processing and transcription service

## 🏗️ Architecture

```
backend/
├── api/                    # Django REST API app
│   ├── views.py           # API endpoints
│   ├── models.py          # Data models
│   └── urls.py            # URL routing
│
├── ai_agent/              # Google ADK Agent
│   ├── google_adk_agent.py    # Main agent implementation
│   ├── tools.py               # Agent tools
│   └── prompts.py             # System prompts
│
├── guardian_angel/        # Django project settings
│   ├── settings.py        # Project configuration
│   └── urls.py            # Root URL configuration
│
├── audio_api.py           # Flask audio processing service
├── audio_processor.py     # Audio transcription & analysis
├── trigger_words.json     # Configurable trigger words
│
├── manage.py              # Django management script
└── requirements.txt       # Python dependencies
```

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- FFmpeg (for audio processing)
- pip (Python package manager)

### Installation

```bash
# Navigate to backend directory
cd backend

# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install FFmpeg (macOS)
brew install ffmpeg

# Install FFmpeg (Ubuntu/Debian)
sudo apt-get install ffmpeg
```

### Environment Setup

Create a `.env` file in the backend directory:

```env
# Google AI
GOOGLE_API_KEY=your_gemini_api_key

# Pinecone Vector DB
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_INDEX=guardian-angel-dev

# Django
DEBUG=True
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0
```

### Running the Services

#### Terminal 1 - Django API Server

```bash
cd backend
python manage.py migrate  # First time only
python manage.py runserver 0.0.0.0:8000
```

#### Terminal 2 - Flask Audio API

```bash
cd backend
python audio_api.py
```

### Verify Services

```bash
# Test Django API
curl http://localhost:8000/api/health

# Test Flask Audio API
curl http://localhost:5001/api/audio/health
```

## 📚 API Documentation

### Django API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/health` | GET | Health check |
| `/api/adk/chat` | POST | AI chat interaction |
| `/api/adk/chat/history` | GET | Get chat history |
| `/api/incidents` | GET/POST | Incident management |
| `/api/reports` | GET/POST | Report generation |

### Flask Audio API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/audio/health` | GET | Service health check |
| `/api/audio/upload` | POST | Upload & analyze audio |
| `/api/audio/analyze-text` | POST | Analyze text for triggers |
| `/api/audio/emergency-alert` | POST | Create emergency alert |

## 🎤 Audio Processing

### Supported Formats
- WAV, MP3, M4A, FLAC, OGG, MP4

### Processing Pipeline
```
Audio → FFmpeg Conversion → Speech-to-Text → Trigger Analysis → Results
```

## 🐛 Troubleshooting

**FFmpeg not found**: `brew install ffmpeg` (macOS)

**Port in use**: `lsof -i :8000` then `kill -9 <PID>`

---

**[← Back to Main README](../README.md)**
