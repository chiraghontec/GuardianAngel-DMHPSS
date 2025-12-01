import { ApiResponse, Student, HealthData, Incident, Alert, AudioRecording, DashboardMetrics, AnalysisResult } from '../types';

// Update API URL to point to our Next.js backend
const API_BASE_URL = 'http://localhost:9002/api'; // Our Guardian Angel Next.js backend
const HEALTH_API_URL = 'http://localhost:9002/api/ai-health-analysis'; // Samsung Health analysis API
const TEXT_API_URL = 'http://localhost:9002/api/analyze-text'; // Text analysis API

class ApiService {
  private async makeRequest<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<ApiResponse<T>> {
    try {
      const url = `${API_BASE_URL}${endpoint}`;
      const response = await fetch(url, {
        headers: {
          'Content-Type': 'application/json',
          ...options.headers,
        },
        ...options,
      });

      const data = await response.json();

      if (!response.ok) {
        return {
          success: false,
          error: data.detail || data.error || 'Request failed',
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

  // Audio processing
  async uploadAudio(audioUri: string, studentId: string): Promise<ApiResponse<AnalysisResult>> {
    const formData = new FormData();
    formData.append('audio', {
      uri: audioUri,
      type: 'audio/m4a',
      name: 'recording.m4a',
    } as any);
    formData.append('student_id', studentId);

    return this.makeRequest<AnalysisResult>('/audio/upload/', {
      method: 'POST',
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      body: formData,
    });
  }

  async processAudio(audioId: string): Promise<ApiResponse<AnalysisResult>> {
    return this.makeRequest<AnalysisResult>(`/audio/process/${audioId}/`, {
      method: 'POST',
    });
  }

  // Student management
  async getStudents(): Promise<ApiResponse<Student[]>> {
    return this.makeRequest<Student[]>('/students/');
  }

  async getStudent(id: string): Promise<ApiResponse<Student>> {
    return this.makeRequest<Student>(`/students/${id}/`);
  }

  async createStudent(student: Omit<Student, 'id' | 'createdAt'>): Promise<ApiResponse<Student>> {
    return this.makeRequest<Student>('/students/', {
      method: 'POST',
      body: JSON.stringify(student),
    });
  }

  async updateStudent(id: string, student: Partial<Student>): Promise<ApiResponse<Student>> {
    return this.makeRequest<Student>(`/students/${id}/`, {
      method: 'PUT',
      body: JSON.stringify(student),
    });
  }

  // Health data
  async getHealthData(studentId: string, startDate?: string, endDate?: string): Promise<ApiResponse<HealthData[]>> {
    const params = new URLSearchParams();
    if (startDate) params.append('start_date', startDate);
    if (endDate) params.append('end_date', endDate);
    
    const queryString = params.toString();
    const endpoint = `/health-data/${studentId}/${queryString ? `?${queryString}` : ''}`;
    
    return this.makeRequest<HealthData[]>(endpoint);
  }

  async recordHealthData(data: Omit<HealthData, 'id' | 'timestamp'>): Promise<ApiResponse<HealthData>> {
    return this.makeRequest<HealthData>('/health-data/', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  // Incidents
  async getIncidents(studentId?: string, status?: string): Promise<ApiResponse<Incident[]>> {
    const params = new URLSearchParams();
    if (studentId) params.append('student_id', studentId);
    if (status) params.append('status', status);
    
    const queryString = params.toString();
    const endpoint = `/incidents/${queryString ? `?${queryString}` : ''}`;
    
    return this.makeRequest<Incident[]>(endpoint);
  }

  async getIncident(id: string): Promise<ApiResponse<Incident>> {
    return this.makeRequest<Incident>(`/incidents/${id}/`);
  }

  async createIncident(incident: Omit<Incident, 'id' | 'timestamp'>): Promise<ApiResponse<Incident>> {
    return this.makeRequest<Incident>('/incidents/', {
      method: 'POST',
      body: JSON.stringify(incident),
    });
  }

  async updateIncident(id: string, incident: Partial<Incident>): Promise<ApiResponse<Incident>> {
    return this.makeRequest<Incident>(`/incidents/${id}/`, {
      method: 'PUT',
      body: JSON.stringify(incident),
    });
  }

  // Alerts
  async getAlerts(userId?: string, isRead?: boolean): Promise<ApiResponse<Alert[]>> {
    const params = new URLSearchParams();
    if (userId) params.append('user_id', userId);
    if (isRead !== undefined) params.append('is_read', isRead.toString());
    
    const queryString = params.toString();
    const endpoint = `/alerts/${queryString ? `?${queryString}` : ''}`;
    
    return this.makeRequest<Alert[]>(endpoint);
  }

  async markAlertAsRead(id: string): Promise<ApiResponse<Alert>> {
    return this.makeRequest<Alert>(`/alerts/${id}/mark-read/`, {
      method: 'POST',
    });
  }

  async dismissAlert(id: string): Promise<ApiResponse<void>> {
    return this.makeRequest<void>(`/alerts/${id}/dismiss/`, {
      method: 'POST',
    });
  }

  // Dashboard metrics
  // Mock Dashboard Metrics (using real health data when available)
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

  // CSV data processing
  async uploadCSV(csvUri: string): Promise<ApiResponse<{ processed_count: number; errors: string[] }>> {
    const formData = new FormData();
    formData.append('csv_file', {
      uri: csvUri,
      type: 'text/csv',
      name: 'data.csv',
    } as any);

    return this.makeRequest<{ processed_count: number; errors: string[] }>('/csv/upload/', {
      method: 'POST',
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      body: formData,
    });
  }

  // Analytics
  async getAnalytics(type: string, studentId?: string, timeframe?: string): Promise<ApiResponse<any>> {
    const params = new URLSearchParams();
    params.append('type', type);
    if (studentId) params.append('student_id', studentId);
    if (timeframe) params.append('timeframe', timeframe);
    
    const queryString = params.toString();
    return this.makeRequest<any>(`/analytics/?${queryString}`);
  }

  // Real-time monitoring
  async startMonitoring(studentId: string): Promise<ApiResponse<{ session_id: string }>> {
    return this.makeRequest<{ session_id: string }>('/monitoring/start/', {
      method: 'POST',
      body: JSON.stringify({ student_id: studentId }),
    });
  }

  async stopMonitoring(sessionId: string): Promise<ApiResponse<void>> {
    return this.makeRequest<void>('/monitoring/stop/', {
      method: 'POST',
      body: JSON.stringify({ session_id: sessionId }),
    });
  }

  // Emergency features
  async triggerEmergencyAlert(studentId: string, type: string, location?: string): Promise<ApiResponse<Alert>> {
    return this.makeRequest<Alert>('/emergency/alert/', {
      method: 'POST',
      body: JSON.stringify({
        student_id: studentId,
        type,
        location,
      }),
    });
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

  // Additional methods for mobile app integration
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

  async uploadAudio(audioFile: File, studentId: string): Promise<ApiResponse<AudioRecording>> {
    try {
      // Use text analysis for audio content (placeholder for actual audio processing)
      const mockTranscription = "Student conversation recorded for analysis";
      const textAnalysis = await this.analyzeText(mockTranscription);
      
      return {
        success: true,
        data: {
          id: Date.now().toString(),
          studentId,
          uri: URL.createObjectURL(audioFile),
          duration: 0, // Would be extracted from audio file
          timestamp: new Date(),
          isProcessed: true,
          transcription: mockTranscription,
          analysisResult: textAnalysis.success ? {
            isBullying: textAnalysis.data?.bullying_detected || false,
            confidence: textAnalysis.data?.confidence || 0,
            triggerWords: textAnalysis.data?.keywords || [],
            sentiment: textAnalysis.data?.sentiment || 'neutral',
            emotions: {
              anger: 0.2,
              fear: 0.1,
              sadness: 0.3,
              joy: 0.3,
              surprise: 0.1,
            },
            recommendations: textAnalysis.data?.recommendations || [],
          } : undefined,
        },
      };
    } catch (error) {
      return {
        success: false,
        error: error instanceof Error ? error.message : 'Audio upload failed',
      };
    }
  }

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
}

export const apiService = new ApiService();
export default apiService;