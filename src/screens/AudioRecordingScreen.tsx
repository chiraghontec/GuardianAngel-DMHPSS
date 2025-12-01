import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  Alert,
  ScrollView,
  ActivityIndicator,
} from 'react-native';
import { MaterialIcons } from '@expo/vector-icons';
import audioService from '../services/audioService';
import apiService from '../services/apiService';
import { AnalysisResult } from '../types';

interface RecordingState {
  isRecording: boolean;
  duration: number;
  uri: string | null;
  isProcessing: boolean;
}

const AudioRecordingScreen: React.FC = () => {
  const [recordingState, setRecordingState] = useState<RecordingState>({
    isRecording: false,
    duration: 0,
    uri: null,
    isProcessing: false,
  });
  
  const [analysisResult, setAnalysisResult] = useState<AnalysisResult | null>(null);
  const [studentId] = useState('student_demo_123'); // In real app, get from auth context

  useEffect(() => {
    let interval: NodeJS.Timeout;
    
    if (recordingState.isRecording) {
      interval = setInterval(async () => {
        const duration = await audioService.getRecordingDuration();
        setRecordingState(prev => ({ ...prev, duration }));
      }, 100);
    }

    return () => {
      if (interval) clearInterval(interval);
    };
  }, [recordingState.isRecording]);

  const startRecording = async () => {
    try {
      const hasPermission = await audioService.requestPermissions();
      if (!hasPermission) {
        Alert.alert('Permission Required', 'Audio recording permission is required to use this feature.');
        return;
      }

      const uri = await audioService.startRecording();
      if (uri) {
        setRecordingState({
          isRecording: true,
          duration: 0,
          uri,
          isProcessing: false,
        });
        setAnalysisResult(null);
      } else {
        Alert.alert('Error', 'Failed to start recording');
      }
    } catch (error) {
      console.error('Failed to start recording:', error);
      Alert.alert('Error', 'Failed to start recording');
    }
  };

  const stopRecording = async () => {
    try {
      const uri = await audioService.stopRecording();
      if (uri) {
        setRecordingState(prev => ({
          ...prev,
          isRecording: false,
          uri,
        }));
      } else {
        Alert.alert('Error', 'Failed to stop recording');
      }
    } catch (error) {
      console.error('Failed to stop recording:', error);
      Alert.alert('Error', 'Failed to stop recording');
    }
  };

  const processAudio = async () => {
    if (!recordingState.uri) {
      Alert.alert('Error', 'No recording available to process');
      return;
    }

    try {
      setRecordingState(prev => ({ ...prev, isProcessing: true }));

      // Upload and analyze audio
      const response = await apiService.uploadAudio(recordingState.uri, studentId);
      
      if (response.success && response.data && response.data.analysisResult) {
        setAnalysisResult(response.data.analysisResult);
        
        // Show alert if bullying detected
        if (response.data.analysisResult.isBullying) {
          Alert.alert(
            'Bullying Detected',
            `Confidence: ${((response.data.analysisResult.confidence || 0) * 100).toFixed(1)}%\n\nTrigger words: ${(response.data.analysisResult.triggerWords || []).join(', ')}`,
            [
              { text: 'Dismiss', style: 'cancel' },
              { text: 'Create Incident', onPress: createIncident },
            ]
          );
        }
      } else {
        Alert.alert('Error', response.error || 'Failed to process audio');
      }
    } catch (error) {
      console.error('Failed to process audio:', error);
      Alert.alert('Error', 'Failed to process audio');
    } finally {
      setRecordingState(prev => ({ ...prev, isProcessing: false }));
    }
  };

  const createIncident = async () => {
    if (!analysisResult) return;

    try {
      const incident = {
        studentId,
        type: 'bullying' as const,
        severity: analysisResult.confidence > 0.8 ? 'high' as const : 
                 analysisResult.confidence > 0.6 ? 'medium' as const : 'low' as const,
        description: `Bullying detected in audio recording. Confidence: ${(analysisResult.confidence * 100).toFixed(1)}%. Trigger words: ${analysisResult.triggerWords.join(', ')}`,
        status: 'active' as const,
        audioFile: recordingState.uri || undefined,
      };

      const response = await apiService.createIncident(incident);
      if (response.success) {
        Alert.alert('Success', 'Incident reported successfully');
      } else {
        Alert.alert('Error', response.error || 'Failed to create incident');
      }
    } catch (error) {
      console.error('Failed to create incident:', error);
      Alert.alert('Error', 'Failed to create incident');
    }
  };

  const playRecording = async () => {
    if (recordingState.uri) {
      await audioService.playbackAudio(recordingState.uri);
    }
  };

  const deleteRecording = () => {
    Alert.alert(
      'Delete Recording',
      'Are you sure you want to delete this recording?',
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Delete',
          style: 'destructive',
          onPress: () => {
            setRecordingState({
              isRecording: false,
              duration: 0,
              uri: null,
              isProcessing: false,
            });
            setAnalysisResult(null);
          },
        },
      ]
    );
  };

  const formatDuration = (durationMs: number): string => {
    const totalSeconds = Math.floor(durationMs / 1000);
    const minutes = Math.floor(totalSeconds / 60);
    const seconds = totalSeconds % 60;
    return `${minutes}:${seconds.toString().padStart(2, '0')}`;
  };

  const renderAnalysisResult = () => {
    if (!analysisResult) return null;

    return (
      <View style={styles.analysisContainer}>
        <Text style={styles.analysisTitle}>Analysis Results</Text>
        
        <View style={styles.resultCard}>
          <View style={styles.resultHeader}>
            <MaterialIcons
              name={analysisResult.isBullying ? 'warning' : 'check-circle'}
              size={24}
              color={analysisResult.isBullying ? '#DC3545' : '#28A745'}
            />
            <Text style={[
              styles.resultStatus,
              { color: analysisResult.isBullying ? '#DC3545' : '#28A745' }
            ]}>
              {analysisResult.isBullying ? 'Bullying Detected' : 'No Issues Detected'}
            </Text>
          </View>
          
          <Text style={styles.resultText}>
            Confidence: {((analysisResult.confidence || 0) * 100).toFixed(1)}%
          </Text>
          
          {analysisResult.sentiment && (
            <Text style={styles.resultText}>
              Sentiment: {analysisResult.sentiment.charAt(0).toUpperCase() + analysisResult.sentiment.slice(1)}
            </Text>
          )}

          {analysisResult.triggerWords && analysisResult.triggerWords.length > 0 && (
            <View>
              <Text style={styles.resultLabel}>Trigger Words:</Text>
              <Text style={styles.triggerWords}>
                {analysisResult.triggerWords.join(', ')}
              </Text>
            </View>
          )}

          {analysisResult.emotions && Object.keys(analysisResult.emotions).length > 0 && (
            <View style={styles.emotionsContainer}>
              <Text style={styles.resultLabel}>Emotions Detected:</Text>
              {Object.entries(analysisResult.emotions).map(([emotion, value]) => (
                <View key={emotion} style={styles.emotionItem}>
                  <Text style={styles.emotionName}>
                    {emotion.charAt(0).toUpperCase() + emotion.slice(1)}:
                  </Text>
                  <View style={styles.emotionBar}>
                    <View 
                      style={[
                        styles.emotionFill, 
                        { width: `${(value as number) * 100}%` }
                      ]} 
                    />
                  </View>
                  <Text style={styles.emotionValue}>{((value as number) * 100).toFixed(0)}%</Text>
                </View>
              ))}
            </View>
          )}

          {analysisResult.recommendations && analysisResult.recommendations.length > 0 && (
            <View>
              <Text style={styles.resultLabel}>Recommendations:</Text>
              {analysisResult.recommendations.map((rec, index) => (
                <Text key={index} style={styles.recommendation}>
                  • {rec}
                </Text>
              ))}
            </View>
          )}
        </View>
      </View>
    );
  };

  return (
    <ScrollView style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.title}>Audio Recording</Text>
        <Text style={styles.subtitle}>Record audio for bullying detection</Text>
      </View>

      <View style={styles.recordingContainer}>
        <View style={styles.recordingControls}>
          <TouchableOpacity
            style={[
              styles.recordButton,
              recordingState.isRecording && styles.recordButtonActive
            ]}
            onPress={recordingState.isRecording ? stopRecording : startRecording}
            disabled={recordingState.isProcessing}
          >
            <MaterialIcons
              name={recordingState.isRecording ? 'stop' : 'mic'}
              size={48}
              color="white"
            />
          </TouchableOpacity>

          <Text style={styles.durationText}>
            {formatDuration(recordingState.duration)}
          </Text>

          <Text style={styles.statusText}>
            {recordingState.isRecording ? 'Recording...' : 
             recordingState.uri ? 'Recording Complete' : 'Tap to Start Recording'}
          </Text>
        </View>

        {recordingState.uri && !recordingState.isRecording && (
          <View style={styles.actionButtons}>
            <TouchableOpacity style={styles.actionButton} onPress={playRecording}>
              <MaterialIcons name="play-arrow" size={24} color="#007BFF" />
              <Text style={styles.actionButtonText}>Play</Text>
            </TouchableOpacity>

            <TouchableOpacity
              style={[styles.actionButton, styles.processButton]}
              onPress={processAudio}
              disabled={recordingState.isProcessing}
            >
              {recordingState.isProcessing ? (
                <ActivityIndicator size="small" color="white" />
              ) : (
                <MaterialIcons name="analytics" size={24} color="white" />
              )}
              <Text style={[styles.actionButtonText, { color: 'white' }]}>
                {recordingState.isProcessing ? 'Processing...' : 'Analyze'}
              </Text>
            </TouchableOpacity>

            <TouchableOpacity style={styles.actionButton} onPress={deleteRecording}>
              <MaterialIcons name="delete" size={24} color="#DC3545" />
              <Text style={[styles.actionButtonText, { color: '#DC3545' }]}>Delete</Text>
            </TouchableOpacity>
          </View>
        )}
      </View>

      {renderAnalysisResult()}
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f8f9fa',
  },
  header: {
    padding: 20,
    backgroundColor: '#fff',
    borderBottomWidth: 1,
    borderBottomColor: '#e9ecef',
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#212529',
    marginBottom: 4,
  },
  subtitle: {
    fontSize: 14,
    color: '#6c757d',
  },
  recordingContainer: {
    padding: 20,
    alignItems: 'center',
  },
  recordingControls: {
    alignItems: 'center',
    marginBottom: 30,
  },
  recordButton: {
    width: 120,
    height: 120,
    borderRadius: 60,
    backgroundColor: '#DC3545',
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 20,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 8,
    elevation: 8,
  },
  recordButtonActive: {
    backgroundColor: '#FFC107',
  },
  durationText: {
    fontSize: 32,
    fontWeight: 'bold',
    color: '#212529',
    marginBottom: 8,
  },
  statusText: {
    fontSize: 16,
    color: '#6c757d',
  },
  actionButtons: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    width: '100%',
  },
  actionButton: {
    alignItems: 'center',
    padding: 16,
    borderRadius: 8,
    backgroundColor: '#fff',
    minWidth: 80,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  processButton: {
    backgroundColor: '#28A745',
  },
  actionButtonText: {
    fontSize: 14,
    color: '#007BFF',
    marginTop: 4,
    fontWeight: '500',
  },
  analysisContainer: {
    padding: 20,
  },
  analysisTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#212529',
    marginBottom: 16,
  },
  resultCard: {
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 20,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
    elevation: 4,
  },
  resultHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 16,
  },
  resultStatus: {
    fontSize: 18,
    fontWeight: 'bold',
    marginLeft: 8,
  },
  resultText: {
    fontSize: 16,
    color: '#212529',
    marginBottom: 8,
  },
  resultLabel: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#212529',
    marginTop: 16,
    marginBottom: 8,
  },
  triggerWords: {
    fontSize: 14,
    color: '#DC3545',
    fontStyle: 'italic',
  },
  emotionsContainer: {
    marginTop: 16,
  },
  emotionItem: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 8,
  },
  emotionName: {
    fontSize: 14,
    color: '#212529',
    width: 80,
  },
  emotionBar: {
    flex: 1,
    height: 8,
    backgroundColor: '#e9ecef',
    borderRadius: 4,
    marginHorizontal: 8,
  },
  emotionFill: {
    height: '100%',
    backgroundColor: '#007BFF',
    borderRadius: 4,
  },
  emotionValue: {
    fontSize: 12,
    color: '#6c757d',
    width: 40,
    textAlign: 'right',
  },
  recommendation: {
    fontSize: 14,
    color: '#28A745',
    marginBottom: 4,
  },
});

export default AudioRecordingScreen;