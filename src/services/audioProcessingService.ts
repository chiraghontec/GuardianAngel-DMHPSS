import { Audio } from 'expo-av';
import * as FileSystem from 'expo-file-system';
import apiService from './apiService';

export interface AudioRecordingResult {
  uri: string;
  duration: number;
  timestamp: Date;
  isProcessed: boolean;
  transcription?: string;
  analysisResult?: BullyingAnalysisResult;
}

export interface BullyingAnalysisResult {
  isBullying: boolean;
  confidence: number;
  severity: 'low' | 'medium' | 'high' | 'critical';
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
  needsImmediateAttention: boolean;
}

export interface TriggerWordDetectionResult {
  detected: boolean;
  words: string[];
  severity: string;
  timestamp: Date;
  confidence: number;
}

class AudioProcessingService {
  private recording: Audio.Recording | null = null;
  private isRecording = false;
  private isMonitoring = false;
  private monitoringInterval: NodeJS.Timeout | null = null;
  private triggerWordCallback: ((result: TriggerWordDetectionResult) => void) | null = null;

  // Audio Recording Configuration
  private recordingOptions: Audio.RecordingOptions = {
    android: {
      extension: '.m4a',
      outputFormat: Audio.AndroidOutputFormat.MPEG_4,
      audioEncoder: Audio.AndroidAudioEncoder.AAC,
      sampleRate: 44100,
      numberOfChannels: 2,
      bitRate: 128000,
    },
    ios: {
      extension: '.m4a',
      outputFormat: Audio.IOSOutputFormat.MPEG4AAC,
      audioQuality: Audio.IOSAudioQuality.HIGH,
      sampleRate: 44100,
      numberOfChannels: 2,
      bitRate: 128000,
      linearPCMBitDepth: 16,
      linearPCMIsBigEndian: false,
      linearPCMIsFloat: false,
    },
    web: {
      mimeType: 'audio/webm',
      bitsPerSecond: 128000,
    },
  };

  async initializeAudio(): Promise<boolean> {
    try {
      // Request permissions
      const permission = await Audio.requestPermissionsAsync();
      if (permission.status !== 'granted') {
        throw new Error('Audio permission not granted');
      }

      // Set audio mode for recording
      await Audio.setAudioModeAsync({
        allowsRecordingIOS: true,
        playsInSilentModeIOS: true,
        playThroughEarpieceAndroid: false,
        staysActiveInBackground: true,
      });

      return true;
    } catch (error) {
      console.error('Failed to initialize audio:', error);
      return false;
    }
  }

  async startRecording(): Promise<boolean> {
    try {
      if (this.isRecording) {
        console.warn('Recording already in progress');
        return false;
      }

      // Initialize audio if not done
      const initialized = await this.initializeAudio();
      if (!initialized) {
        throw new Error('Failed to initialize audio');
      }

      // Create new recording
      this.recording = new Audio.Recording();
      await this.recording.prepareToRecordAsync(this.recordingOptions);
      await this.recording.startAsync();

      this.isRecording = true;
      console.log('Recording started');
      return true;
    } catch (error) {
      console.error('Failed to start recording:', error);
      this.isRecording = false;
      return false;
    }
  }

  async stopRecording(): Promise<AudioRecordingResult | null> {
    try {
      if (!this.isRecording || !this.recording) {
        console.warn('No recording in progress');
        return null;
      }

      // Stop recording
      await this.recording.stopAndUnloadAsync();
      const uri = this.recording.getURI();
      const status = await this.recording.getStatusAsync();

      this.isRecording = false;

      if (!uri) {
        throw new Error('Recording URI is null');
      }

      const result: AudioRecordingResult = {
        uri,
        duration: status.durationMillis || 0,
        timestamp: new Date(),
        isProcessed: false,
      };

      // Reset recording
      this.recording = null;

      console.log('Recording stopped:', result);
      return result;
    } catch (error) {
      console.error('Failed to stop recording:', error);
      this.isRecording = false;
      this.recording = null;
      return null;
    }
  }

  async transcribeAudio(audioUri: string): Promise<string> {
    try {
      // For now, we'll use a mock transcription service
      // In production, integrate with Google Speech-to-Text, AWS Transcribe, or Azure Speech
      
      // Read audio file info
      const fileInfo = await FileSystem.getInfoAsync(audioUri);
      if (!fileInfo.exists) {
        throw new Error('Audio file does not exist');
      }

      // Mock transcription - replace with actual speech-to-text service
      const mockTranscriptions = [
        "Hey stop calling me stupid",
        "You're such an idiot, nobody likes you",
        "Just kidding, haha, that was a joke",
        "I hate you, go away and never come back",
        "Can we talk about the homework assignment?",
        "You're so weird, why don't you just kill yourself",
        "Let's meet at the library after school",
        "Stop being so pathetic and worthless"
      ];

      // Simulate transcription delay
      await new Promise(resolve => setTimeout(resolve, 1000));

      const randomTranscription = mockTranscriptions[Math.floor(Math.random() * mockTranscriptions.length)];
      console.log('Audio transcribed:', randomTranscription);
      
      return randomTranscription;
    } catch (error) {
      console.error('Failed to transcribe audio:', error);
      throw error;
    }
  }

  async analyzeForBullying(transcription: string): Promise<BullyingAnalysisResult> {
    try {
      // Send transcription to backend for AI analysis using dedicated audio API
      const response = await apiService.analyzeAudioText(transcription);
      
      if (response.success && response.data) {
        const analysis = response.data;
        
        return {
          isBullying: analysis.bullying_detected || false,
          confidence: analysis.confidence || 0,
          severity: analysis.severity || 'low',
          triggerWords: analysis.trigger_words || [],
          sentiment: analysis.sentiment || 'neutral',
          emotions: {
            anger: analysis.emotions?.anger || 0,
            fear: analysis.emotions?.fear || 0,
            sadness: analysis.emotions?.sadness || 0,
            joy: analysis.emotions?.joy || 0,
            surprise: analysis.emotions?.surprise || 0,
          },
          recommendations: analysis.recommendations || [],
          needsImmediateAttention: analysis.needs_immediate_attention || analysis.severity === 'high' || analysis.severity === 'critical',
        };
      }
      
      // Fallback local analysis using trigger words
      return this.performLocalAnalysis(transcription);
    } catch (error) {
      console.error('Failed to analyze for bullying:', error);
      // Fallback to local analysis
      return this.performLocalAnalysis(transcription);
    }
  }

  private performLocalAnalysis(text: string): BullyingAnalysisResult {
    const lowerText = text.toLowerCase();
    
    // Simple trigger word detection
    const triggerWords = [
      'stupid', 'idiot', 'loser', 'freak', 'ugly', 'fat', 'nerd',
      'weirdo', 'dumb', 'pathetic', 'worthless', 'hate you',
      'kill yourself', 'die', 'nobody likes you', 'go away'
    ];

    const detectedWords = triggerWords.filter(word => lowerText.includes(word));
    const isBullying = detectedWords.length > 0;
    
    let severity: 'low' | 'medium' | 'high' | 'critical' = 'low';
    if (detectedWords.some(word => ['kill yourself', 'die'].includes(word))) {
      severity = 'critical';
    } else if (detectedWords.some(word => ['hate you', 'worthless', 'pathetic'].includes(word))) {
      severity = 'high';
    } else if (detectedWords.some(word => ['loser', 'freak', 'nobody likes you'].includes(word))) {
      severity = 'medium';
    }

    return {
      isBullying,
      confidence: isBullying ? 0.8 : 0.2,
      severity,
      triggerWords: detectedWords,
      sentiment: isBullying ? 'negative' : 'neutral',
      emotions: {
        anger: isBullying ? 0.7 : 0.1,
        fear: severity === 'critical' ? 0.8 : 0.2,
        sadness: isBullying ? 0.6 : 0.1,
        joy: isBullying ? 0.1 : 0.5,
        surprise: 0.2,
      },
      recommendations: isBullying ? [
        'Document this incident',
        'Report to counselor if severe',
        'Seek support from trusted adult'
      ] : [],
      needsImmediateAttention: severity === 'high' || severity === 'critical',
    };
  }

  async processFullAudioWorkflow(audioUri: string): Promise<AudioRecordingResult> {
    try {
      const result: AudioRecordingResult = {
        uri: audioUri,
        duration: 0,
        timestamp: new Date(),
        isProcessed: false,
      };

      // Try backend processing first (better speech-to-text)
      console.log('Attempting backend audio processing...');
      try {
        const backendResponse = await apiService.uploadAudioForAnalysis(audioUri);
        
        if (backendResponse.success && backendResponse.data) {
          const backendResult = backendResponse.data;
          
          result.transcription = backendResult.transcription;
          result.analysisResult = {
            isBullying: backendResult.analysis.bullying_detected,
            confidence: backendResult.analysis.confidence,
            severity: backendResult.analysis.severity,
            triggerWords: backendResult.analysis.trigger_words,
            sentiment: backendResult.analysis.sentiment,
            emotions: backendResult.analysis.emotions,
            recommendations: backendResult.analysis.recommendations,
            needsImmediateAttention: backendResult.analysis.needs_immediate_attention,
          };
          
          result.isProcessed = true;
          console.log('Backend processing successful:', result);
          
          // Handle emergency cases
          if (result.analysisResult.needsImmediateAttention) {
            console.warn('IMMEDIATE ATTENTION REQUIRED:', result.analysisResult);
            await this.handleEmergencyCase(result);
          }
          
          return result;
        }
      } catch (backendError) {
        console.warn('Backend processing failed, falling back to local:', backendError);
      }

      // Fallback to local processing
      console.log('Using local audio processing...');
      
      // Step 1: Transcribe audio locally
      const transcription = await this.transcribeAudio(audioUri);
      result.transcription = transcription;

      // Step 2: Analyze for bullying locally
      const analysis = await this.analyzeForBullying(transcription);
      result.analysisResult = analysis;

      result.isProcessed = true;

      // Step 3: Handle immediate attention cases
      if (analysis.needsImmediateAttention) {
        console.warn('IMMEDIATE ATTENTION REQUIRED:', analysis);
        await this.handleEmergencyCase(result);
      }

      return result;
    } catch (error) {
      console.error('Failed to process audio workflow:', error);
      throw error;
    }
  }

  private async handleEmergencyCase(recording: AudioRecordingResult): Promise<void> {
    try {
      if (!recording.analysisResult) return;

      // Send emergency alert using dedicated audio API
      const alertResponse = await apiService.createEmergencyAlert({
        student_id: 'mobile-user',
        type: 'bullying_detected',
        severity: recording.analysisResult.severity,
        transcription: recording.transcription,
        trigger_words: recording.analysisResult.triggerWords,
        location: 'Mobile App Recording'
      });

      if (alertResponse.success) {
        console.log('Emergency alert sent successfully:', alertResponse.data);
      } else {
        console.error('Failed to send emergency alert:', alertResponse.error);
      }

      // Additional emergency handling could include:
      // - Push notification to parents/counselors
      // - Automatic incident report creation
      // - Real-time dashboard alert
    } catch (error) {
      console.error('Failed to handle emergency case:', error);
    }
  }

  // Real-time monitoring functionality
  async startRealTimeMonitoring(callback: (result: TriggerWordDetectionResult) => void): Promise<boolean> {
    try {
      if (this.isMonitoring) {
        console.warn('Monitoring already active');
        return false;
      }

      this.triggerWordCallback = callback;
      this.isMonitoring = true;

      // Start continuous recording in short intervals
      this.monitoringInterval = setInterval(async () => {
        await this.performMonitoringCycle();
      }, 5000); // Check every 5 seconds

      console.log('Real-time monitoring started');
      return true;
    } catch (error) {
      console.error('Failed to start real-time monitoring:', error);
      return false;
    }
  }

  private async performMonitoringCycle(): Promise<void> {
    try {
      if (!this.isMonitoring) return;

      // Record short audio sample
      const started = await this.startRecording();
      if (!started) return;

      // Record for 3 seconds
      await new Promise(resolve => setTimeout(resolve, 3000));
      
      const recording = await this.stopRecording();
      if (!recording) return;

      // Quick transcription and analysis
      const transcription = await this.transcribeAudio(recording.uri);
      const analysis = await this.analyzeForBullying(transcription);

      if (analysis.isBullying && this.triggerWordCallback) {
        const result: TriggerWordDetectionResult = {
          detected: true,
          words: analysis.triggerWords,
          severity: analysis.severity,
          timestamp: new Date(),
          confidence: analysis.confidence,
        };

        this.triggerWordCallback(result);
      }

      // Clean up temporary file
      try {
        await FileSystem.deleteAsync(recording.uri, { idempotent: true });
      } catch (cleanupError) {
        console.warn('Failed to cleanup temporary file:', cleanupError);
      }
    } catch (error) {
      console.error('Error in monitoring cycle:', error);
    }
  }

  stopRealTimeMonitoring(): void {
    this.isMonitoring = false;
    this.triggerWordCallback = null;

    if (this.monitoringInterval) {
      clearInterval(this.monitoringInterval);
      this.monitoringInterval = null;
    }

    // Stop any ongoing recording
    if (this.isRecording) {
      this.stopRecording().catch(console.error);
    }

    console.log('Real-time monitoring stopped');
  }

  // Utility methods
  getCurrentStatus() {
    return {
      isRecording: this.isRecording,
      isMonitoring: this.isMonitoring,
    };
  }

  async saveRecordingLocally(recording: AudioRecordingResult): Promise<string> {
    try {
      // For now, just return the original URI
      // In production, implement proper file management based on the platform
      console.log('Recording saved at:', recording.uri);
      return recording.uri;
    } catch (error) {
      console.error('Failed to save recording locally:', error);
      throw error;
    }
  }
}

export const audioProcessingService = new AudioProcessingService();
export default audioProcessingService;