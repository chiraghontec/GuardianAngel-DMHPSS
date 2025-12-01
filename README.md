# 📱 GuardianAngel Mobile App

<div align="center">
  <img src="docs/screenshots/mobile-home.png" alt="Mobile Home Screen" width="300"/>
  
  **React Native + Expo + TypeScript**
  
  A mobile-first application for the Digital Mental Health and Psychological Support System
</div>

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Setup & Installation](#setup--installation)
- [Environment Configuration](#environment-configuration)
- [Running the Application](#running-the-application)
- [Screens](#screens)
- [Services](#services)
- [Audio Recording Feature](#audio-recording-feature)
- [API Integration](#api-integration)
- [Screenshots](#screenshots)

---

## 🎯 Overview

The GuardianAngel Mobile App is a React Native application built with Expo that provides:

- **Audio Recording & Analysis** for real-time bullying detection
- **Health Data Monitoring** with smartwatch integration
- **Mood Tracking** for mental wellness assessment
- **Emergency Support** with quick access to help resources
- **Offline Capability** for essential features

---

## ✨ Features

### 🎙️ Audio Recording & Analysis
- **Real-time recording** with voice activity detection
- **Trigger word detection** for bullying phrases
- **Sentiment analysis** of transcribed conversations
- **Automatic incident alerts** when harmful content detected
- **Secure audio upload** to backend for analysis

### 📊 Health Monitoring
- **Samsung Health integration** for wearable data
- **Sleep pattern tracking**
- **Heart rate monitoring**
- **Stress level indicators**
- **Activity tracking**

### 😊 Mood Tracking
- **Daily mood check-ins**
- **Mood history visualization**
- **Trend analysis over time**
- **Personalized insights**

### 🆘 Emergency Support
- **One-tap emergency contact**
- **Crisis helpline quick dial**
- **Location sharing** (with consent)
- **Panic button feature**

### 🏠 Dashboard
- **Wellness score overview**
- **Recent activity summary**
- **Quick action buttons**
- **Notification center**

---

## 🛠️ Tech Stack

| Technology | Version | Purpose |
|------------|---------|---------|
| **React Native** | 0.81.5 | Cross-platform mobile framework |
| **Expo** | ~53.0.0 | Development platform |
| **TypeScript** | 5.x | Type safety |
| **Expo AV** | ~15.1.2 | Audio recording |
| **Expo Router** | ~5.1.0 | Navigation |
| **Axios** | 1.9.0 | HTTP client |
| **React Native Safe Area** | 7.1.0 | Safe area handling |

---

## 📁 Project Structure

```
GuardianAngel-Mobile/
├── App.tsx                 # Main application entry
├── index.ts                # App registration
├── app.json                # Expo configuration
├── package.json            # Dependencies
├── tsconfig.json           # TypeScript config
│
├── assets/                 # Static assets
│   ├── icon.png            # App icon
│   ├── splash-icon.png     # Splash screen icon
│   └── adaptive-icon.png   # Android adaptive icon
│
└── src/
    ├── components/         # Reusable components
    │   └── (shared UI components)
    │
    ├── config/             # Configuration files
    │   └── index.ts        # API URLs & settings
    │
    ├── screens/            # Application screens
    │   ├── HomeScreen.tsx              # Main dashboard
    │   ├── AudioRecordingScreen.tsx    # Recording & analysis
    │   ├── HealthDashboardScreen.tsx   # Health metrics
    │   ├── MoodTrackingScreen.tsx      # Mood journal
    │   └── SettingsScreen.tsx          # App settings
    │
    ├── services/           # API & business logic
    │   ├── apiService.ts   # Backend API calls
    │   ├── audioService.ts # Audio handling
    │   ├── healthService.ts# Health data
    │   └── storageService.ts# Local storage
    │
    └── types/              # TypeScript definitions
        └── index.ts        # Type exports
```

---

## 🚀 Setup & Installation

### Prerequisites

- **Node.js** 20.x or higher (required for React Native 0.81.5)
- **npm** or **yarn**
- **Expo CLI** (optional, can use npx)
- **Expo Go** app on your mobile device

### Installation Steps

```bash
# 1. Clone the repository
git clone https://github.com/chiraghontec/GuardianAngel-DMHPSS.git
cd GuardianAngel-DMHPSS

# 2. Switch to mobile-app branch
git checkout mobile-app

# 3. Install dependencies
npm install

# 4. Configure environment (see below)
# Edit src/config/index.ts with your backend IP

# 5. Start the development server
npx expo start
```

---

## ⚙️ Environment Configuration

### Backend API Configuration

Edit `src/config/index.ts`:

```typescript
// Find your computer's local IP address
// macOS: ifconfig | grep "inet "
// Windows: ipconfig

const LOCAL_IP = '192.168.1.3'; // Replace with your IP

export const config = {
  // Django API (main backend)
  DJANGO_API_URL: `http://${LOCAL_IP}:8000`,
  
  // Flask API (audio processing)
  FLASK_API_URL: `http://${LOCAL_IP}:5001`,
};

export default config;
```

### Important Notes

1. **Physical Device**: Must use your computer's local IP (not localhost)
2. **Same Network**: Device and computer must be on same WiFi
3. **Firewall**: Ensure ports 8000 and 5001 are accessible

---

## 🏃 Running the Application

### Development Mode

```bash
# Start Expo development server
npx expo start

# Specific platform
npx expo start --ios
npx expo start --android
npx expo start --web
```

### Running on Device

1. Install **Expo Go** from App Store / Play Store
2. Scan QR code from terminal with Expo Go
3. App will load on your device

### Running on Emulator

```bash
# iOS Simulator (macOS only)
npx expo start --ios

# Android Emulator
npx expo start --android
```

---

## 📱 Screens

### Home Screen (`HomeScreen.tsx`)
Main dashboard with:
- Wellness score card
- Quick action buttons (Record, Health, Mood)
- Recent activity timeline
- Notification badges

### Audio Recording Screen (`AudioRecordingScreen.tsx`)
Core feature for bullying detection:
- Large record button with visual feedback
- Real-time audio visualization
- Analysis results display:
  - Transcription text
  - Sentiment analysis (Positive/Neutral/Negative)
  - Trigger words detected
  - Confidence score
  - Recommendations

### Health Dashboard Screen (`HealthDashboardScreen.tsx`)
Health metrics display:
- Heart rate chart
- Sleep quality metrics
- Activity levels
- Stress indicators

### Mood Tracking Screen (`MoodTrackingScreen.tsx`)
Mental wellness journaling:
- Mood selector (emoji-based)
- Journal entry field
- Mood history graph
- Trend insights

### Settings Screen (`SettingsScreen.tsx`)
App configuration:
- Profile settings
- Notification preferences
- Privacy options
- Backend connection status

---

## 🔧 Services

### API Service (`src/services/apiService.ts`)

Main service for backend communication:

```typescript
import { apiService } from './services/apiService';

// Upload and analyze audio
const result = await apiService.uploadAndAnalyzeAudio(
  audioUri,
  'recording.m4a'
);

// Get health analysis
const health = await apiService.getHealthAnalysis(userId);

// Log mood entry
await apiService.logMood(userId, mood, notes);
```

### Audio Service (`src/services/audioService.ts`)

Handles audio recording:

```typescript
import { audioService } from './services/audioService';

// Start recording
await audioService.startRecording();

// Stop and get URI
const uri = await audioService.stopRecording();

// Get recording status
const isRecording = audioService.isRecording();
```

---

## 🎙️ Audio Recording Feature

### How It Works

1. **User taps Record** → Expo AV starts recording in m4a format
2. **User stops** → Audio file saved locally
3. **Upload** → File sent to Flask backend (port 5001)
4. **Processing**:
   - m4a converted to WAV (pydub + ffmpeg)
   - Speech-to-text transcription (Google Speech Recognition)
   - Trigger word detection
   - Sentiment analysis
5. **Results** → Displayed in app with recommendations

### Analysis Response Format

```typescript
interface AnalysisResult {
  transcription: string;
  sentiment: 'positive' | 'neutral' | 'negative';
  confidence: number;
  triggerWords: string[];
  recommendations: string[];
  severity: 'low' | 'medium' | 'high';
}
```

### Trigger Words

The backend checks for bullying-related words including:
- Harassment terms
- Threatening language
- Discriminatory words
- Cyberbullying indicators

---

## 🔌 API Integration

### Endpoints Used

| Method | Endpoint | Service | Description |
|--------|----------|---------|-------------|
| POST | `/upload` | Flask:5001 | Upload audio file |
| GET | `/analyze/{id}` | Flask:5001 | Get analysis results |
| POST | `/api/chat/` | Django:8000 | AI chat message |
| GET | `/api/health-analysis/` | Django:8000 | Health data |
| POST | `/api/mood/` | Django:8000 | Log mood entry |

### Request Examples

```typescript
// Upload audio
const formData = new FormData();
formData.append('audio', {
  uri: audioUri,
  type: 'audio/m4a',
  name: 'recording.m4a',
});

const response = await axios.post(
  `${FLASK_API_URL}/upload`,
  formData,
  { headers: { 'Content-Type': 'multipart/form-data' } }
);
```

---

## 📸 Screenshots

### Home Screen
<img src="docs/screenshots/mobile-home.png" alt="Home Screen" width="300"/>

*Main dashboard with wellness overview*

### Audio Recording
<img src="docs/screenshots/mobile-recording.png" alt="Recording Screen" width="300"/>

*Audio recording interface with analysis results*

### Health Dashboard
<img src="docs/screenshots/mobile-health.png" alt="Health Dashboard" width="300"/>

*Health metrics and trends*

### Mood Tracking
<img src="docs/screenshots/mobile-mood.png" alt="Mood Tracking" width="300"/>

*Mood journal and history*

---

## 🐛 Troubleshooting

### Common Issues

**"Network request failed"**
- Check that backend services are running
- Verify IP address in config matches your computer
- Ensure device and computer are on same WiFi network

**"Audio could not be read"**
- Ensure ffmpeg is installed on backend server
- Check file permissions on uploads folder

**"Recording failed"**
- Grant microphone permissions in device settings
- Check Expo AV is properly installed

### Debug Mode

```bash
# Enable verbose logging
npx expo start --dev-client

# Check Metro bundler logs
npx expo start --clear
```

---

## 🔗 Related Branches

- **`main`** - Backend services (Django + Flask)
- **`web-frontend`** - Next.js web application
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
    <a href="https://github.com/chiraghontec/GuardianAngel-DMHPSS/tree/web-frontend">Web App</a>
  </p>
</div>
