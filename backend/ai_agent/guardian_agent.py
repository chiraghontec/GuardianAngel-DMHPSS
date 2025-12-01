"""
AI Agent for Guardian Angel - Mental Health Detection System
Uses Google ADK (Agent Development Kit) for audio processing and analysis
"""

import json
import os
from typing import List, Dict, Any
from datetime import datetime
import logging

class GuardianAngelAgent:
    """
    Main AI Agent class for bullying detection and health analysis
    """
    
    def __init__(self, config_path: str = "trigger_words.json"):
        self.config_path = config_path
        self.trigger_words = self.load_trigger_words()
        self.logger = self._setup_logging()
        
    def load_trigger_words(self) -> Dict[str, Any]:
        """Load trigger words configuration from JSON file"""
        try:
            with open(self.config_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            self.logger.error(f"Trigger words file not found: {self.config_path}")
            return {}
        except json.JSONDecodeError:
            self.logger.error(f"Invalid JSON in trigger words file: {self.config_path}")
            return {}
    
    def _setup_logging(self) -> logging.Logger:
        """Setup logging for the AI agent"""
        logger = logging.getLogger("GuardianAngelAgent")
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        
        return logger
    
    def process_audio_file(self, audio_path: str) -> Dict[str, Any]:
        """
        Process audio file for bullying detection
        
        Args:
            audio_path: Path to the audio file
            
        Returns:
            Dictionary containing analysis results
        """
        try:
            # Placeholder for actual audio processing
            # In real implementation, this would:
            # 1. Convert audio to text using speech-to-text API
            # 2. Analyze transcription for trigger words
            # 3. Calculate confidence scores
            # 4. Generate incident reports
            
            transcription = self._transcribe_audio(audio_path)
            analysis = self._analyze_transcription(transcription)
            
            result = {
                "audio_path": audio_path,
                "transcription": transcription,
                "analysis": analysis,
                "timestamp": datetime.now().isoformat(),
                "processing_status": "completed"
            }
            
            self.logger.info(f"Processed audio file: {audio_path}")
            return result
            
        except Exception as e:
            self.logger.error(f"Error processing audio file {audio_path}: {str(e)}")
            return {
                "audio_path": audio_path,
                "error": str(e),
                "processing_status": "failed",
                "timestamp": datetime.now().isoformat()
            }
    
    def _transcribe_audio(self, audio_path: str) -> str:
        """
        Transcribe audio to text
        Placeholder for Google Speech-to-Text API integration
        """
        # In real implementation, integrate with Google Speech-to-Text
        # For now, return mock transcription for demo
        mock_transcriptions = [
            "Hey, you're such a loser, nobody likes you anyway.",
            "Stop being so weird, you freak.",
            "You should just give up, you're pathetic.",
            "Nice job on the presentation today, that was really good.",
            "I hate you so much, just go away and never come back."
        ]
        
        # Return a random mock transcription for demo purposes
        import random
        return random.choice(mock_transcriptions)
    
    def _analyze_transcription(self, transcription: str) -> Dict[str, Any]:
        """
        Analyze transcription for bullying indicators
        
        Args:
            transcription: Text to analyze
            
        Returns:
            Analysis results including severity, triggers, and confidence
        """
        if not transcription:
            return {"severity": "none", "confidence": 0.0, "triggers": []}
        
        text_lower = transcription.lower()
        detected_triggers = []
        severity = "none"
        confidence = 0.0
        
        # Check for trigger words
        for category, words in self.trigger_words.items():
            if category == "severity_levels":
                continue
                
            if isinstance(words, list):
                for word in words:
                    if word.lower() in text_lower:
                        detected_triggers.append({
                            "word": word,
                            "category": category,
                            "position": text_lower.find(word.lower())
                        })
        
        # Calculate severity and confidence
        if detected_triggers:
            severity, confidence = self._calculate_severity_confidence(detected_triggers, text_lower)
        
        return {
            "severity": severity,
            "confidence": confidence,
            "triggers": detected_triggers,
            "bullying_detected": len(detected_triggers) > 0,
            "requires_intervention": severity in ["high", "critical"]
        }
    
    def _calculate_severity_confidence(self, triggers: List[Dict], text: str) -> tuple:
        """
        Calculate severity level and confidence score based on detected triggers
        
        Args:
            triggers: List of detected trigger words
            text: Full transcription text
            
        Returns:
            Tuple of (severity_level, confidence_score)
        """
        if not triggers:
            return "none", 0.0
        
        severity_scores = {"low": 1, "medium": 2, "high": 3, "critical": 4}
        max_severity = 0
        total_confidence = 0
        
        # Check severity levels
        for level, words in self.trigger_words.get("severity_levels", {}).items():
            for word in words:
                if word.lower() in text:
                    max_severity = max(max_severity, severity_scores[level])
                    total_confidence += severity_scores[level] * 0.2
        
        # Additional confidence factors
        if len(triggers) > 3:  # Multiple triggers
            total_confidence += 0.3
        
        if any("repeated" in trigger.get("category", "") for trigger in triggers):
            total_confidence += 0.2
        
        # Convert back to severity level
        severity_levels = ["none", "low", "medium", "high", "critical"]
        severity = severity_levels[min(max_severity, len(severity_levels) - 1)]
        
        # Normalize confidence score
        confidence = min(total_confidence, 1.0)
        
        return severity, confidence
    
    def analyze_health_data(self, health_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze health data for anomalies and patterns
        
        Args:
            health_data: Dictionary containing health metrics
            
        Returns:
            Analysis results and recommendations
        """
        try:
            analysis = {
                "health_score": self._calculate_health_score(health_data),
                "anomalies": self._detect_health_anomalies(health_data),
                "recommendations": self._generate_health_recommendations(health_data),
                "timestamp": datetime.now().isoformat()
            }
            
            return analysis
            
        except Exception as e:
            self.logger.error(f"Error analyzing health data: {str(e)}")
            return {"error": str(e), "timestamp": datetime.now().isoformat()}
    
    def _calculate_health_score(self, data: Dict[str, Any]) -> float:
        """Calculate overall health score from 0-100"""
        score = 50  # Base score
        
        # Heart rate analysis
        hr = data.get("heart_rate", 70)
        if 60 <= hr <= 100:
            score += 15
        elif hr > 100:
            score -= 10
        
        # Steps analysis
        steps = data.get("steps", 0)
        if steps >= 8000:
            score += 15
        elif steps >= 5000:
            score += 10
        
        # Sleep analysis
        sleep = data.get("sleep_hours", 8)
        if 7 <= sleep <= 9:
            score += 15
        elif sleep < 6:
            score -= 15
        
        # Stress level
        stress = data.get("stress_level", "medium")
        if stress == "low":
            score += 5
        elif stress == "high":
            score -= 15
        
        return max(0, min(100, score))
    
    def _detect_health_anomalies(self, data: Dict[str, Any]) -> List[str]:
        """Detect health anomalies"""
        anomalies = []
        
        hr = data.get("heart_rate", 70)
        if hr > 120:
            anomalies.append("Elevated heart rate detected")
        elif hr < 50:
            anomalies.append("Low heart rate detected")
        
        sleep = data.get("sleep_hours", 8)
        if sleep < 5:
            anomalies.append("Insufficient sleep detected")
        
        if data.get("stress_level") == "high":
            anomalies.append("High stress level detected")
        
        return anomalies
    
    def _generate_health_recommendations(self, data: Dict[str, Any]) -> List[str]:
        """Generate health recommendations"""
        recommendations = []
        
        if data.get("steps", 0) < 5000:
            recommendations.append("Increase daily physical activity")
        
        if data.get("sleep_hours", 8) < 7:
            recommendations.append("Improve sleep schedule and duration")
        
        if data.get("stress_level") == "high":
            recommendations.append("Consider stress management techniques")
        
        return recommendations
    
    def generate_incident_report(self, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate comprehensive incident report
        
        Args:
            analysis_data: Combined analysis from audio and health data
            
        Returns:
            Formatted incident report
        """
        report_id = f"RPT_{datetime.now().strftime('%d%m%y_%H%M%S')}"
        
        report = {
            "report_id": report_id,
            "timestamp": datetime.now().isoformat(),
            "student_id": analysis_data.get("student_id", "UNKNOWN"),
            "incident_type": "bullying_detection",
            "severity": analysis_data.get("severity", "medium"),
            "confidence": analysis_data.get("confidence", 0.0),
            "triggers_detected": analysis_data.get("triggers", []),
            "transcription": analysis_data.get("transcription", ""),
            "health_context": analysis_data.get("health_data", {}),
            "recommendations": self._generate_intervention_recommendations(analysis_data),
            "next_steps": self._generate_next_steps(analysis_data)
        }
        
        return report
    
    def _generate_intervention_recommendations(self, data: Dict[str, Any]) -> List[str]:
        """Generate intervention recommendations based on analysis"""
        recommendations = []
        severity = data.get("severity", "medium")
        
        if severity in ["high", "critical"]:
            recommendations.extend([
                "Immediate counselor notification required",
                "Parent/guardian alert necessary",
                "Student safety assessment needed"
            ])
        elif severity == "medium":
            recommendations.extend([
                "Schedule counselor session within 24 hours",
                "Monitor student behavior closely",
                "Consider peer mediation if appropriate"
            ])
        else:
            recommendations.extend([
                "Document incident for pattern analysis",
                "Continue monitoring"
            ])
        
        return recommendations
    
    def _generate_next_steps(self, data: Dict[str, Any]) -> List[str]:
        """Generate specific next steps"""
        steps = []
        
        if data.get("confidence", 0) > 0.7:
            steps.append("High confidence - proceed with intervention")
        else:
            steps.append("Review and validate findings before intervention")
        
        steps.extend([
            "Update student profile with incident details",
            "Schedule follow-up assessment",
            "Document all actions taken"
        ])
        
        return steps