"""
Guardian Angel Agent - ADK Web Compatible
"""

import json
from typing import Dict, Any, List
import asyncio

# Import our Guardian Angel components
try:
    from ai_agent.google_adk_agent import adk_guardian_agent
    AGENT_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Guardian Angel agent import failed: {e}")
    AGENT_AVAILABLE = False

class GuardianAngel:
    """Guardian Angel agent for ADK Web interface"""
    
    def __init__(self):
        self.name = "Guardian Angel"
        self.description = "Mental Health and Psychological Support System for Students"
        self.version = "1.0.0"
        
    async def chat(self, message: str, context: Dict[str, Any] = None) -> str:
        """Main chat method for ADK Web"""
        try:
            user_id = context.get("user_id", "adk_user") if context else "adk_user"
            
            if not AGENT_AVAILABLE:
                return "Hello! I'm Guardian Angel. I'm here to support your mental health and wellbeing. However, I'm currently in limited mode. How can I help you today?"
            
            # Get response from our Guardian Angel agent
            response_data = await adk_guardian_agent.chat_with_health_context(message, user_id)
            
            # Extract response text
            if isinstance(response_data, dict):
                response_dict = response_data.get("response", {})
                if isinstance(response_dict, dict):
                    response_text = response_dict.get("text", "I'm here to help you.")
                else:
                    response_text = str(response_dict)
                
                # Add health insights if available
                health_context = response_data.get("context", {}).get("health_insights", {})
                if health_context and "health_assessment" in health_context:
                    score = health_context["health_assessment"].get("overall_score", 0)
                    if score > 0:
                        response_text += f"\n\n💡 *Health Insight: Your current wellness score is {score:.1f}/100. I can provide personalized recommendations based on your health data.*"
                
                # Add recommendations if available
                recommendations = response_dict.get("recommendations", []) if isinstance(response_dict, dict) else []
                if recommendations:
                    response_text += "\n\n📋 **Recommendations:**"
                    for rec in recommendations[:2]:  # Limit to 2 recommendations for chat
                        response_text += f"\n• {rec.get('title', '')}: {rec.get('description', '')}"
                        
            else:
                response_text = "I'm here to support your mental health and wellbeing. How are you feeling today?"
            
            return response_text
            
        except Exception as e:
            return f"I'm experiencing some technical difficulties, but I'm still here to help you. Please try asking your question again. If you're in crisis, please contact emergency services or a trusted adult immediately."
    
    async def health_analysis(self, user_id: str) -> str:
        """Provide health analysis"""
        if not AGENT_AVAILABLE:
            return "Health analysis is not currently available."
        
        try:
            health_context = await adk_guardian_agent._get_user_health_context(user_id)
            
            if health_context and "health_assessment" in health_context:
                assessment = health_context["health_assessment"]
                score = assessment.get("overall_score", 0)
                risk_level = assessment.get("risk_level", "unknown")
                
                analysis = f"**Health Analysis Summary:**\n"
                analysis += f"• Overall Wellness Score: {score:.1f}/100\n"
                analysis += f"• Risk Level: {risk_level.title()}\n"
                
                # Add activity insights
                activity = health_context.get("activity_analysis", {})
                if activity:
                    avg_steps = activity.get("average_daily_steps", 0)
                    analysis += f"• Daily Activity: {avg_steps:.0f} steps average\n"
                
                # Add stress insights
                stress = health_context.get("stress_analysis", {})
                if stress:
                    avg_stress = stress.get("average_stress", 0)
                    analysis += f"• Stress Level: {avg_stress:.1f}/100\n"
                
                return analysis
            else:
                return "I don't have enough health data to provide an analysis yet. Please use the system for a few days or upload your health data."
                
        except Exception as e:
            return f"Unable to provide health analysis at the moment: {str(e)}"

# Create the agent instance for ADK
agent = GuardianAngel()

# Export for ADK discovery
def get_agent():
    return agent

# ADK Web compatible functions
async def generate_response(input_data: Dict[str, Any]) -> Dict[str, Any]:
    """Generate response for ADK Web"""
    message = input_data.get("message", "")
    context = input_data.get("context", {})
    
    response = await agent.chat(message, context)
    
    return {
        "response": response,
        "agent": "Guardian Angel",
        "version": "1.0.0"
    }