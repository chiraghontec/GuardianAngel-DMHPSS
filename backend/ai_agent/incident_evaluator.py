"""
Incident Evaluation System for Guardian Angel
Analyzes user interactions and health data to assess risk levels and trigger appropriate actions
"""

import json
import logging
import re
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass
from enum import Enum

class RiskLevel(Enum):
    LOW = "Low Risk"
    MEDIUM = "Medium Risk"
    HIGH = "High Risk"
    RECOVERY = "Low Risk (Recovery)"

@dataclass
class IncidentScenario:
    name: str
    keywords: List[str]
    risk_level: RiskLevel
    parameters: List[str]
    system_action: str
    escalation_required: bool

@dataclass
class UserAssessment:
    user_id: str
    timestamp: datetime
    scenario_match: Optional[IncidentScenario]
    risk_level: RiskLevel
    detected_parameters: List[str]
    recommended_actions: List[str]
    escalation_required: bool
    confidence_score: float

class IncidentEvaluator:
    """
    Evaluates user mental health incidents based on chat interactions and health data
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.scenarios = self._load_scenarios()
        
    def _load_scenarios(self) -> List[IncidentScenario]:
        """Load incident scenarios from the evaluation framework"""
        scenarios = [
            IncidentScenario(
                name="Mild Academic Stress",
                keywords=["exams", "pressure", "study", "test", "homework", "assignment", "deadline"],
                risk_level=RiskLevel.LOW,
                parameters=["recent_high_study_hours", "reduced_sleep_1_2_nights", "stress_keywords"],
                system_action="Provide quick coping tips (breathing exercises, study breaks) and share psychoeducational content",
                escalation_required=False
            ),
            IncidentScenario(
                name="Persistent Stress Pattern",
                keywords=["stressed", "pressure", "overwhelmed", "anxious", "worried"],
                risk_level=RiskLevel.MEDIUM,
                parameters=["consistent_poor_sleep_3plus_days", "activity_drop", "repeated_stress_signals"],
                system_action="Suggest counselor booking and provide stress management resources",
                escalation_required=True
            ),
            IncidentScenario(
                name="Isolation / Social Withdrawal",
                keywords=["lonely", "nobody", "isolated", "alone", "no friends", "withdrawn"],
                risk_level=RiskLevel.MEDIUM,
                parameters=["low_peer_interaction", "isolation_keywords", "activity_decline"],
                system_action="Suggest peer support resources and campus support connections",
                escalation_required=True
            ),
            IncidentScenario(
                name="Severe Emotional Distress",
                keywords=["hopeless", "depressed", "can't go on", "give up", "worthless", "suicide", "kill myself", "end it all"],
                risk_level=RiskLevel.HIGH,
                parameters=["severe_depression_keywords", "sudden_health_metric_drop", "negative_sentiment"],
                system_action="Immediate emergency intervention - hotline suggestion and counselor alert",
                escalation_required=True
            ),
            IncidentScenario(
                name="Burnout / Fatigue",
                keywords=["tired", "exhausted", "done with everything", "burnt out", "can't anymore"],
                risk_level=RiskLevel.MEDIUM,
                parameters=["chronic_poor_sleep", "activity_irregularities", "fatigue_keywords"],
                system_action="Provide rest scheduling tips and suggest confidential counselor booking",
                escalation_required=True
            ),
            IncidentScenario(
                name="Positive Recovery Trend",
                keywords=["better", "ok", "good", "relaxed", "improving", "feeling fine"],
                risk_level=RiskLevel.RECOVERY,
                parameters=["sleep_activity_stabilizing", "positive_language", "health_improvement"],
                system_action="Reinforce positive behavior and share motivational content",
                escalation_required=False
            )
        ]
        return scenarios
    
    def analyze_message(self, message: str, user_id: str, health_context: Dict = None) -> UserAssessment:
        """
        Analyze a user message and determine incident level and appropriate actions
        """
        message_lower = message.lower()
        detected_keywords = []
        detected_parameters = []
        matched_scenarios = []
        
        # Keyword analysis
        for scenario in self.scenarios:
            scenario_keywords = [kw for kw in scenario.keywords if kw in message_lower]
            if scenario_keywords:
                detected_keywords.extend(scenario_keywords)
                matched_scenarios.append((scenario, len(scenario_keywords)))
        
        # Health data analysis
        if health_context:
            health_parameters = self._analyze_health_data(health_context)
            detected_parameters.extend(health_parameters)
        
        # Message sentiment and pattern analysis
        sentiment_parameters = self._analyze_sentiment_patterns(message)
        detected_parameters.extend(sentiment_parameters)
        
        # Determine best matching scenario
        best_scenario = None
        max_confidence = 0.0
        
        if matched_scenarios:
            # Sort by keyword matches and risk level priority
            matched_scenarios.sort(key=lambda x: (x[1], x[0].risk_level.value), reverse=True)
            best_scenario = matched_scenarios[0][0]
            max_confidence = min(1.0, matched_scenarios[0][1] * 0.3 + len(detected_parameters) * 0.1)
        
        # Default to mild stress if keywords found but no specific scenario
        if detected_keywords and not best_scenario:
            best_scenario = self.scenarios[0]  # Mild Academic Stress
            max_confidence = 0.6
        
        # Determine risk level and actions
        risk_level = best_scenario.risk_level if best_scenario else RiskLevel.LOW
        recommended_actions = self._generate_actions(best_scenario, detected_parameters) if best_scenario else ["General wellness check"]
        
        return UserAssessment(
            user_id=user_id,
            timestamp=datetime.now(),
            scenario_match=best_scenario,
            risk_level=risk_level,
            detected_parameters=detected_parameters,
            recommended_actions=recommended_actions,
            escalation_required=best_scenario.escalation_required if best_scenario else False,
            confidence_score=max_confidence
        )
    
    def _analyze_health_data(self, health_context: Dict) -> List[str]:
        """Analyze health data for risk indicators"""
        parameters = []
        
        if "sleep_analysis" in health_context:
            sleep_data = health_context["sleep_analysis"]
            avg_sleep = sleep_data.get("average_sleep_hours", 8)
            if avg_sleep < 6:
                parameters.append("poor_sleep_pattern")
            if avg_sleep < 5:
                parameters.append("chronic_poor_sleep")
        
        if "activity_analysis" in health_context:
            activity_data = health_context["activity_analysis"]
            avg_steps = activity_data.get("average_daily_steps", 5000)
            if avg_steps < 3000:
                parameters.append("low_activity_levels")
            
            activity_trend = activity_data.get("activity_trend", "stable")
            if activity_trend == "decreasing":
                parameters.append("activity_decline")
        
        if "stress_analysis" in health_context:
            stress_data = health_context["stress_analysis"]
            avg_stress = stress_data.get("average_stress", 50)
            if avg_stress > 70:
                parameters.append("high_stress_levels")
            
            stress_trend = stress_data.get("stress_trend", "stable")
            if stress_trend == "increasing":
                parameters.append("increasing_stress_pattern")
        
        if "health_assessment" in health_context:
            assessment = health_context["health_assessment"]
            overall_score = assessment.get("overall_score", 75)
            if overall_score < 40:
                parameters.append("poor_overall_health")
            elif overall_score > 80:
                parameters.append("good_health_indicators")
        
        return parameters
    
    def _analyze_sentiment_patterns(self, message: str) -> List[str]:
        """Analyze message sentiment and linguistic patterns"""
        parameters = []
        message_lower = message.lower()
        
        # Negative sentiment indicators
        negative_patterns = [
            r"\b(can't|cannot|unable|impossible)\b",
            r"\b(never|nothing|nobody|nowhere)\b",
            r"\b(hate|awful|terrible|horrible)\b",
            r"\b(sad|crying|tears)\b"
        ]
        
        for pattern in negative_patterns:
            if re.search(pattern, message_lower):
                parameters.append("negative_sentiment_detected")
                break
        
        # Crisis language patterns
        crisis_patterns = [
            r"\b(want to die|kill myself|end it|suicide)\b",
            r"\b(no point|give up|can't take it)\b",
            r"\b(hopeless|worthless|useless)\b"
        ]
        
        for pattern in crisis_patterns:
            if re.search(pattern, message_lower):
                parameters.append("crisis_language_detected")
                break
        
        # Positive recovery indicators
        positive_patterns = [
            r"\b(better|improving|good|great|fine)\b",
            r"\b(happy|glad|relieved|calm)\b",
            r"\b(progress|achievement|success)\b"
        ]
        
        for pattern in positive_patterns:
            if re.search(pattern, message_lower):
                parameters.append("positive_indicators_present")
                break
        
        return parameters
    
    def _generate_actions(self, scenario: IncidentScenario, parameters: List[str]) -> List[str]:
        """Generate specific actions based on scenario and detected parameters"""
        base_actions = []
        
        if scenario.risk_level == RiskLevel.LOW:
            base_actions = [
                "Provide stress management techniques",
                "Share breathing exercises and relaxation tips",
                "Suggest study break strategies",
                "Offer motivational content"
            ]
        
        elif scenario.risk_level == RiskLevel.MEDIUM:
            base_actions = [
                "Recommend counselor session booking",
                "Provide comprehensive stress management resources",
                "Suggest peer support connections",
                "Monitor conversation patterns more closely"
            ]
        
        elif scenario.risk_level == RiskLevel.HIGH:
            base_actions = [
                "IMMEDIATE: Suggest emergency hotline contact",
                "URGENT: Alert counselor/admin dashboard",
                "Provide crisis intervention resources",
                "Maintain close monitoring and follow-up"
            ]
        
        elif scenario.risk_level == RiskLevel.RECOVERY:
            base_actions = [
                "Congratulate positive progress",
                "Reinforce healthy behaviors",
                "Share motivational and educational content",
                "Encourage continued self-care practices"
            ]
        
        # Add parameter-specific actions
        if "poor_sleep_pattern" in parameters:
            base_actions.append("Provide sleep hygiene recommendations")
        
        if "low_activity_levels" in parameters:
            base_actions.append("Suggest gentle exercise and movement activities")
        
        if "crisis_language_detected" in parameters:
            base_actions.insert(0, "PRIORITY: Crisis intervention protocol activation")
        
        return base_actions
    
    def generate_response_recommendations(self, assessment: UserAssessment) -> Dict[str, Any]:
        """Generate specific response recommendations for the chatbot"""
        
        response_data = {
            "risk_level": assessment.risk_level.value,
            "confidence": assessment.confidence_score,
            "escalation_required": assessment.escalation_required,
            "immediate_actions": [],
            "response_tone": "supportive",
            "suggested_resources": [],
            "follow_up_required": False
        }
        
        if assessment.risk_level == RiskLevel.HIGH:
            response_data.update({
                "immediate_actions": [
                    "Display crisis hotline information",
                    "Send alert to counselor dashboard",
                    "Offer immediate connection to support"
                ],
                "response_tone": "urgent_but_caring",
                "follow_up_required": True,
                "priority_level": "emergency"
            })
        
        elif assessment.risk_level == RiskLevel.MEDIUM:
            response_data.update({
                "immediate_actions": [
                    "Offer counselor booking",
                    "Provide stress management tools",
                    "Suggest campus resources"
                ],
                "response_tone": "concerned_and_supportive",
                "follow_up_required": True,
                "priority_level": "elevated"
            })
        
        elif assessment.risk_level == RiskLevel.LOW:
            response_data.update({
                "immediate_actions": [
                    "Provide coping strategies",
                    "Share educational content",
                    "Offer self-help tools"
                ],
                "response_tone": "encouraging",
                "priority_level": "standard"
            })
        
        elif assessment.risk_level == RiskLevel.RECOVERY:
            response_data.update({
                "immediate_actions": [
                    "Acknowledge progress",
                    "Reinforce positive behaviors",
                    "Share motivational content"
                ],
                "response_tone": "congratulatory",
                "priority_level": "maintenance"
            })
        
        return response_data

# Global instance for easy import
incident_evaluator = IncidentEvaluator()