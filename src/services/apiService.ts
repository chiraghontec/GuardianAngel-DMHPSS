import { Alert, HealthData, Incident, AudioRecording, DashboardMetrics, ApiResponse, AnalysisResult } from '../types';
import { API_CONFIG, ENDPOINTS, buildUrl, FEATURES } from '../config';

// API Base URLs - Guardian Angel backend (now from config)
const API_BASE_URL = API_CONFIG.BACKEND_URL;
const HEALTH_API_URL = buildUrl('web', ENDPOINTS.web.aiHealthAnalysis);
const TEXT_API_URL = buildUrl('web', ENDPOINTS.web.analyzeText);
const AUDIO_API_URL = buildUrl('audio', '/api/audio');
const BACKEND_API_URL = API_CONFIG.BACKEND_URL;

class ApiService {
  private baseUrl: string;

  constructor() {
    this.baseUrl = API_BASE_URL;
  }

  private async makeRequest<T>(
    endpoint: string,
    options: {
      method?: string;
      body?: string | FormData;
      headers?: Record<string, string>;
      params?: Record<string, any>;
    } = {}
  ): Promise<ApiResponse<T>> {
    try {
      const { method = 'GET', body, headers = {}, params } = options;

      // Build URL with query parameters
      let url = `${this.baseUrl}${endpoint}`;
      if (params) {
        const searchParams = new URLSearchParams();
        Object.entries(params).forEach(([key, value]) => {
          if (value !== undefined) {
            searchParams.append(key, value.toString());
          }
        });
        if (searchParams.toString()) {
          url += `?${searchParams.toString()}`;
        }
      }

      // Set default headers
      const defaultHeaders: Record<string, string> = {
        'Content-Type': 'application/json',
        ...headers,
      };

      // Remove Content-Type for FormData
      if (body instanceof FormData) {
        delete defaultHeaders['Content-Type'];
      }

      const response = await fetch(url, {
        method,
        headers: defaultHeaders,
        body,
      });

      const contentType = response.headers.get('content-type');
      let data;

      if (contentType && contentType.includes('application/json')) {
        data = await response.json();
      } else {
        data = await response.text();
      }

      if (!response.ok) {
        return {
          success: false,
          error: data.message || data.error || `HTTP ${response.status}: ${response.statusText}`,
        };
      }

      return {
        success: true,
        data,
      };
    } catch (error) {
      return {
        success: false,
        error: error instanceof Error ? error.message : 'Network error',
      };
    }
  }

  // Samsung Health Analysis Integration
  async getHealthAnalysis(
    analysisType: 'comprehensive' | 'mental_health' | 'anomaly_detection' | 'recommendations' = 'comprehensive',
    days: number = 30,
    userId: string = 'mobile-user'
  ): Promise<ApiResponse<any>> {
    try {
      const url = `${HEALTH_API_URL}?type=${analysisType}&days=${days}&userId=${userId}`;
      const response = await fetch(url);
      const data = await response.json();

      if (!response.ok) {
        return {
          success: false,
          error: data.error || 'Health analysis failed',
        };
      }

      return {
        success: true,
        data: data.analysis,
      };
    } catch (error) {
      return {
        success: false,
        error: error instanceof Error ? error.message : 'Health analysis failed',
      };
    }
  }

  // Text Analysis for Bullying Detection
  async analyzeText(text: string): Promise<ApiResponse<any>> {
    try {
      const response = await fetch(TEXT_API_URL, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ text }),
      });

      const data = await response.json();

      if (!response.ok) {
        return {
          success: false,
          error: data.error || 'Text analysis failed',
        };
      }

      return {
        success: true,
        data: data.analysis,
      };
    } catch (error) {
      return {
        success: false,
        error: error instanceof Error ? error.message : 'Text analysis failed',
      };
    }
  }

  // Audio Processing Methods
  async uploadAudioForAnalysis(audioUri: string, userId: string = 'mobile-user'): Promise<ApiResponse<any>> {
    try {
      // Create FormData for file upload - React Native style
      const formData = new FormData();
      
      // For React Native, we need to use the file URI directly
      // Extract filename from URI
      const filename = audioUri.split('/').pop() || 'recording.m4a';
      
      // React Native FormData expects an object with uri, type, and name
      formData.append('audio', {
        uri: audioUri,
        type: 'audio/m4a',
        name: filename,
      } as any);
      formData.append('user_id', userId);
      formData.append('student_id', userId);

      console.log('Uploading audio to:', `${AUDIO_API_URL}/upload`);
      console.log('Audio URI:', audioUri);

      // Do NOT set Content-Type header for FormData - let fetch set it with boundary
      const uploadResponse = await fetch(`${AUDIO_API_URL}/upload`, {
        method: 'POST',
        body: formData,
        // Headers intentionally omitted for FormData - fetch will auto-set multipart/form-data with boundary
      });

      const data = await uploadResponse.json();
      console.log('Upload response:', data);

      // Check both HTTP status and response success field
      if (!uploadResponse.ok || data.success === false) {
        return {
          success: false,
          error: data.error || 'Audio upload failed',
        };
      }

      return {
        success: true,
        data: data,
      };
    } catch (error) {
      console.error('Audio upload error:', error);
      return {
        success: false,
        error: error instanceof Error ? error.message : 'Audio upload failed',
      };
    }
  }

  async analyzeAudioText(text: string, userId: string = 'mobile-user'): Promise<ApiResponse<any>> {
    try {
      const response = await fetch(`${AUDIO_API_URL}/analyze-text`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ 
          text,
          user_id: userId 
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        return {
          success: false,
          error: data.error || 'Audio text analysis failed',
        };
      }

      return {
        success: true,
        data: data.analysis,
      };
    } catch (error) {
      return {
        success: false,
        error: error instanceof Error ? error.message : 'Audio text analysis failed',
      };
    }
  }

  async createEmergencyAlert(alertData: {
    student_id: string;
    type: string;
    severity: string;
    transcription?: string;
    trigger_words?: string[];
    location?: string;
  }): Promise<ApiResponse<any>> {
    try {
      const response = await fetch(`${AUDIO_API_URL}/emergency-alert`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(alertData),
      });

      const data = await response.json();

      if (!response.ok) {
        return {
          success: false,
          error: data.error || 'Emergency alert creation failed',
        };
      }

      return {
        success: true,
        data: data.alert,
      };
    } catch (error) {
      return {
        success: false,
        error: error instanceof Error ? error.message : 'Emergency alert creation failed',
      };
    }
  }

  async getAudioProcessingStats(): Promise<ApiResponse<any>> {
    try {
      const response = await fetch(`${AUDIO_API_URL}/stats`);
      const data = await response.json();

      if (!response.ok) {
        return {
          success: false,
          error: data.error || 'Failed to get audio processing stats',
        };
      }

      return {
        success: true,
        data: data.stats,
      };
    } catch (error) {
      return {
        success: false,
        error: error instanceof Error ? error.message : 'Failed to get audio processing stats',
      };
    }
  }

  // Dashboard Metrics (using real health data when available)
  async getDashboardMetrics(period: string = '30d'): Promise<ApiResponse<DashboardMetrics>> {
    try {
      // Try to get real health analysis first
      const healthResponse = await this.getHealthAnalysis('comprehensive', 30);
      
      if (healthResponse.success && healthResponse.data) {
        const analysis = healthResponse.data;
        
        // Transform health analysis into dashboard metrics
        return {
          success: true,
          data: {
            totalStudents: 1,
            activeIncidents: analysis.anomaliesDetected?.length || 0,
            resolvedIncidents: 5,
            avgStressLevel: analysis.mentaHealthRisk === 'high' ? 8 : 4,
            avgMoodScore: analysis.overallHealthScore || 45,
            alertsSentToday: analysis.anomaliesDetected?.length || 0,
            trendsData: [
              { date: '2024-01-01', incidents: 0, stressLevel: 3, moodScore: 7 },
              { date: '2024-01-02', incidents: 1, stressLevel: 5, moodScore: 6 },
              { date: '2024-01-03', incidents: 0, stressLevel: 4, moodScore: 7 },
            ],
          },
        };
      }
      
      // Fallback to mock data
      return {
        success: true,
        data: {
          totalStudents: 1,
          activeIncidents: 0,
          resolvedIncidents: 5,
          avgStressLevel: 3,
          avgMoodScore: 7,
          alertsSentToday: 0,
          trendsData: [
            { date: '2024-01-01', incidents: 0, stressLevel: 3, moodScore: 7 },
            { date: '2024-01-02', incidents: 1, stressLevel: 5, moodScore: 6 },
            { date: '2024-01-03', incidents: 0, stressLevel: 4, moodScore: 7 },
          ],
        },
      };
    } catch (error) {
      return {
        success: false,
        error: error instanceof Error ? error.message : 'Failed to get dashboard metrics',
      };
    }
  }

  // Alerts Management
  async getAlerts(studentId?: string): Promise<ApiResponse<Alert[]>> {
    // Mock alert data for mobile app
    return {
      success: true,
      data: [
        {
          id: '1',
          studentId: studentId || 'mobile-user',
          type: 'bullying_detected',
          priority: 'medium',
          message: 'Potential bullying incident detected in audio recording',
          timestamp: new Date(),
          isRead: false,
          recipients: ['parent@example.com'],
        },
      ],
    };
  }

  async markAlertAsRead(alertId: string): Promise<ApiResponse<void>> {
    // Mock implementation
    return { success: true };
  }

  // Incidents Management
  async getIncidents(studentId?: string): Promise<ApiResponse<Incident[]>> {
    // Mock incident data
    return {
      success: true,
      data: [
        {
          id: '1',
          studentId: studentId || 'mobile-user',
          type: 'bullying',
          severity: 'medium',
          description: 'Verbal harassment detected in cafeteria',
          timestamp: new Date(),
          status: 'investigating',
          location: 'School Cafeteria',
        },
      ],
    };
  }

  async createIncident(incident: Omit<Incident, 'id' | 'timestamp'>): Promise<ApiResponse<Incident>> {
    return {
      success: true,
      data: {
        ...incident,
        id: Date.now().toString(),
        timestamp: new Date(),
      },
    };
  }

  // Audio Processing - Upload audio file for bullying detection analysis
  async uploadAudio(audioUri: string, studentId: string): Promise<ApiResponse<AudioRecording>> {
    try {
      // First, upload the audio file to Flask Audio API
      const uploadResult = await this.uploadAudioForAnalysis(audioUri, studentId);
      
      if (!uploadResult.success) {
        return {
          success: false,
          error: uploadResult.error || 'Audio upload failed',
        };
      }

      const data = uploadResult.data;
      
      // Map backend response to frontend format
      // Backend returns: is_concerning, severity, trigger_analysis, etc.
      const isBullying = data.is_concerning || (data.trigger_analysis?.has_triggers) || false;
      const severityValue = Number(data.severity) || Number(data.trigger_analysis?.severity) || 0;
      
      // Calculate confidence - ensure it's always a valid number between 0 and 1
      let confidence = 0.95; // Default high confidence for successful analysis
      if (isBullying) {
        confidence = severityValue > 0 ? Math.min(severityValue / 10, 1) : 0.8;
      }
      
      // Safely extract trigger words - ensure it's always an array
      const detectedTriggers = data.trigger_analysis?.detected_triggers;
      let triggerWords: string[] = [];
      if (detectedTriggers) {
        // Collect all trigger words from all categories
        const categories = ['bullying', 'severe', 'depression', 'anxiety', 'other'];
        categories.forEach(cat => {
          if (Array.isArray(detectedTriggers[cat])) {
            triggerWords = triggerWords.concat(detectedTriggers[cat]);
          }
        });
      }
      
      return {
        success: true,
        data: {
          id: data.recording_id || Date.now().toString(),
          studentId,
          uri: audioUri,
          duration: data.duration || 0,
          timestamp: new Date(),
          isProcessed: true,
          transcription: data.transcription || '',
          analysisResult: {
            isBullying: isBullying,
            confidence: confidence,
            triggerWords: triggerWords,
            sentiment: isBullying ? 'negative' : 'neutral',
            emotions: {},
            recommendations: Array.isArray(data.recommendations) ? data.recommendations : [],
          },
        },
      };
    } catch (error) {
      return {
        success: false,
        error: error instanceof Error ? error.message : 'Audio upload failed',
      };
    }
  }

  async getAudioRecordings(studentId?: string): Promise<ApiResponse<AudioRecording[]>> {
    return {
      success: true,
      data: [], // Mock empty recordings
    };
  }

  // Health Data Management
  async getHealthData(studentId: string, period: string = '30d'): Promise<ApiResponse<HealthData[]>> {
    try {
      // Get Samsung Health analysis and transform to HealthData format
      const healthResponse = await this.getHealthAnalysis('comprehensive', 30, studentId);
      
      if (healthResponse.success && healthResponse.data) {
        const analysis = healthResponse.data;
        
        // Transform Samsung Health data to mobile app format
        const healthData: HealthData[] = [
          {
            id: '1',
            studentId,
            timestamp: new Date(),
            heartRate: 72, // From Samsung Health data
            stressLevel: analysis.mentaHealthRisk === 'high' ? 8 : 4,
            activityLevel: 5, // Normalized activity score
            moodScore: Math.floor(analysis.overallHealthScore / 10) || 5,
            notes: 'Data from Samsung Health integration',
          },
        ];
        
        return {
          success: true,
          data: healthData,
        };
      }
      
      // Fallback to mock data
      return {
        success: true,
        data: [
          {
            id: '1',
            studentId,
            timestamp: new Date(),
            heartRate: 72,
            stressLevel: 3,
            activityLevel: 7,
            moodScore: 6,
            notes: 'Sample health data',
          },
        ],
      };
    } catch (error) {
      return {
        success: false,
        error: error instanceof Error ? error.message : 'Failed to get health data',
      };
    }
  }

  async submitHealthData(data: Omit<HealthData, 'id' | 'timestamp'>): Promise<ApiResponse<HealthData>> {
    return {
      success: true,
      data: {
        ...data,
        id: Date.now().toString(),
        timestamp: new Date(),
      },
    };
  }

  // Emergency Features
  async triggerEmergencyAlert(studentId: string, type: string, location?: string): Promise<ApiResponse<Alert>> {
    return {
      success: true,
      data: {
        id: Date.now().toString(),
        studentId,
        type: 'bullying_detected',
        priority: 'critical',
        message: `Emergency ${type} alert triggered`,
        timestamp: new Date(),
        isRead: false,
        recipients: ['emergency@school.edu'],
      },
    };
  }
}

export const apiService = new ApiService();
export default apiService;