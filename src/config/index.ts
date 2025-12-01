/**
 * Guardian Angel Mobile App Configuration
 * 
 * This config manages API endpoints and environment settings.
 * For development, use localhost. For production, use your deployed URLs.
 */

import Constants from 'expo-constants';
import { Platform } from 'react-native';

// Your computer's local IP address - update this if it changes
const LOCAL_IP = '192.168.1.3';

// Detect if running in emulator/simulator vs physical device
const isRunningInEmulator = (): boolean => {
  // Expo Go on physical device has different characteristics
  // For now, always use LOCAL_IP for reliable physical device connectivity
  // Set this to true ONLY if you're using Android Emulator
  return false; // Change to true if using Android Emulator
};

// Get the local IP for connecting to backend from mobile device
// When running on physical device, localhost won't work - need actual IP
const getLocalIP = (): string => {
  // For Android emulator ONLY, use 10.0.2.2 to access host machine
  if (Platform.OS === 'android' && isRunningInEmulator()) {
    return '10.0.2.2';
  }
  // For physical devices (both iOS and Android) and iOS simulator
  // Always use the actual network IP
  return LOCAL_IP;
};

// Environment detection
const isDevelopment = __DEV__;

// API Configuration
export const API_CONFIG = {
  // Django Backend API (port 8000)
  BACKEND_URL: isDevelopment 
    ? `http://${getLocalIP()}:8000`
    : 'https://your-production-backend.com',
  
  // Flask Audio Processing API (port 5001)
  AUDIO_API_URL: isDevelopment
    ? `http://${getLocalIP()}:5001`
    : 'https://your-production-audio-api.com',
  
  // Next.js Web App (port 9002) - for health analysis endpoints
  WEB_API_URL: isDevelopment
    ? `http://${getLocalIP()}:9002`
    : 'https://your-production-web.com',
  
  // Timeouts
  REQUEST_TIMEOUT: 30000, // 30 seconds
  UPLOAD_TIMEOUT: 60000, // 60 seconds for audio uploads
};

// API Endpoints
export const ENDPOINTS = {
  // Django Backend Endpoints
  backend: {
    health: '/api/health',
    chat: '/api/adk/chat',
    chatHistory: '/api/adk/chat/history',
    incidents: '/api/incidents',
    incidentById: (id: string) => `/api/incidents/${id}`,
    reports: '/api/reports',
    alerts: '/api/alerts',
    students: '/api/students',
    studentById: (id: string) => `/api/students/${id}`,
  },
  
  // Flask Audio API Endpoints
  audio: {
    upload: '/api/audio/upload',
    analyzeText: '/api/audio/analyze-text',
    process: '/api/audio/process',
    emergencyAlert: '/api/audio/emergency-alert',
    stats: '/api/audio/stats',
    health: '/health',
  },
  
  // Next.js Genkit Endpoints
  web: {
    aiHealthAnalysis: '/api/ai-health-analysis',
    analyzeText: '/api/analyze-text',
  },
};

// Build full URL helper
export const buildUrl = (
  baseType: 'backend' | 'audio' | 'web',
  endpoint: string
): string => {
  const bases = {
    backend: API_CONFIG.BACKEND_URL,
    audio: API_CONFIG.AUDIO_API_URL,
    web: API_CONFIG.WEB_API_URL,
  };
  return `${bases[baseType]}${endpoint}`;
};

// Feature Flags
export const FEATURES = {
  // Audio recording and processing
  AUDIO_RECORDING_ENABLED: true,
  
  // AI-powered analysis
  AI_ANALYSIS_ENABLED: true,
  
  // Emergency alerts
  EMERGENCY_ALERTS_ENABLED: true,
  
  // Health data sync
  HEALTH_SYNC_ENABLED: true,
  
  // Debug mode (shows extra logging)
  DEBUG_MODE: isDevelopment,
};

// Trigger Words Configuration
export const TRIGGER_CONFIG = {
  // Minimum recording duration after trigger (seconds)
  MIN_RECORDING_DURATION: 10,
  
  // Maximum recording duration (seconds)
  MAX_RECORDING_DURATION: 300, // 5 minutes
  
  // Buffer time before trigger (seconds) - if device supports
  BUFFER_BEFORE_TRIGGER: 5,
};

// Alert Severity Levels
export const SEVERITY_LEVELS = {
  LOW: 'low',
  MEDIUM: 'medium',
  HIGH: 'high',
  CRITICAL: 'critical',
} as const;

export type SeverityLevel = typeof SEVERITY_LEVELS[keyof typeof SEVERITY_LEVELS];

export default {
  API_CONFIG,
  ENDPOINTS,
  FEATURES,
  TRIGGER_CONFIG,
  SEVERITY_LEVELS,
  buildUrl,
};
