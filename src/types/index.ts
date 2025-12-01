// Core data types for the Guardian Angel mobile app

export interface Student {
  id: string;
  name: string;
  email: string;
  grade: string;
  age: number;
  parentEmail?: string;
  emergencyContact?: string;
  createdAt: Date;
}

export interface HealthData {
  id: string;
  studentId: string;
  timestamp: Date;
  heartRate?: number;
  stressLevel?: number;
  activityLevel?: number;
  moodScore?: number;
  notes?: string;
}

export interface Incident {
  id: string;
  studentId: string;
  type: 'bullying' | 'stress' | 'health' | 'emergency';
  severity: 'low' | 'medium' | 'high' | 'critical';
  description: string;
  timestamp: Date;
  status: 'active' | 'investigating' | 'resolved';
  audioFile?: string;
  location?: string;
  witnesses?: string[];
  actionsTaken?: string[];
  assignedTo?: string;
}

export interface Alert {
  id: string;
  studentId: string;
  incidentId?: string;
  type: 'bullying_detected' | 'health_emergency' | 'stress_alert' | 'location_alert';
  priority: 'low' | 'medium' | 'high' | 'critical';
  message: string;
  timestamp: Date;
  isRead: boolean;
  recipients: string[];
  actions?: AlertAction[];
}

export interface AlertAction {
  id: string;
  type: 'call_parent' | 'notify_counselor' | 'dispatch_security' | 'medical_response';
  status: 'pending' | 'in_progress' | 'completed';
  assignedTo?: string;
  completedAt?: Date;
}

export interface AudioRecording {
  id: string;
  studentId: string;
  uri: string;
  duration: number;
  timestamp: Date;
  isProcessed: boolean;
  transcription?: string;
  analysisResult?: AnalysisResult;
}

export interface AnalysisResult {
  isBullying: boolean;
  confidence: number;
  triggerWords: string[];
  sentiment: 'positive' | 'neutral' | 'negative';
  emotions: {
    anger: number;
    fear: number;
    sadness: number;
    joy: number;
    surprise: number;
  };
  recommendations: string[];
}

export interface User {
  id: string;
  email: string;
  name: string;
  role: 'student' | 'parent' | 'counselor' | 'admin';
  permissions: string[];
  isActive: boolean;
  lastLogin?: Date;
}

export interface DashboardMetrics {
  totalStudents: number;
  activeIncidents: number;
  resolvedIncidents: number;
  avgStressLevel: number;
  avgMoodScore: number;
  alertsSentToday: number;
  trendsData: {
    date: string;
    incidents: number;
    stressLevel: number;
    moodScore: number;
  }[];
}

export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  error?: string;
  message?: string;
}

export interface NavigationProps {
  navigation: any;
  route: any;
}

export interface ChartDataPoint {
  x: string | number;
  y: number;
  label?: string;
}

export interface ChartData {
  labels: string[];
  datasets: {
    data: number[];
    color?: (opacity: number) => string;
    strokeWidth?: number;
  }[];
}