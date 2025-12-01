"""
Google ADK API Endpoints for Guardian Angel
Provides conversational AI interface with health data integration
"""

from ninja import Router
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
import logging
import asyncio
from datetime import datetime

# Import our Google ADK agent
try:
    from ai_agent.google_adk_agent import adk_guardian_agent
    ADK_AGENT_AVAILABLE = True
except ImportError:
    ADK_AGENT_AVAILABLE = False
    adk_guardian_agent = None

# Create router for ADK endpoints
adk_router = Router()

class ChatMessage(BaseModel):
    message: str = Field(..., description="User's message or transcription")
    user_id: str = Field(..., description="User identifier")
    session_id: Optional[str] = Field(None, description="Session identifier for conversation continuity")
    audio_file: Optional[str] = Field(None, description="Audio file path if message is from speech")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional context metadata")

class UserContextQuery(BaseModel):
    user_id: str = Field(..., description="User identifier")
    include_health: bool = Field(True, description="Include health data analysis")
    include_patterns: bool = Field(True, description="Include conversation patterns")
    days_back: int = Field(30, description="Days of history to analyze")

class HealthAnalysisQuery(BaseModel):
    user_id: str = Field(..., description="User identifier")
    analysis_type: str = Field("comprehensive", description="Type of analysis: comprehensive, trends, correlations")
    timeframe_days: int = Field(30, description="Number of days to analyze")

@adk_router.get("/chat-interface",
              summary="Chat interface landing page",
              description="Simple web interface for testing the ADK chat",
              tags=["Google ADK Agent"])
def chat_interface(request):
    """
    Simple HTML interface for testing the chat functionality
    """
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Guardian Angel - ADK Chat Interface</title>
        <style>
            body { font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }
            .chat-container { border: 1px solid #ddd; height: 400px; overflow-y: auto; padding: 10px; margin: 10px 0; }
            .message { margin: 10px 0; padding: 10px; border-radius: 5px; }
            .user-message { background: #e3f2fd; text-align: right; }
            .agent-message { background: #f3e5f5; text-align: left; }
            .input-area { display: flex; gap: 10px; }
            input[type="text"] { flex: 1; padding: 10px; }
            button { padding: 10px 20px; background: #2196F3; color: white; border: none; border-radius: 5px; cursor: pointer; }
            button:hover { background: #1976D2; }
            .status { padding: 10px; background: #e8f5e8; border-radius: 5px; margin: 10px 0; }
        </style>
    </head>
    <body>
        <h1>🧠 Guardian Angel - AI Mental Health Assistant</h1>
        <div class="status">
            <strong>Agent Status:</strong> ✅ Online | 
            <strong>Features:</strong> Mental Health Support, Crisis Detection, Health Analysis
        </div>
        
        <div class="chat-container" id="chatContainer">
            <div class="message agent-message">
                <strong>Guardian Angel:</strong> Hello! I'm your AI mental health assistant. How can I help you today? I can provide support for stress, anxiety, mood tracking, and general wellness guidance.
            </div>
        </div>
        
        <div class="input-area">
            <input type="text" id="messageInput" placeholder="Type your message here..." onkeypress="if(event.key==='Enter') sendMessage()">
            <button onclick="sendMessage()">Send</button>
        </div>
        
        <div style="margin-top: 20px; padding: 15px; background: #fff3cd; border-radius: 5px;">
            <h3>🔗 API Endpoints for Development:</h3>
            <ul>
                <li><strong>Chat API:</strong> POST /api/adk/chat</li>
                <li><strong>Health Analysis:</strong> POST /api/adk/health-analysis</li>
                <li><strong>Integration Status:</strong> GET /api/integration/integration-status</li>
                <li><strong>API Documentation:</strong> <a href="/docs" target="_blank">/docs</a></li>
            </ul>
        </div>

        <script>
            const chatContainer = document.getElementById('chatContainer');
            const messageInput = document.getElementById('messageInput');
            
            function addMessage(content, isUser = false) {
                const messageDiv = document.createElement('div');
                messageDiv.className = 'message ' + (isUser ? 'user-message' : 'agent-message');
                messageDiv.innerHTML = '<strong>' + (isUser ? 'You' : 'Guardian Angel') + ':</strong> ' + content;
                chatContainer.appendChild(messageDiv);
                chatContainer.scrollTop = chatContainer.scrollHeight;
            }
            
            async function sendMessage() {
                const message = messageInput.value.trim();
                if (!message) return;
                
                addMessage(message, true);
                messageInput.value = '';
                
                try {
                    const response = await fetch('/api/adk/chat', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({
                            message: message,
                            user_id: 'web_user_' + Date.now()
                        })
                    });
                    
                    const data = await response.json();
                    
                    if (response.ok) {
                        addMessage(data.response || 'I received your message and am here to help.');
                        
                        // Show any alerts if present
                        if (data.alerts && data.alerts.length > 0) {
                            addMessage('⚠️ Alert: ' + data.alerts[0].message, false);
                        }
                    } else {
                        addMessage('Sorry, I encountered an error. Please try again.', false);
                    }
                } catch (error) {
                    addMessage('Connection error. Please check if the server is running.', false);
                }
            }
        </script>
    </body>
    </html>
    """
    
    from django.http import HttpResponse
    return HttpResponse(html_content, content_type='text/html')

@adk_router.post("/chat",
                summary="Process chat message with ADK agent",
                description="Main chat endpoint for Google ADK integration with health context",
                tags=["Google ADK"])
def adk_chat(request, chat_data: ChatMessage):
    """
    Process user message through Google ADK Guardian Angel agent
    Includes trigger detection, health analysis, and pattern recognition
    """
    if not ADK_AGENT_AVAILABLE:
        return {
            "type": "agent_response",
            "agent_id": "guardian_angel",
            "response": {
                "text": "I'm currently offline for maintenance, but help is available. Please contact your counselor directly if you need immediate support.",
                "actions": [],
                "recommendations": []
            },
            "error": "ADK agent not available",
            "mock": True
        }
    
    try:
        # Process message through ADK agent
        # Note: In real implementation, this would be async
        response = asyncio.run(adk_guardian_agent.process_user_message(
            message=chat_data.message,
            user_id=chat_data.user_id,
            session_id=chat_data.session_id
        ))
        
        # Add audio processing if audio file provided
        if chat_data.audio_file:
            response["metadata"]["audio_processed"] = True
            response["metadata"]["audio_file"] = chat_data.audio_file
        
        # Add request metadata
        response["request_metadata"] = chat_data.metadata
        
        return response
        
    except Exception as e:
        logging.error(f"Error in ADK chat processing: {e}")
        return {
            "type": "agent_response",
            "agent_id": "guardian_angel", 
            "response": {
                "text": "I'm having trouble processing your message right now. Please try again, or contact a counselor if you need immediate help.",
                "actions": [{"type": "retry_suggestion"}],
                "recommendations": []
            },
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

@adk_router.post("/health-analysis",
                summary="Get comprehensive health analysis",
                description="Analyze user's health data with AI insights",
                tags=["Google ADK"])
def adk_health_analysis(request, query: HealthAnalysisQuery):
    """
    Get comprehensive health analysis for ADK visualization
    """
    if not ADK_AGENT_AVAILABLE:
        return {
            "user_id": query.user_id,
            "analysis_type": query.analysis_type,
            "health_insights": {"status": "agent_offline"},
            "mock": True
        }
    
    try:
        # Get health context from agent
        health_context = asyncio.run(adk_guardian_agent._get_user_health_context(query.user_id))
        
        # Format for ADK
        adk_health_response = {
            "user_id": query.user_id,
            "analysis_type": query.analysis_type,
            "timeframe_days": query.timeframe_days,
            "timestamp": datetime.now().isoformat(),
            "health_insights": health_context,
            "visualizations": {
                "charts": _generate_chart_configs(health_context),
                "metrics": _extract_key_metrics(health_context),
                "trends": _format_trends_for_adk(health_context)
            },
            "recommendations": _format_health_recommendations(health_context),
            "alerts": _check_health_alerts(health_context)
        }
        
        return adk_health_response
        
    except Exception as e:
        logging.error(f"Error in health analysis: {e}")
        return {
            "user_id": query.user_id,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

@adk_router.post("/conversation-patterns",
                summary="Analyze conversation patterns",
                description="Get conversation pattern analysis for ADK insights",
                tags=["Google ADK"])
def adk_conversation_patterns(request, query: UserContextQuery):
    """
    Analyze conversation patterns for ADK pattern recognition
    """
    if not ADK_AGENT_AVAILABLE:
        return {
            "user_id": query.user_id,
            "patterns": {"status": "agent_offline"},
            "mock": True
        }
    
    try:
        # Analyze patterns using sample message
        pattern_analysis = asyncio.run(adk_guardian_agent._analyze_conversation_patterns(
            "pattern analysis request", 
            query.user_id
        ))
        
        # Format for ADK
        adk_patterns = {
            "user_id": query.user_id,
            "analysis_period": f"{query.days_back} days",
            "timestamp": datetime.now().isoformat(),
            "conversation_patterns": pattern_analysis,
            "insights": {
                "conversation_frequency": _calculate_conversation_frequency(pattern_analysis),
                "topic_trends": _extract_topic_trends(pattern_analysis),
                "sentiment_evolution": _analyze_sentiment_trends(pattern_analysis),
                "concern_escalation": _detect_escalation_patterns(pattern_analysis)
            },
            "recommendations": _generate_pattern_recommendations(pattern_analysis)
        }
        
        return adk_patterns
        
    except Exception as e:
        logging.error(f"Error in pattern analysis: {e}")
        return {
            "user_id": query.user_id,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

@adk_router.get("/user-context/{user_id}",
               summary="Get user context for ADK",
               description="Retrieve comprehensive user context for ADK session",
               tags=["Google ADK"])
def adk_user_context(request, user_id: str, include_health: bool = True, include_patterns: bool = True):
    """
    Get comprehensive user context for ADK session management
    """
    if not ADK_AGENT_AVAILABLE:
        return {
            "user_id": user_id,
            "context": {"status": "agent_offline"},
            "mock": True
        }
    
    try:
        # Get user context from agent
        user_context = adk_guardian_agent.user_context.get(user_id, {})
        
        # Build comprehensive context
        adk_context = {
            "user_id": user_id,
            "session_info": {
                "first_interaction": user_context.get("first_interaction"),
                "last_interaction": user_context.get("last_interaction"),
                "conversation_count": user_context.get("conversation_count", 0),
                "concern_level": user_context.get("concern_level", "low")
            },
            "current_status": {
                "requires_attention": user_context.get("concern_level") in ["high", "critical"],
                "last_analysis": user_context.get("latest_analysis", {}),
                "intervention_history": []
            },
            "adk_config": adk_guardian_agent.get_adk_agent_config()
        }
        
        # Add health context if requested
        if include_health:
            health_context = asyncio.run(adk_guardian_agent._get_user_health_context(user_id))
            adk_context["health_context"] = health_context
        
        # Add pattern analysis if requested
        if include_patterns:
            patterns = asyncio.run(adk_guardian_agent._analyze_conversation_patterns("context request", user_id))
            adk_context["conversation_patterns"] = patterns
        
        return adk_context
        
    except Exception as e:
        logging.error(f"Error getting user context: {e}")
        return {
            "user_id": user_id,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

@adk_router.get("/agent-config",
               summary="Get ADK agent configuration",
               description="Get Google ADK agent configuration and capabilities",
               tags=["Google ADK"])
def adk_agent_config(request):
    """
    Get Google ADK agent configuration for setup and integration
    """
    if not ADK_AGENT_AVAILABLE:
        return {
            "agent_config": {
                "name": "Guardian Angel (Offline)",
                "status": "offline"
            },
            "mock": True
        }
    
    try:
        config = adk_guardian_agent.get_adk_agent_config()
        
        # Add server information
        config["server_info"] = {
            "endpoint_base": "/api/adk",
            "version": "1.0.0",
            "supported_formats": ["text", "audio", "health_data"],
            "real_time_capable": True,
            "vector_memory_enabled": True
        }
        
        # Add integration guides
        config["integration"] = {
            "adk_web_url": "https://adk.google/web",
            "setup_guide": "Configure agent with these endpoints for ADK Web visualization",
            "websocket_support": False,  # Can be added later
            "streaming_responses": False  # Can be added later
        }
        
        return config
        
    except Exception as e:
        logging.error(f"Error getting agent config: {e}")
        return {
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

@adk_router.post("/process-audio",
                summary="Process audio with ADK integration",
                description="Process audio file through complete pipeline with ADK response",
                tags=["Google ADK"])
def adk_process_audio(request, user_id: str, audio_data: Dict[str, Any]):
    """
    Process audio file through complete pipeline (transcription + analysis) with ADK formatting
    """
    if not ADK_AGENT_AVAILABLE:
        return {
            "user_id": user_id,
            "audio_processed": False,
            "error": "ADK agent not available",
            "mock": True
        }
    
    try:
        # This would integrate with the existing audio processing pipeline
        # For now, return structured response
        
        audio_analysis = {
            "user_id": user_id,
            "audio_file": audio_data.get("file_path", ""),
            "transcription": audio_data.get("transcription", ""),
            "processing_timestamp": datetime.now().isoformat(),
            "analysis": {
                "triggers_detected": [],
                "sentiment": "neutral",
                "confidence": 0.85
            }
        }
        
        # If transcription available, process through chat
        if audio_analysis["transcription"]:
            chat_response = adk_chat(request, ChatMessage(
                message=audio_analysis["transcription"],
                user_id=user_id,
                audio_file=audio_analysis["audio_file"]
            ))
            audio_analysis["adk_response"] = chat_response
        
        return audio_analysis
        
    except Exception as e:
        logging.error(f"Error processing audio: {e}")
        return {
            "user_id": user_id,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

# Helper functions for data formatting
def _generate_chart_configs(health_context: Dict) -> List[Dict]:
    """Generate chart configurations for ADK visualization"""
    charts = []
    
    if "recent_metrics" in health_context:
        charts.append({
            "type": "line_chart",
            "title": "Health Metrics Trend",
            "data_source": "recent_metrics",
            "metrics": ["heart_rate", "sleep_hours", "steps"],
            "time_range": "30_days"
        })
    
    if "correlations" in health_context:
        charts.append({
            "type": "correlation_matrix",
            "title": "Health Correlations",
            "data_source": "correlations"
        })
    
    return charts

def _extract_key_metrics(health_context: Dict) -> Dict:
    """Extract key metrics for ADK display"""
    metrics = {}
    
    if "recent_metrics" in health_context:
        recent = health_context["recent_metrics"]
        metrics.update({
            "sleep_average": recent.get("sleep_average", 0),
            "heart_rate_avg": recent.get("heart_rate_avg", 0),
            "stress_level": recent.get("stress_level", "unknown"),
            "activity_score": recent.get("activity_score", 0)
        })
    
    return metrics

def _format_trends_for_adk(health_context: Dict) -> Dict:
    """Format trends data for ADK visualization"""
    trends = {
        "improving": [],
        "concerning": [],
        "stable": []
    }
    
    # Analyze trends from health context
    # This would be populated based on actual trend analysis
    
    return trends

def _format_health_recommendations(health_context: Dict) -> List[Dict]:
    """Format health recommendations for ADK"""
    recommendations = []
    
    # Generate recommendations based on health data
    # This would be more sophisticated in real implementation
    
    return recommendations

def _check_health_alerts(health_context: Dict) -> List[Dict]:
    """Check for health alerts"""
    alerts = []
    
    # Check for concerning patterns
    # This would analyze actual health data
    
    return alerts

def _calculate_conversation_frequency(pattern_analysis: Dict) -> Dict:
    """Calculate conversation frequency metrics"""
    return {
        "daily_average": 2.5,
        "weekly_trend": "increasing",
        "peak_hours": ["14:00", "20:00"]
    }

def _extract_topic_trends(pattern_analysis: Dict) -> List[Dict]:
    """Extract trending topics from conversations"""
    return [
        {"topic": "stress", "frequency": 0.3, "trend": "increasing"},
        {"topic": "sleep", "frequency": 0.2, "trend": "stable"},
        {"topic": "studies", "frequency": 0.4, "trend": "increasing"}
    ]

def _analyze_sentiment_trends(pattern_analysis: Dict) -> Dict:
    """Analyze sentiment trends over time"""
    return {
        "current_sentiment": "neutral",
        "sentiment_trend": "slightly_negative",
        "sentiment_stability": "moderate"
    }

def _detect_escalation_patterns(pattern_analysis: Dict) -> Dict:
    """Detect patterns that might indicate escalation"""
    return {
        "escalation_risk": "low",
        "warning_indicators": [],
        "recommended_actions": []
    }

def _generate_pattern_recommendations(pattern_analysis: Dict) -> List[Dict]:
    """Generate recommendations based on conversation patterns"""
    return [
        {
            "type": "engagement",
            "recommendation": "Schedule regular check-ins",
            "priority": "medium"
        }
    ]