import { Audio } from 'expo-av';
import * as FileSystem from 'expo-file-system';
import { Platform } from 'react-native';

export interface RecordingOptions {
  android: {
    extension: string;
    outputFormat: number;
    audioEncoder: number;
    sampleRate: number;
    numberOfChannels: number;
    bitRate: number;
  };
  ios: {
    extension: string;
    outputFormat: string;
    audioQuality: number;
    sampleRate: number;
    numberOfChannels: number;
    bitRate: number;
    linearPCMBitDepth: number;
    linearPCMIsBigEndian: boolean;
    linearPCMIsFloat: boolean;
  };
  web: {
    mimeType: string;
    bitsPerSecond: number;
  };
}

class AudioService {
  private recording: Audio.Recording | null = null;
  private isRecording = false;

  private recordingOptions: RecordingOptions = {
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
      outputFormat: 'mpeg4aac' as any,
      audioQuality: Audio.IOSAudioQuality.HIGH,
      sampleRate: 44100,
      numberOfChannels: 2,
      bitRate: 128000,
      linearPCMBitDepth: 16,
      linearPCMIsBigEndian: false,
      linearPCMIsFloat: false,
    },
    web: {
      mimeType: 'audio/webm;codecs=opus',
      bitsPerSecond: 128000,
    },
  };

  async requestPermissions(): Promise<boolean> {
    try {
      const { status } = await Audio.requestPermissionsAsync();
      return status === 'granted';
    } catch (error) {
      console.error('Failed to request audio permissions:', error);
      return false;
    }
  }

  async startRecording(): Promise<string | null> {
    try {
      if (this.isRecording) {
        throw new Error('Recording is already in progress');
      }

      const hasPermission = await this.requestPermissions();
      if (!hasPermission) {
        throw new Error('Audio recording permission not granted');
      }

      await Audio.setAudioModeAsync({
        allowsRecordingIOS: true,
        playsInSilentModeIOS: true,
      });

      this.recording = new Audio.Recording();
      await this.recording.prepareToRecordAsync(this.recordingOptions);
      await this.recording.startAsync();
      
      this.isRecording = true;
      console.log('Recording started');
      
      return this.recording.getURI();
    } catch (error) {
      console.error('Failed to start recording:', error);
      this.isRecording = false;
      return null;
    }
  }

  async stopRecording(): Promise<string | null> {
    try {
      if (!this.recording || !this.isRecording) {
        throw new Error('No recording in progress');
      }

      await this.recording.stopAndUnloadAsync();
      const uri = this.recording.getURI();
      
      this.recording = null;
      this.isRecording = false;
      
      console.log('Recording stopped:', uri);
      return uri;
    } catch (error) {
      console.error('Failed to stop recording:', error);
      this.isRecording = false;
      return null;
    }
  }

  async pauseRecording(): Promise<void> {
    if (this.recording && this.isRecording) {
      await this.recording.pauseAsync();
    }
  }

  async resumeRecording(): Promise<void> {
    if (this.recording && this.isRecording) {
      await this.recording.startAsync();
    }
  }

  getRecordingStatus(): boolean {
    return this.isRecording;
  }

  async getRecordingDuration(): Promise<number> {
    if (this.recording) {
      const status = await this.recording.getStatusAsync();
      return (status as any).durationMillis || 0;
    }
    return 0;
  }

  async playbackAudio(uri: string): Promise<Audio.Sound | null> {
    try {
      const { sound } = await Audio.Sound.createAsync({ uri });
      await sound.playAsync();
      return sound;
    } catch (error) {
      console.error('Failed to play audio:', error);
      return null;
    }
  }

  async getAudioFileInfo(uri: string): Promise<FileSystem.FileInfo | null> {
    try {
      const info = await FileSystem.getInfoAsync(uri);
      return info;
    } catch (error) {
      console.error('Failed to get audio file info:', error);
      return null;
    }
  }

  async deleteAudioFile(uri: string): Promise<boolean> {
    try {
      await FileSystem.deleteAsync(uri);
      return true;
    } catch (error) {
      console.error('Failed to delete audio file:', error);
      return false;
    }
  }

  // Helper method to format duration
  formatDuration(durationMs: number): string {
    const seconds = Math.floor(durationMs / 1000);
    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = seconds % 60;
    
    return `${minutes}:${remainingSeconds.toString().padStart(2, '0')}`;
  }

  // Generate unique filename for recordings
  generateRecordingFilename(): string {
    const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
    const platform = Platform.OS;
    return `recording_${platform}_${timestamp}.m4a`;
  }

  // Save recording to permanent storage
  async saveRecording(uri: string, filename?: string): Promise<string | null> {
    try {
      const recordingDir = `${FileSystem.cacheDirectory || '/tmp/'}recordings/`;
      
      // Create recordings directory if it doesn't exist
      const dirInfo = await FileSystem.getInfoAsync(recordingDir);
      if (!dirInfo.exists) {
        await FileSystem.makeDirectoryAsync(recordingDir, { intermediates: true });
      }

      const finalFilename = filename || this.generateRecordingFilename();
      const finalUri = `${recordingDir}${finalFilename}`;

      await FileSystem.copyAsync({
        from: uri,
        to: finalUri,
      });

      return finalUri;
    } catch (error) {
      console.error('Failed to save recording:', error);
      return null;
    }
  }

  // Get all saved recordings
  async getSavedRecordings(): Promise<string[]> {
    try {
      const recordingDir = `${FileSystem.cacheDirectory || '/tmp/'}recordings/`;
      const dirInfo = await FileSystem.getInfoAsync(recordingDir);
      
      if (!dirInfo.exists) {
        return [];
      }

      const files = await FileSystem.readDirectoryAsync(recordingDir);
      return files.map(file => `${recordingDir}${file}`);
    } catch (error) {
      console.error('Failed to get saved recordings:', error);
      return [];
    }
  }
}

export const audioService = new AudioService();
export default audioService;