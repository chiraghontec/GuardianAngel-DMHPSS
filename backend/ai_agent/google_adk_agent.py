"""
Google ADK Integrated Guardian Angel AI Agent
Combines health data analysis, audio processing, vector database, and conversational AI
with incident evaluation system for comprehensive mental health support
"""

import os
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from pathlib import Path
import asyncio

# Import our existing components
try:
    from .vector_database_service_simple import vector_db_service
    from ai_agent.pinecone_handler import PineconeHandler
    from .incident_evaluator import incident_evaluator, RiskLevel
except ImportError:
    vector_db_service = None
    PineconeHandler = None
    incident_evaluator = None

# Import enhanced guardian agent from main Guardian-Angel folder
import sys
guardian_backend_path = os.path.join(os.path.dirname(__file__), '..', '..', 'Guardian-Angel', 'backend')
sys.path.append(guardian_backend_path)

try:
    from .enhanced_guardian_agent import EnhancedGuardianAgent
    ENHANCED_AGENT_AVAILABLE = True
except ImportError:
    try:
        from ai_agent.enhanced_guardian_agent import EnhancedGuardianAgent
        ENHANCED_AGENT_AVAILABLE = True
    except ImportError:
        print("⚠️ Enhanced Guardian Agent not found - using basic functionality")
        EnhancedGuardianAgent = None
        ENHANCED_AGENT_AVAILABLE = False
    ENHANCED_AGENT_AVAILABLE = False

class GoogleADKGuardianAgent:
    """
    Google ADK-powered Guardian Angel AI Agent with comprehensive health analysis
    and conversational interface for ADK Web visualization
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Initialize components
        self.enhanced_agent = EnhancedGuardianAgent() if ENHANCED_AGENT_AVAILABLE else None
        self.vector_db = vector_db_service
        self.pinecone_handler = PineconeHandler() if PineconeHandler else None
        
        # Agent configuration for Google ADK
        self.agent_config = {
            "name": "Guardian Angel",
            "description": "Mental Health and Psychological Support System for Students",
            "capabilities": [
                "health_data_analysis",
                "conversation_monitoring", 
                "bullying_detection",
                "stress_pattern_recognition",
                "personalized_recommendations",
                "crisis_intervention"
            ],
            "personality": "empathetic, professional, supportive",
            "context_retention": True,
            "vector_memory": True
        }
        
        # Conversation context and memory
        self.conversation_history = []
        self.user_context = {}
        self.health_context = {}
        
        # Trigger words for monitoring
        self.trigger_words = self._load_trigger_words()
        
        self.logger.info("Google ADK Guardian Agent initialized")
    
    def _load_trigger_words(self) -> Dict[str, List[str]]:
        """Load trigger words configuration"""
        trigger_words_path = os.path.join(os.path.dirname(__file__), 'trigger_words.json')
        
        try:
            with open(trigger_words_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            # Default trigger words if file not found
            return {
                "bullying": ["bully", "harassment", "mean", "hurt", "embarrassed", "humiliated"],
                "depression": ["sad", "hopeless", "worthless", "depressed", "down", "empty"],
                "anxiety": ["anxious", "worried", "panic", "nervous", "scared", "overwhelmed"],
                "stress": ["stressed", "pressure", "exhausted", "burnout", "overloaded"],
                "self_harm": ["hurt myself", "end it", "suicide", "kill myself", "self harm"],
                "crisis": ["emergency", "help me", "crisis", "urgent", "desperate"]
            }
    
    async def process_user_message(self, message: str, user_id: str, session_id: str = None) -> Dict[str, Any]:
        """
        Process user message with comprehensive analysis and ADK integration
        
        Args:
            message: User's message/transcription
            user_id: User identifier
            session_id: Optional session identifier
            
        Returns:
            Comprehensive response with analysis, recommendations, and context
        """
        try:
            # Analyze message for triggers and sentiment
            message_analysis = await self._analyze_message(message, user_id)
            
            # Get user health context
            health_context = await self._get_user_health_context(user_id)
            
            # Search for similar patterns in conversation history
            pattern_analysis = await self._analyze_conversation_patterns(message, user_id)
            
            # Generate ADK-compatible response
            adk_response = await self._generate_adk_response(
                message, 
                message_analysis, 
                health_context, 
                pattern_analysis,
                user_id,
                session_id
            )
            
            # Store conversation in vector database
            await self._store_conversation(message, user_id, message_analysis, session_id)
            
            # Update user context
            await self._update_user_context(user_id, message_analysis, health_context)
            
            return adk_response
            
        except Exception as e:
            self.logger.error(f"Error processing user message: {e}")
            return self._generate_error_response(str(e))
    
    async def _analyze_message(self, message: str, user_id: str) -> Dict[str, Any]:
        """Analyze message for triggers, sentiment, and patterns"""
        analysis = {
            "message": message,
            "timestamp": datetime.now().isoformat(),
            "user_id": user_id,
            "triggers_detected": [],
            "severity_level": "low",
            "sentiment": "neutral",
            "keywords": [],
            "requires_intervention": False
        }
        
        # Check for trigger words
        for category, words in self.trigger_words.items():
            detected_words = [word for word in words if word.lower() in message.lower()]
            if detected_words:
                analysis["triggers_detected"].append({
                    "category": category,
                    "words": detected_words,
                    "severity": self._calculate_severity(category, detected_words)
                })
        
        # Determine overall severity
        if analysis["triggers_detected"]:
            severities = [trigger["severity"] for trigger in analysis["triggers_detected"]]
            if "critical" in severities:
                analysis["severity_level"] = "critical"
                analysis["requires_intervention"] = True
            elif "high" in severities:
                analysis["severity_level"] = "high"
                analysis["requires_intervention"] = True
            elif "medium" in severities:
                analysis["severity_level"] = "medium"
        
        # Extract keywords (simplified)
        analysis["keywords"] = [word for word in message.split() if len(word) > 4]
        
        return analysis
    
    async def _get_user_health_context(self, user_id: str) -> Dict[str, Any]:
        """Get comprehensive health context for user from vector database"""
        health_context = {
            "user_id": user_id,
            "recent_metrics": {},
            "trends": {},
            "concerns": [],
            "recommendations": [],
            "sleep_data": {},
            "activity_data": {},
            "heart_rate_data": {}
        }
        
        try:
            # Use the properly connected vector database service
            if vector_db_service and vector_db_service.index:
                print(f"🔍 Searching for health data for user: {user_id}")
                
                # Search for user's health data in the vector database
                query_embedding = vector_db_service._generate_embedding(f"health data user {user_id}")
                
                # Query for health data
                results = vector_db_service.index.query(
                    vector=query_embedding,
                    top_k=100,  # Get more results to filter through
                    include_metadata=True,
                    filter={"type": "health_data"}
                )
                
                print(f"📊 Found {len(results.matches)} health data records")
                
                # Process the results and organize by data type
                sleep_records = []
                activity_records = []
                hr_records = []
                
                for match in results.matches:
                    metadata = match.metadata
                    
                    # Get data type from metadata
                    data_type = metadata.get("data_type")
                    
                    if data_type == "sleep":
                        sleep_record = {
                            "date": metadata.get("date", "Unknown"),
                            "duration_hours": float(metadata.get("sleep_duration", 0)),
                            "sleep_score": int(metadata.get("sleep_score", 0)),
                            "deep_sleep_hours": float(metadata.get("deep_sleep", 0)),
                            "light_sleep_hours": float(metadata.get("light_sleep", 0)),
                            "rem_sleep_hours": float(metadata.get("rem_sleep", 0))
                        }
                        sleep_records.append(sleep_record)
                        
                    elif data_type == "activity":
                        activity_record = {
                            "date": metadata.get("date", "Unknown"),
                            "steps": metadata.get("steps", 0),
                            "calories": metadata.get("calories", 0),
                            "distance_km": metadata.get("distance", 0),
                            "active_minutes": metadata.get("active_minutes", 0)
                        }
                        activity_records.append(activity_record)
                        
                    elif data_type == "heart_rate":
                        hr_record = {
                            "date": metadata.get("date", "Unknown"),
                            "avg_heart_rate": metadata.get("avg_hr", 0),
                            "resting_hr": metadata.get("resting_hr", 0),
                            "max_hr": metadata.get("max_hr", 0),
                            "hr_variability": metadata.get("hr_variability", 0)
                        }
                        hr_records.append(hr_record)
                
                # Process sleep data
                if sleep_records:
                    # Sort by date if available
                    sleep_records.sort(key=lambda x: x.get('date', ''), reverse=True)
                    recent_sleep = sleep_records[:7]  # Last 7 days
                    
                    avg_duration = sum(s.get('duration_hours', 0) for s in recent_sleep) / len(recent_sleep) if recent_sleep else 0
                    
                    health_context["sleep_data"] = {
                        "last_7_days": recent_sleep,
                        "avg_duration": avg_duration,
                        "sleep_quality_trend": "available" if recent_sleep else "no_data",
                        "total_records": len(sleep_records)
                    }
                
                # Process activity data
                if activity_records:
                    activity_records.sort(key=lambda x: x.get('date', ''), reverse=True)
                    recent_activity = activity_records[:7]
                    
                    avg_steps = sum(a.get('steps', 0) for a in recent_activity) / len(recent_activity) if recent_activity else 0
                    
                    health_context["activity_data"] = {
                        "last_7_days": recent_activity,
                        "avg_steps": avg_steps,
                        "activity_trend": "active" if avg_steps > 7500 else "low_activity",
                        "total_records": len(activity_records)
                    }
                
                # Process heart rate data
                if hr_records:
                    hr_records.sort(key=lambda x: x.get('date', ''), reverse=True)
                    recent_hr = hr_records[:7]
                    
                    avg_resting_hr = sum(h.get('resting_hr', 0) for h in recent_hr) / len(recent_hr) if recent_hr else 0
                    
                    health_context["heart_rate_data"] = {
                        "last_7_days": recent_hr,
                        "avg_resting_hr": avg_resting_hr,
                        "hr_trend": "normal" if 60 <= avg_resting_hr <= 80 else "monitor",
                        "total_records": len(hr_records)
                    }
                
                # Calculate overall health assessment
                data_available = bool(sleep_records or activity_records or hr_records)
                overall_score = self._calculate_health_score(sleep_records, activity_records, hr_records)
                
                health_context["health_assessment"] = {
                    "overall_score": overall_score,
                    "data_availability": data_available,
                    "last_updated": datetime.now().isoformat(),
                    "total_health_records": len(results.matches)
                }
                
                print(f"🏥 Health context summary: Sleep={len(sleep_records)}, Activity={len(activity_records)}, HR={len(hr_records)}")
                
            else:
                print("❌ Vector database not available")
                health_context["health_assessment"] = {
                    "data_availability": False,
                    "error": "Vector database not connected"
                }
            
            return health_context
            
        except Exception as e:
            self.logger.error(f"Error getting health context: {e}")
            print(f"❌ Health context error: {e}")
            health_context["health_assessment"] = {
                "data_availability": False,
                "error": str(e)
            }
            return health_context

    def _calculate_health_score(self, sleep_data: List, activity_data: List, hr_data: List) -> float:
        """Calculate overall health score from 0-100"""
        score = 0
        factors = 0
        
        # Sleep score (0-40 points)
        if sleep_data:
            avg_sleep = sum(s.get('duration_hours', 0) for s in sleep_data) / len(sleep_data)
            if 7 <= avg_sleep <= 9:
                score += 40
            elif 6 <= avg_sleep < 7 or 9 < avg_sleep <= 10:
                score += 30
            else:
                score += 15
            factors += 1
        
        # Activity score (0-35 points)
        if activity_data:
            avg_steps = sum(a.get('steps', 0) for a in activity_data) / len(activity_data)
            if avg_steps >= 10000:
                score += 35
            elif avg_steps >= 7500:
                score += 25
            elif avg_steps >= 5000:
                score += 15
            else:
                score += 5
            factors += 1
        
        # Heart rate score (0-25 points)
        if hr_data:
            avg_resting = sum(h.get('resting_hr', 0) for h in hr_data) / len(hr_data)
            if 60 <= avg_resting <= 80:
                score += 25
            elif 50 <= avg_resting < 60 or 80 < avg_resting <= 90:
                score += 20
            else:
                score += 10
            factors += 1
        
        return score / factors if factors > 0 else 0
    
    async def _analyze_conversation_patterns(self, message: str, user_id: str) -> Dict[str, Any]:
        """Analyze conversation patterns using vector search"""
        pattern_analysis = {
            "similar_conversations": [],
            "recurring_themes": [],
            "escalation_risk": "low",
            "intervention_suggestions": []
        }
        
        try:
            if self.vector_db:
                # Search for similar conversations
                similar = self.vector_db.search_similar_patterns(
                    query_text=message,
                    filter_type="conversation",
                    top_k=5
                )
                pattern_analysis["similar_conversations"] = similar
                
                # Analyze for escalation patterns
                user_conversations = self.vector_db.search_similar_patterns(
                    query_text=f"user:{user_id}",
                    filter_type="conversation",
                    top_k=10
                )
                pattern_analysis["user_history"] = user_conversations
                
            return pattern_analysis
            
        except Exception as e:
            self.logger.error(f"Error analyzing patterns: {e}")
            return pattern_analysis
    
    async def _generate_adk_response(self, message: str, message_analysis: Dict, health_context: Dict, 
                                   pattern_analysis: Dict, user_id: str, session_id: str = None) -> Dict[str, Any]:
        """Generate Google ADK compatible response"""
        
        # Base response structure for ADK
        adk_response = {
            "type": "agent_response",
            "agent_id": "guardian_angel",
            "session_id": session_id or f"session_{user_id}_{datetime.now().timestamp()}",
            "timestamp": datetime.now().isoformat(),
            "user_id": user_id,
            "response": {
                "text": "",
                "actions": [],
                "recommendations": [],
                "alerts": []
            },
            "context": {
                "health_insights": health_context,
                "conversation_analysis": message_analysis,
                "pattern_analysis": pattern_analysis
            },
            "metadata": {
                "requires_followup": False,
                "intervention_level": message_analysis.get("severity_level", "low"),
                "confidence_score": 0.85
            }
        }
        
        # Generate appropriate response based on analysis
        if message_analysis["severity_level"] == "critical":
            adk_response["response"]["text"] = self._generate_crisis_response(message_analysis, health_context)
            adk_response["response"]["actions"].append({
                "type": "emergency_alert",
                "priority": "immediate",
                "recipients": ["counselor", "emergency_contact"]
            })
            adk_response["metadata"]["requires_followup"] = True
            
        elif message_analysis["severity_level"] == "high":
            adk_response["response"]["text"] = self._generate_concern_response(message_analysis, health_context)
            adk_response["response"]["actions"].append({
                "type": "counselor_notification",
                "priority": "high",
                "timeline": "within_24_hours"
            })
            
        elif message_analysis["severity_level"] == "medium":
            adk_response["response"]["text"] = self._generate_supportive_response(message_analysis, health_context)
            adk_response["response"]["recommendations"] = self._generate_recommendations(health_context)
            
        else:
            adk_response["response"]["text"] = self._generate_normal_response(message_analysis, health_context)
            adk_response["response"]["recommendations"] = self._generate_wellness_tips(health_context)
        
        return adk_response
    
    def _generate_crisis_response(self, analysis: Dict, health_context: Dict) -> str:
        """Generate response for crisis situations"""
        return (
            "I'm very concerned about what you've shared with me. Your wellbeing is important, "
            "and I want to make sure you get the support you need right away. "
            "I'm alerting a counselor who can help you immediately. "
            "If you're in immediate danger, please call emergency services or a crisis hotline. "
            "You're not alone in this."
        )
    
    def _generate_concern_response(self, analysis: Dict, health_context: Dict) -> str:
        """Generate response for concerning situations"""
        triggers = analysis.get("triggers_detected", [])
        trigger_categories = [t["category"] for t in triggers]
        
        if "bullying" in trigger_categories:
            return (
                "I'm sorry you're experiencing this situation. What you're describing sounds "
                "really difficult and you shouldn't have to handle it alone. "
                "I'm going to make sure a counselor follows up with you soon. "
                "In the meantime, please know that this isn't your fault."
            )
        elif "anxiety" in trigger_categories or "stress" in trigger_categories:
            return (
                "It sounds like you're dealing with a lot of stress right now. "
                "These feelings are valid, and there are strategies that can help. "
                "I'm scheduling a check-in with a counselor who can work with you "
                "on some coping techniques. Would you like some immediate breathing exercises?"
            )
        else:
            return (
                "Thank you for sharing this with me. I can hear that you're going through "
                "a challenging time. I want to make sure you have the right support, "
                "so I'm arranging for a counselor to reach out to you."
            )
    
    def _generate_supportive_response(self, analysis: Dict, health_context: Dict) -> str:
        """Generate supportive response for moderate concerns"""
        return (
            "I appreciate you sharing this with me. It takes courage to talk about what "
            "you're experiencing. Based on what you've told me and your recent health patterns, "
            "I have some suggestions that might help. How have you been feeling overall lately?"
        )
    
    def _generate_normal_response(self, analysis: Dict, health_context: Dict) -> str:
        """Generate normal supportive response"""
        return (
            "Thanks for checking in with me. I'm here to support your wellbeing. "
            "How are you feeling today? I noticed some interesting patterns in your "
            "health data that we could discuss."
        )
    
    def _generate_recommendations(self, health_context: Dict) -> List[Dict[str, Any]]:
        """Generate personalized recommendations"""
        recommendations = []
        
        if health_context.get("recent_metrics"):
            # Analyze health metrics for recommendations
            metrics = health_context["recent_metrics"]
            
            if metrics.get("sleep_average", 8) < 7:
                recommendations.append({
                    "type": "sleep_improvement",
                    "title": "Sleep Optimization",
                    "description": "Your sleep patterns show room for improvement",
                    "actions": ["Set consistent bedtime", "Limit screen time before bed", "Create relaxing routine"]
                })
            
            if metrics.get("stress_level", "low") in ["medium", "high"]:
                recommendations.append({
                    "type": "stress_management",
                    "title": "Stress Reduction",
                    "description": "Let's work on managing your stress levels",
                    "actions": ["Try mindfulness exercises", "Take regular breaks", "Talk to someone you trust"]
                })
        
        return recommendations
    
    def _generate_wellness_tips(self, health_context: Dict) -> List[Dict[str, Any]]:
        """Generate general wellness tips"""
        return [
            {
                "type": "wellness_tip",
                "title": "Daily Check-in",
                "description": "Take a moment to assess how you're feeling physically and emotionally"
            },
            {
                "type": "wellness_tip", 
                "title": "Stay Connected",
                "description": "Reach out to friends, family, or counselors when you need support"
            }
        ]
    
    async def chat_with_health_context(self, message: str, user_id: str, session_id: str = None) -> Dict[str, Any]:
        """
        Main chat method with comprehensive incident evaluation and health context integration
        """
        try:
            # Get user's health context
            health_context = await self._get_user_health_context(user_id)
            
            # Perform incident evaluation using the new system
            if incident_evaluator:
                incident_assessment = incident_evaluator.analyze_message(message, user_id, health_context)
                response_recommendations = incident_evaluator.generate_response_recommendations(incident_assessment)
            else:
                # Fallback to basic analysis
                incident_assessment = None
                response_recommendations = {"risk_level": "Low Risk", "escalation_required": False}
            
            # Basic message analysis (legacy support)
            message_analysis = await self._analyze_message(message, user_id)
            
            # Generate comprehensive response based on incident evaluation
            adk_response = {
                "type": "agent_response",
                "agent_id": "guardian_angel",
                "session_id": session_id or f"session_{user_id}_{datetime.now().timestamp()}",
                "timestamp": datetime.now().isoformat(),
                "user_id": user_id,
                "response": {
                    "text": "",
                    "actions": [],
                    "recommendations": [],
                    "alerts": []
                },
                "context": {
                    "health_insights": health_context,
                    "conversation_analysis": message_analysis,
                    "incident_assessment": incident_assessment.__dict__ if incident_assessment else None,
                    "response_guidance": response_recommendations
                },
                "metadata": {
                    "requires_followup": response_recommendations.get("follow_up_required", False),
                    "intervention_level": response_recommendations.get("priority_level", "standard"),
                    "confidence_score": incident_assessment.confidence_score if incident_assessment else 0.7
                }
            }
            
            # Generate response based on incident evaluation
            if incident_assessment and incident_assessment.risk_level == RiskLevel.HIGH:
                adk_response["response"]["text"] = self._generate_crisis_response_with_actions(
                    incident_assessment, health_context, response_recommendations
                )
                adk_response["response"]["actions"] = self._generate_crisis_actions(incident_assessment)
                
            elif incident_assessment and incident_assessment.risk_level == RiskLevel.MEDIUM:
                adk_response["response"]["text"] = self._generate_medium_risk_response(
                    incident_assessment, health_context, response_recommendations
                )
                adk_response["response"]["actions"] = self._generate_medium_risk_actions(incident_assessment)
                
            elif incident_assessment and incident_assessment.risk_level == RiskLevel.RECOVERY:
                adk_response["response"]["text"] = self._generate_recovery_response(
                    incident_assessment, health_context
                )
                adk_response["response"]["actions"] = self._generate_recovery_actions()
                
            else:  # Low risk or no assessment
                adk_response["response"]["text"] = self._generate_supportive_response_with_context(
                    message, health_context, incident_assessment
                )
                adk_response["response"]["actions"] = self._generate_standard_actions()
            
            # Add recommendations based on assessment
            if incident_assessment:
                adk_response["response"]["recommendations"] = self._convert_to_recommendations(
                    incident_assessment.recommended_actions
                )
            else:
                adk_response["response"]["recommendations"] = self._generate_wellness_tips(health_context)
            
            # Store conversation for future analysis
            await self._store_conversation_with_assessment(message, user_id, incident_assessment, session_id)
            
            # Update user context
            await self._update_user_context(user_id, message_analysis, health_context)
            
            return adk_response
            
        except Exception as e:
            self.logger.error(f"Error in chat_with_health_context: {e}")
            return self._generate_error_response(str(e))
    
    def _generate_crisis_response_with_actions(self, assessment, health_context, recommendations) -> str:
        """Generate crisis response with specific actions from incident evaluation"""
        base_response = (
            "I'm very concerned about what you've shared with me. Your safety and wellbeing are my top priority. "
            "You don't have to go through this alone - there are people who want to help you right now."
        )
        
        if "crisis_language_detected" in assessment.detected_parameters:
            base_response += "\n\n🚨 **Immediate Support Available:**\n"
            base_response += "• **Crisis Hotline**: 1-800-273-8255 (24/7 support)\n"
            base_response += "• **Campus Counseling**: Available for immediate consultation\n"
            base_response += "• **Emergency Services**: If you're in immediate danger, please call 911"
        
        return base_response
    
    def _generate_medium_risk_response(self, assessment, health_context, recommendations) -> str:
        """Generate response for medium risk situations"""
        scenario_name = assessment.scenario_match.name if assessment.scenario_match else "General Concern"
        
        if scenario_name == "Persistent Stress Pattern":
            return (
                "I can see that you've been dealing with ongoing stress, and that's really tough. "
                "Your feelings are completely valid, and it's important that we address this together. "
                "I'd like to help you develop some strategies to manage this stress and connect you with additional support."
            )
        elif scenario_name == "Isolation / Social Withdrawal":
            return (
                "Feeling isolated can be really difficult, and I want you to know that reaching out here shows real strength. "
                "You don't have to face this alone. Let's explore some ways to help you feel more connected and supported."
            )
        elif scenario_name == "Burnout / Fatigue":
            return (
                "It sounds like you're experiencing burnout, which is your mind and body telling you they need care. "
                "This is actually very common among students, and there are effective ways to help you recover and feel better."
            )
        else:
            return (
                "Thank you for sharing what's going on with you. I can hear that you're going through a challenging time, "
                "and I want to help you find the right support and strategies to feel better."
            )
    
    def _generate_recovery_response(self, assessment, health_context) -> str:
        """Generate response for positive recovery trends"""
        return (
            "It's wonderful to hear that you're feeling better! 🌟 Your progress shows real strength and resilience. "
            "Keep up the great work with whatever strategies have been helping you. "
            "Remember, recovery isn't always linear, and I'm here to support you through any ups and downs."
        )
    
    def _generate_supportive_response_with_context(self, message, health_context, assessment) -> str:
        """Generate supportive response with health context and data access"""
        
        # Check if user is asking about specific health data
        message_lower = message.lower()
        health_data_available = health_context.get("health_assessment", {}).get("data_availability", False)
        
        # Sleep-related queries
        if any(keyword in message_lower for keyword in ["sleep", "sleeping", "sleep time", "sleep pattern", "insomnia", "tired"]):
            if health_data_available and health_context.get("sleep_data"):
                sleep_data = health_context["sleep_data"]
                last_week_sleep = sleep_data.get("last_7_days", [])
                avg_duration = sleep_data.get("avg_duration", 0)
                
                response = "I can see your sleep data from last week! Here's what I found:\n\n"
                
                if last_week_sleep:
                    response += "📊 **Your Sleep Pattern (Last 7 Days):**\n"
                    for day_data in last_week_sleep[:7]:
                        date = day_data.get('date', 'Unknown')
                        duration = day_data.get('duration_hours', 0)
                        score = day_data.get('sleep_score', 0)
                        response += f"• {date}: {duration:.1f} hours"
                        if score > 0:
                            response += f" (Quality: {score}/100)"
                        response += "\n"
                    
                    response += f"\n📈 **Weekly Average**: {avg_duration:.1f} hours per night\n"
                    
                    # Provide analysis
                    if avg_duration < 7:
                        response += "\n⚠️ Your sleep duration is below the recommended 7-9 hours. This could be contributing to feeling tired and stressed."
                    elif avg_duration > 9:
                        response += "\n💤 You're getting quite a bit of sleep. If you're still feeling tired, we might want to look at sleep quality."
                    else:
                        response += "\n✅ Your sleep duration looks good! You're within the healthy 7-9 hour range."
                    
                    response += "\n\n💡 Based on your sleep patterns, would you like some personalized tips to improve your sleep quality or address any specific sleep concerns?"
                else:
                    response += "I don't see detailed sleep data for the past week, but I'm here to help with your sleep concerns."
            else:
                response = (
                    "I understand you're having sleep issues. While I don't currently have access to your detailed sleep data, "
                    "I can still help you improve your sleep. "
                    "\n\nCould you tell me more about your sleep patterns? For example:\n"
                    "• How many hours are you typically sleeping?\n"
                    "• What time do you usually go to bed and wake up?\n"
                    "• Are you having trouble falling asleep, staying asleep, or both?\n"
                    "\nThis will help me provide personalized advice for better sleep."
                )
        
        # Activity/fitness related queries
        elif any(keyword in message_lower for keyword in ["steps", "exercise", "activity", "walking", "fitness"]):
            if health_data_available and health_context.get("activity_data"):
                activity_data = health_context["activity_data"]
                last_week_activity = activity_data.get("last_7_days", [])
                avg_steps = activity_data.get("avg_steps", 0)
                
                response = "Here's your activity data from last week! 🏃‍♂️\n\n"
                
                if last_week_activity:
                    response += "📊 **Your Daily Activity (Last 7 Days):**\n"
                    for day_data in last_week_activity[:7]:
                        date = day_data.get('date', 'Unknown')
                        steps = day_data.get('steps', 0)
                        calories = day_data.get('calories', 0)
                        distance = day_data.get('distance_km', 0)
                        response += f"• {date}: {steps:,} steps"
                        if calories > 0:
                            response += f", {calories} calories"
                        if distance > 0:
                            response += f", {distance:.1f}km"
                        response += "\n"
                    
                    response += f"\n📈 **Weekly Average**: {avg_steps:,.0f} steps per day\n"
                    
                    # Provide analysis
                    if avg_steps >= 10000:
                        response += "\n🎉 Excellent! You're hitting the recommended 10,000+ steps daily."
                    elif avg_steps >= 7500:
                        response += "\n👍 Good activity level! You're close to the 10,000 step goal."
                    else:
                        response += "\n💪 There's room to increase your activity. Even small increases can boost your mood and energy."
                    
                    response += "\n\nHow are you feeling about your current activity level? Would you like suggestions for increasing movement or managing exercise with your studies?"
                else:
                    response += "I don't see detailed activity data for the past week, but I'm here to help with your fitness goals."
            else:
                response = (
                    "I'd love to help you with your activity and fitness! While I don't currently have access to your activity data, "
                    "I can still provide guidance. What kind of physical activity are you interested in or currently doing?"
                )
        
        # Heart rate related queries
        elif any(keyword in message_lower for keyword in ["heart rate", "heart", "pulse", "cardiovascular"]):
            if health_data_available and health_context.get("heart_rate_data"):
                hr_data = health_context["heart_rate_data"]
                last_week_hr = hr_data.get("last_7_days", [])
                avg_resting_hr = hr_data.get("avg_resting_hr", 0)
                
                response = "Here's your heart rate data from last week! ❤️\n\n"
                
                if last_week_hr:
                    response += "📊 **Your Heart Rate (Last 7 Days):**\n"
                    for day_data in last_week_hr[:7]:
                        date = day_data.get('date', 'Unknown')
                        resting = day_data.get('resting_hr', 0)
                        avg_hr = day_data.get('avg_heart_rate', 0)
                        max_hr = day_data.get('max_hr', 0)
                        response += f"• {date}: Resting {resting} bpm"
                        if max_hr > 0:
                            response += f", Max {max_hr} bpm"
                        response += "\n"
                    
                    response += f"\n📈 **Weekly Average Resting HR**: {avg_resting_hr:.0f} bpm\n"
                    
                    # Provide analysis
                    if 60 <= avg_resting_hr <= 80:
                        response += "\n✅ Your resting heart rate is in a healthy range!"
                    elif avg_resting_hr < 60:
                        response += "\n🏃‍♂️ Your resting heart rate suggests good cardiovascular fitness!"
                    elif avg_resting_hr > 80:
                        response += "\n💡 Your resting heart rate is a bit elevated. This could be due to stress, caffeine, or need for more cardiovascular exercise."
                    
                    response += "\n\nHow are you feeling physically? Any concerns about your heart rate or cardiovascular health?"
                else:
                    response += "I don't see detailed heart rate data for the past week, but I'm here to help with any cardiovascular concerns."
            else:
                response = (
                    "I'd be happy to help with heart rate and cardiovascular health questions! "
                    "While I don't currently have access to your heart rate data, "
                    "I can provide general guidance about heart health and stress management."
                )
        
        # General health data query
        elif any(keyword in message_lower for keyword in ["health data", "my data", "health information", "health stats"]):
            if health_data_available:
                overall_score = health_context.get("health_assessment", {}).get("overall_score", 0)
                response = f"📋 **Your Health Overview:**\n\n"
                response += f"Overall Health Score: {overall_score:.0f}/100\n\n"
                
                if health_context.get("sleep_data", {}).get("avg_duration", 0) > 0:
                    response += f"😴 Sleep: {health_context['sleep_data']['avg_duration']:.1f} hours avg\n"
                if health_context.get("activity_data", {}).get("avg_steps", 0) > 0:
                    response += f"🏃‍♂️ Activity: {health_context['activity_data']['avg_steps']:,.0f} steps/day avg\n"
                if health_context.get("heart_rate_data", {}).get("avg_resting_hr", 0) > 0:
                    response += f"❤️ Resting HR: {health_context['heart_rate_data']['avg_resting_hr']:.0f} bpm avg\n"
                
                response += "\nWhat specific aspect of your health would you like to explore or improve?"
            else:
                response = (
                    "I'm ready to help you with your health and wellbeing! While I'm working on accessing your health data, "
                    "I can still provide support, guidance, and answer questions about sleep, exercise, stress management, and mental health."
                )
        
        # Default supportive response
        else:
            base_response = (
                "Thanks for reaching out to me. I'm here to support your wellbeing and mental health. "
                "How are you feeling today?"
            )
            
            # Add health insights if available
            if health_data_available:
                overall_score = health_context.get("health_assessment", {}).get("overall_score", 0)
                if overall_score > 0:
                    base_response += f"\n\nI can see your health data shows an overall wellness score of {overall_score:.0f}/100. Would you like to discuss any specific health patterns or concerns?"
            
            response = base_response
        
        return response
    
    def _generate_crisis_actions(self, assessment) -> List[Dict[str, Any]]:
        """Generate crisis-specific actions"""
        return [
            {
                "type": "emergency_alert",
                "priority": "immediate",
                "recipients": ["counselor", "emergency_contact"],
                "message": f"Crisis situation detected for user {assessment.user_id}"
            },
            {
                "type": "resource_display",
                "resource_type": "crisis_hotline",
                "display_immediately": True
            },
            {
                "type": "follow_up_schedule",
                "timeline": "within_1_hour",
                "priority": "urgent"
            }
        ]
    
    def _generate_medium_risk_actions(self, assessment) -> List[Dict[str, Any]]:
        """Generate medium risk actions"""
        actions = [
            {
                "type": "counselor_notification",
                "priority": "elevated",
                "timeline": "within_24_hours",
                "scenario": assessment.scenario_match.name if assessment.scenario_match else "General"
            }
        ]
        
        if assessment.scenario_match and "Stress" in assessment.scenario_match.name:
            actions.append({
                "type": "resource_offer",
                "resource_type": "stress_management_tools",
                "immediate": True
            })
        elif assessment.scenario_match and "Isolation" in assessment.scenario_match.name:
            actions.append({
                "type": "resource_offer", 
                "resource_type": "peer_support_hub",
                "immediate": True
            })
        
        return actions
    
    def _generate_recovery_actions(self) -> List[Dict[str, Any]]:
        """Generate recovery support actions"""
        return [
            {
                "type": "positive_reinforcement",
                "content_type": "motivational_message",
                "delivery": "immediate"
            },
            {
                "type": "resource_share",
                "resource_type": "wellness_content",
                "theme": "maintaining_progress"
            }
        ]
    
    def _generate_standard_actions(self) -> List[Dict[str, Any]]:
        """Generate standard support actions"""
        return [
            {
                "type": "wellness_check",
                "frequency": "daily",
                "method": "gentle_prompt"
            },
            {
                "type": "resource_availability",
                "resources": ["self_help_tools", "educational_content"],
                "access": "on_demand"
            }
        ]
    
    def _convert_to_recommendations(self, action_list: List[str]) -> List[Dict[str, Any]]:
        """Convert incident evaluator actions to recommendation format"""
        recommendations = []
        
        for action in action_list:
            if "breathing" in action.lower() or "relaxation" in action.lower():
                recommendations.append({
                    "type": "coping_strategy",
                    "title": "Breathing & Relaxation",
                    "description": "Try deep breathing exercises to help manage immediate stress"
                })
            elif "counselor" in action.lower() or "booking" in action.lower():
                recommendations.append({
                    "type": "professional_support",
                    "title": "Professional Support",
                    "description": "Consider booking a session with a counselor for personalized support"
                })
            elif "sleep" in action.lower():
                recommendations.append({
                    "type": "health_improvement",
                    "title": "Sleep Hygiene",
                    "description": "Focus on improving your sleep patterns for better overall wellbeing"
                })
            elif "exercise" in action.lower() or "activity" in action.lower():
                recommendations.append({
                    "type": "lifestyle_change",
                    "title": "Physical Activity",
                    "description": "Gentle exercise and movement can help improve mood and energy"
                })
        
        return recommendations
    
    async def _store_conversation_with_assessment(self, message: str, user_id: str, assessment, session_id: str = None):
        """Store conversation with incident assessment data"""
        try:
            if vector_db_service and vector_db_service.index and assessment:
                conversation_id = f"conv_{user_id}_{datetime.now().timestamp()}"
                
                # Flatten the assessment object to simple metadata
                metadata = {
                    "user_id": user_id,
                    "session_id": session_id or "unknown",
                    "type": "conversation",
                    "risk_level": assessment.risk_level.value if assessment.risk_level else "unknown",
                    "confidence": float(assessment.confidence_score) if assessment.confidence_score else 0.0,
                    "escalation_required": bool(assessment.escalation_required) if assessment.escalation_required else False,
                    "timestamp": datetime.now().isoformat(),
                    "scenario_name": assessment.scenario_match.name if assessment.scenario_match else "none",
                    "message_preview": message[:200]  # Store first 200 chars
                }
                
                # Use the vector database service to store
                success = vector_db_service.store_conversation(conversation_id, message, metadata)
                if success:
                    print(f"✅ Stored conversation {conversation_id}")
                
        except Exception as e:
            self.logger.error(f"Error storing conversation with assessment: {e}")
            print(f"❌ Conversation storage error: {e}")

    def _calculate_severity(self, category: str, words: List[str]) -> str:
        """Calculate severity based on trigger category and words"""
        severity_map = {
            "self_harm": "critical",
            "crisis": "critical",
            "bullying": "high",
            "depression": "medium",
            "anxiety": "medium",
            "stress": "low"
        }
        return severity_map.get(category, "low")
    
    async def _store_conversation(self, message: str, user_id: str, analysis: Dict, session_id: str = None):
        """Store conversation in vector database"""
        try:
            if self.vector_db:
                conversation_id = f"conv_{user_id}_{datetime.now().timestamp()}"
                metadata = {
                    "user_id": user_id,
                    "session_id": session_id,
                    "analysis": analysis,
                    "timestamp": datetime.now().isoformat()
                }
                await self.vector_db.store_conversation(conversation_id, message, metadata)
        except Exception as e:
            self.logger.error(f"Error storing conversation: {e}")
    
    async def _update_user_context(self, user_id: str, message_analysis: Dict, health_context: Dict):
        """Update user context for future interactions"""
        try:
            if user_id not in self.user_context:
                self.user_context[user_id] = {
                    "first_interaction": datetime.now().isoformat(),
                    "conversation_count": 0,
                    "concern_level": "low",
                    "topics_discussed": []
                }
            
            context = self.user_context[user_id]
            context["last_interaction"] = datetime.now().isoformat()
            context["conversation_count"] += 1
            context["latest_analysis"] = message_analysis
            context["latest_health"] = health_context
            
            # Update concern level
            if message_analysis["severity_level"] in ["high", "critical"]:
                context["concern_level"] = message_analysis["severity_level"]
            
        except Exception as e:
            self.logger.error(f"Error updating user context: {e}")
    
    def _generate_error_response(self, error_message: str) -> Dict[str, Any]:
        """Generate error response for ADK"""
        return {
            "type": "agent_response",
            "agent_id": "guardian_angel",
            "timestamp": datetime.now().isoformat(),
            "response": {
                "text": "I'm experiencing a technical issue right now, but I'm still here to help. Please try again in a moment.",
                "actions": [],
                "recommendations": []
            },
            "error": error_message,
            "metadata": {
                "requires_followup": True,
                "intervention_level": "low",
                "confidence_score": 0.0
            }
        }
    
    def get_adk_agent_config(self) -> Dict[str, Any]:
        """Get Google ADK agent configuration"""
        return {
            "agent_config": self.agent_config,
            "endpoints": {
                "chat": "/api/adk/chat",
                "health_analysis": "/api/adk/health-analysis", 
                "conversation_patterns": "/api/adk/conversation-patterns",
                "user_context": "/api/adk/user-context"
            },
            "capabilities": {
                "vector_memory": bool(self.vector_db),
                "health_analysis": bool(self.enhanced_agent),
                "crisis_detection": True,
                "pattern_analysis": True,
                "real_time_monitoring": True
            }
        }

    def get_agent_status(self):
        """Get current agent status and health"""
        try:
            return {
                "status": "active",
                "model": "gemini-1.5-flash",
                "incident_evaluator": "enabled",
                "vector_database": "connected" if self.vector_db else "disconnected",
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }

# Singleton instance for ADK integration
adk_guardian_agent = GoogleADKGuardianAgent()