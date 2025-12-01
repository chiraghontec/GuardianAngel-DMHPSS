"""
Guardian Angel ADK Flow - Proper Google ADK Integration
"""

from google.adk import flow, prompt
from google.adk.memory import memory_store
import asyncio
from typing import Dict, Any

# Import our Guardian Angel agent
try:
    from ai_agent.google_adk_agent import adk_guardian_agent
    AGENT_AVAILABLE = True
except ImportError:
    AGENT_AVAILABLE = False

# Define the agent flow for ADK Web
@flow(name="guardian_angel_chat")
async def guardian_angel_flow(input_message: str, user_id: str = "adk_user") -> str:
    """
    Main Guardian Angel chat flow for ADK Web interface
    """
    if not AGENT_AVAILABLE:
        return "Guardian Angel agent is not available. Please check the configuration."
    
    try:
        # Use our Guardian Angel agent
        response_data = await adk_guardian_agent.chat_with_health_context(
            input_message, user_id
        )
        
        # Extract the main response text
        if isinstance(response_data, dict):
            response_text = response_data.get("response", {}).get("text", 
                "I'm here to help you with your mental health and wellbeing.")
        else:
            response_text = str(response_data)
        
        # Store conversation in memory for context
        await memory_store.store({
            "user_id": user_id,
            "message": input_message,
            "response": response_text,
            "timestamp": response_data.get("timestamp") if isinstance(response_data, dict) else None
        })
        
        return response_text
        
    except Exception as e:
        return f"I'm experiencing some technical difficulties. Please try again. Error: {str(e)}"

# Define a simple prompt for the agent
@prompt(name="guardian_angel_prompt")
def guardian_angel_prompt(message: str) -> str:
    return f"""
    You are Guardian Angel, a mental health support AI for students. 
    
    User message: {message}
    
    Respond with empathy, support, and helpful guidance. If the user shows signs of crisis 
    or severe distress, prioritize their safety and suggest appropriate resources.
    """

# Health analysis flow
@flow(name="health_analysis")
async def health_analysis_flow(user_id: str) -> str:
    """Health analysis flow for Guardian Angel"""
    if not AGENT_AVAILABLE:
        return "Health analysis not available."
    
    try:
        health_context = await adk_guardian_agent._get_user_health_context(user_id)
        
        if health_context and "health_assessment" in health_context:
            score = health_context["health_assessment"].get("overall_score", 0)
            risk_level = health_context["health_assessment"].get("risk_level", "unknown")
            
            return f"Health Analysis for {user_id}: Overall score: {score:.1f}/100, Risk level: {risk_level}. Based on your recent health data, I can provide personalized recommendations."
        else:
            return f"I don't have enough health data for {user_id} yet. Please upload your health data or use the system for a few days to get personalized insights."
            
    except Exception as e:
        return f"Unable to perform health analysis: {str(e)}"

# Crisis detection flow
@flow(name="crisis_detection")
async def crisis_detection_flow(message: str, user_id: str) -> str:
    """Crisis detection flow"""
    if not AGENT_AVAILABLE:
        return "Crisis detection not available."
    
    try:
        analysis = await adk_guardian_agent._analyze_message(message, user_id)
        
        if analysis.get("requires_intervention"):
            return f"⚠️ I'm concerned about you. {analysis.get('response', 'Please reach out to a counselor or trusted adult.')}"
        else:
            return f"I'm here to listen and support you. {analysis.get('response', 'How can I help you today?')}"
            
    except Exception as e:
        return f"Crisis detection error: {str(e)}"