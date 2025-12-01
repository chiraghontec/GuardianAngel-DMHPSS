"""
Audio Processor Module for Guardian Angel
Handles audio transcription and bullying detection
"""

import os
import json
import tempfile
from datetime import datetime
from typing import Dict, List, Any, Optional

# Try to import speech recognition (optional)
try:
    import speech_recognition as sr
    SPEECH_RECOGNITION_AVAILABLE = True
except ImportError:
    SPEECH_RECOGNITION_AVAILABLE = False

# Try to import pydub for audio conversion
try:
    from pydub import AudioSegment
    PYDUB_AVAILABLE = True
except ImportError:
    PYDUB_AVAILABLE = False

# Try to import the AI agent for analysis
try:
    from ai_agent.google_adk_agent import adk_guardian_agent
    AGENT_AVAILABLE = True
except ImportError:
    AGENT_AVAILABLE = False


class AudioProcessor:
    """
    Audio processing class for Guardian Angel
    Handles audio file processing, transcription, and bullying detection
    """
    
    def __init__(self, trigger_words_path: str = 'trigger_words.json'):
        self.trigger_words = self._load_trigger_words(trigger_words_path)
        self.recognizer = sr.Recognizer() if SPEECH_RECOGNITION_AVAILABLE else None
        
    def _load_trigger_words(self, path: str) -> Dict[str, List[str]]:
        """Load trigger words from JSON file"""
        try:
            with open(path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            # Default trigger words
            return {
                "bullying_triggers": ["stupid", "idiot", "loser", "hate you"],
                "severe_triggers": ["kill yourself", "die", "suicide"],
                "depression_triggers": ["hopeless", "depressed", "worthless"],
                "anxiety_triggers": ["anxious", "worried", "panic", "scared"]
            }
    
    def transcribe_audio(self, audio_path: str) -> Dict[str, Any]:
        """
        Transcribe audio file to text
        
        Args:
            audio_path: Path to the audio file
            
        Returns:
            Dictionary with transcription result
        """
        if not SPEECH_RECOGNITION_AVAILABLE:
            return {
                'success': False,
                'error': 'Speech recognition not available. Install with: pip install SpeechRecognition',
                'transcription': None
            }
        
        wav_path = None
        try:
            # Check if we need to convert the audio file
            file_ext = os.path.splitext(audio_path)[1].lower()
            
            if file_ext not in ['.wav', '.aiff', '.flac']:
                # Need to convert to WAV using pydub
                if not PYDUB_AVAILABLE:
                    return {
                        'success': False,
                        'error': f'Cannot process {file_ext} files. Install pydub and ffmpeg: pip install pydub',
                        'transcription': None
                    }
                
                # Convert to WAV
                try:
                    audio = AudioSegment.from_file(audio_path)
                    # Create a temporary WAV file
                    with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp_file:
                        wav_path = tmp_file.name
                    audio.export(wav_path, format='wav')
                    audio_path_to_use = wav_path
                except Exception as e:
                    return {
                        'success': False,
                        'error': f'Audio conversion error: {str(e)}. Make sure ffmpeg is installed.',
                        'transcription': None
                    }
            else:
                audio_path_to_use = audio_path
            
            with sr.AudioFile(audio_path_to_use) as source:
                audio_data = self.recognizer.record(source)
                
            # Try Google Speech Recognition (free, no API key needed for basic usage)
            try:
                transcription = self.recognizer.recognize_google(audio_data)
                return {
                    'success': True,
                    'transcription': transcription,
                    'method': 'google'
                }
            except sr.UnknownValueError:
                return {
                    'success': False,
                    'error': 'Could not understand audio - speech not clear or no speech detected',
                    'transcription': None
                }
            except sr.RequestError as e:
                return {
                    'success': False,
                    'error': f'Speech recognition service error: {str(e)}',
                    'transcription': None
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'Audio processing error: {str(e)}',
                'transcription': None
            }
        finally:
            # Clean up temporary WAV file
            if wav_path and os.path.exists(wav_path):
                try:
                    os.remove(wav_path)
                except:
                    pass
    
    def detect_trigger_words(self, text: str) -> Dict[str, Any]:
        """
        Detect trigger words in text
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary with detected triggers and severity
        """
        text_lower = text.lower()
        detected = {
            'bullying': [],
            'severe': [],
            'depression': [],
            'anxiety': [],
            'other': []
        }
        
        # Check each category
        for word in self.trigger_words.get('bullying_triggers', []):
            if word.lower() in text_lower:
                detected['bullying'].append(word)
                
        for word in self.trigger_words.get('severe_triggers', []):
            if word.lower() in text_lower:
                detected['severe'].append(word)
                
        for word in self.trigger_words.get('depression_triggers', []):
            if word.lower() in text_lower:
                detected['depression'].append(word)
                
        for word in self.trigger_words.get('anxiety_triggers', []):
            if word.lower() in text_lower:
                detected['anxiety'].append(word)
        
        # Calculate severity (0-100)
        severity = 0
        if detected['severe']:
            severity = 100
        elif detected['bullying']:
            severity = max(severity, 70)
        elif detected['depression']:
            severity = max(severity, 60)
        elif detected['anxiety']:
            severity = max(severity, 40)
        
        total_triggers = sum(len(v) for v in detected.values())
        
        return {
            'detected_triggers': detected,
            'total_count': total_triggers,
            'severity': severity,
            'has_triggers': total_triggers > 0,
            'requires_intervention': severity >= 70
        }
    
    def analyze_text(self, text: str) -> Dict[str, Any]:
        """
        Analyze text for bullying and concerning content
        
        Args:
            text: Text to analyze
            
        Returns:
            Complete analysis result
        """
        trigger_result = self.detect_trigger_words(text)
        
        # Get AI analysis if available
        ai_analysis = None
        if AGENT_AVAILABLE:
            try:
                import asyncio
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                ai_response = loop.run_until_complete(
                    adk_guardian_agent.analyze_conversation(text, "anonymous")
                )
                ai_analysis = ai_response
            except Exception as e:
                ai_analysis = {'error': str(e)}
        
        return {
            'success': True,
            'text': text,
            'trigger_analysis': trigger_result,
            'ai_analysis': ai_analysis,
            'is_concerning': trigger_result['has_triggers'],
            'severity': trigger_result['severity'],
            'recommendations': self._get_recommendations(trigger_result),
            'timestamp': datetime.now().isoformat()
        }
    
    def _get_recommendations(self, trigger_result: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on trigger analysis"""
        recommendations = []
        
        if trigger_result['severity'] >= 100:
            recommendations.append("URGENT: Immediate intervention required. Contact emergency services or crisis helpline.")
            recommendations.append("Notify parents/guardians and school counselor immediately.")
        elif trigger_result['severity'] >= 70:
            recommendations.append("High concern detected. Schedule meeting with school counselor.")
            recommendations.append("Monitor student closely and maintain supportive communication.")
        elif trigger_result['severity'] >= 40:
            recommendations.append("Moderate concern detected. Check in with student about their wellbeing.")
            recommendations.append("Consider providing resources about stress management.")
        
        if trigger_result['detected_triggers'].get('depression'):
            recommendations.append("Depression indicators found. Consider mental health assessment.")
        
        if trigger_result['detected_triggers'].get('anxiety'):
            recommendations.append("Anxiety indicators found. Provide calming resources and support.")
            
        return recommendations
    
    def process_audio_file(self, audio_path: str, user_id: str = 'anonymous') -> Dict[str, Any]:
        """
        Complete audio processing pipeline
        
        Args:
            audio_path: Path to audio file
            user_id: User identifier
            
        Returns:
            Complete processing result
        """
        # Step 1: Transcribe audio
        transcription_result = self.transcribe_audio(audio_path)
        
        if not transcription_result['success']:
            return {
                'success': False,
                'error': transcription_result.get('error', 'Transcription failed'),
                'user_id': user_id,
                'timestamp': datetime.now().isoformat()
            }
        
        transcription = transcription_result['transcription']
        
        # Step 2: Analyze transcribed text
        analysis = self.analyze_text(transcription)
        
        return {
            'success': True,
            'user_id': user_id,
            'transcription': transcription,
            'analysis': analysis,
            'trigger_analysis': analysis['trigger_analysis'],
            'is_concerning': analysis['is_concerning'],
            'severity': analysis['severity'],
            'recommendations': analysis['recommendations'],
            'timestamp': datetime.now().isoformat()
        }


def analyze_text_only(text: str) -> Dict[str, Any]:
    """
    Standalone function to analyze text without audio processing
    
    Args:
        text: Text to analyze
        
    Returns:
        Analysis result dictionary
    """
    processor = AudioProcessor()
    return processor.analyze_text(text)


# For testing
if __name__ == '__main__':
    processor = AudioProcessor()
    
    # Test text analysis
    test_texts = [
        "Hello, how are you today?",
        "You are so stupid and nobody likes you",
        "I feel so hopeless and depressed lately",
        "I want to kill myself"
    ]
    
    print("=" * 60)
    print("Audio Processor Test")
    print("=" * 60)
    
    for text in test_texts:
        print(f"\nAnalyzing: '{text}'")
        result = processor.analyze_text(text)
        print(f"  Severity: {result['severity']}")
        print(f"  Triggers: {result['trigger_analysis']['detected_triggers']}")
        print(f"  Recommendations: {result['recommendations']}")
