"""
Pinecone Vector Database API Endpoints for Guardian Angel
"""

from ninja import Router
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
import logging
from datetime import datetime

# Import our vector database service
try:
    from ai_agent.vector_database_service_simple import vector_db_service
    VECTOR_DB_AVAILABLE = True
except ImportError:
    VECTOR_DB_AVAILABLE = False
    vector_db_service = None

# Create router for vector database endpoints
vector_router = Router()

class HealthDataInput(BaseModel):
    user_id: str = Field(..., description="User identifier")
    health_data: Dict[str, Any] = Field(..., description="Health metrics and data")
    timestamp: Optional[str] = Field(None, description="ISO timestamp when data was recorded")

class ConversationInput(BaseModel):
    conversation_id: str = Field(..., description="Unique conversation identifier")
    text: str = Field(..., description="Conversation text or transcription")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")

class SearchQuery(BaseModel):
    query_text: str = Field(..., description="Text to search for")
    filter_type: Optional[str] = Field(None, description="Filter by data type (health_data or conversation)")
    top_k: int = Field(5, description="Number of results to return")

class TrendAnalysisQuery(BaseModel):
    user_id: str = Field(..., description="User identifier")
    days: int = Field(30, description="Number of days to analyze")

@vector_router.post("/store/health", 
                   summary="Store health data in vector database",
                   tags=["Vector Database"])
def store_health_data(request, data: HealthDataInput):
    """
    Store health data in Pinecone vector database for pattern analysis
    """
    if not VECTOR_DB_AVAILABLE:
        return {
            "success": False,
            "message": "Vector database service not available",
            "mock": True
        }
    
    try:
        # Parse timestamp if provided
        timestamp = None
        if data.timestamp:
            timestamp = datetime.fromisoformat(data.timestamp.replace('Z', '+00:00'))
        
        success = vector_db_service.store_health_data(
            user_id=data.user_id,
            health_data=data.health_data,
            timestamp=timestamp
        )
        
        return {
            "success": success,
            "message": "Health data stored successfully" if success else "Failed to store health data",
            "user_id": data.user_id,
            "timestamp": data.timestamp or datetime.now().isoformat()
        }
        
    except Exception as e:
        logging.error(f"Error storing health data: {e}")
        return {
            "success": False,
            "message": f"Error storing health data: {str(e)}"
        }

@vector_router.post("/store/conversation",
                   summary="Store conversation in vector database", 
                   tags=["Vector Database"])
def store_conversation(request, data: ConversationInput):
    """
    Store conversation or transcription in vector database for pattern analysis
    """
    if not VECTOR_DB_AVAILABLE:
        return {
            "success": False,
            "message": "Vector database service not available", 
            "mock": True
        }
    
    try:
        success = vector_db_service.store_conversation(
            conversation_id=data.conversation_id,
            text=data.text,
            metadata=data.metadata
        )
        
        return {
            "success": success,
            "message": "Conversation stored successfully" if success else "Failed to store conversation",
            "conversation_id": data.conversation_id,
            "text_length": len(data.text)
        }
        
    except Exception as e:
        logging.error(f"Error storing conversation: {e}")
        return {
            "success": False,
            "message": f"Error storing conversation: {str(e)}"
        }

@vector_router.post("/search/patterns",
                   summary="Search for similar patterns",
                   tags=["Vector Database"])
def search_patterns(request, query: SearchQuery):
    """
    Search for similar patterns in stored health data and conversations
    """
    if not VECTOR_DB_AVAILABLE:
        return {
            "results": [],
            "message": "Vector database service not available",
            "mock": True
        }
    
    try:
        results = vector_db_service.search_similar_patterns(
            query_text=query.query_text,
            filter_type=query.filter_type,
            top_k=query.top_k
        )
        
        return {
            "results": results,
            "query": query.query_text,
            "filter_type": query.filter_type,
            "count": len(results)
        }
        
    except Exception as e:
        logging.error(f"Error searching patterns: {e}")
        return {
            "results": [],
            "message": f"Error searching patterns: {str(e)}"
        }

@vector_router.post("/analyze/health-trends",
                   summary="Analyze health trends for user",
                   tags=["Vector Database"])
def analyze_health_trends(request, query: TrendAnalysisQuery):
    """
    Analyze health trends and patterns for a specific user
    """
    if not VECTOR_DB_AVAILABLE:
        return {
            "analysis": {"error": "Vector database service not available"},
            "mock": True
        }
    
    try:
        analysis = vector_db_service.analyze_health_trends(
            user_id=query.user_id,
            days=query.days
        )
        
        return {
            "analysis": analysis,
            "user_id": query.user_id,
            "period_days": query.days
        }
        
    except Exception as e:
        logging.error(f"Error analyzing health trends: {e}")
        return {
            "analysis": {"error": f"Error analyzing health trends: {str(e)}"}
        }

@vector_router.get("/status",
                  summary="Check vector database status",
                  tags=["Vector Database"])
def vector_db_status(request):
    """
    Check the status of the vector database connection and services
    """
    status = {
        "vector_db_available": VECTOR_DB_AVAILABLE,
        "pinecone_connected": False,
        "embedding_model_loaded": False,
        "indexes_available": []
    }
    
    if VECTOR_DB_AVAILABLE and vector_db_service:
        try:
            # Check if Pinecone is connected
            if hasattr(vector_db_service.pinecone_handler, 'index') and vector_db_service.pinecone_handler.index:
                status["pinecone_connected"] = True
            
            # Check if embedding model is loaded
            if hasattr(vector_db_service, 'embedding_model') and vector_db_service.embedding_model:
                status["embedding_model_loaded"] = True
                
        except Exception as e:
            status["error"] = str(e)
    
    return status

@vector_router.get("/demo/sample-data",
                  summary="Generate sample data for demo",
                  tags=["Vector Database"])
def generate_sample_data(request):
    """
    Generate and store sample health data and conversations for demonstration
    """
    if not VECTOR_DB_AVAILABLE:
        return {
            "message": "Vector database service not available",
            "mock": True
        }
    
    try:
        # Sample health data
        sample_health_data = [
            {
                "user_id": "demo_user_1",
                "health_data": {
                    "heart_rate": 72,
                    "steps": 8500,
                    "sleep_hours": 7.5,
                    "stress_level": "low"
                }
            },
            {
                "user_id": "demo_user_1", 
                "health_data": {
                    "heart_rate": 85,
                    "steps": 12000,
                    "sleep_hours": 6.0,
                    "stress_level": "medium"
                }
            }
        ]
        
        # Sample conversations
        sample_conversations = [
            {
                "conversation_id": "demo_conv_1",
                "text": "I've been feeling really stressed about my upcoming exams",
                "metadata": {"user_id": "demo_user_1", "detected_emotion": "stress"}
            },
            {
                "conversation_id": "demo_conv_2", 
                "text": "My sleep schedule has been terrible lately",
                "metadata": {"user_id": "demo_user_1", "detected_emotion": "concern"}
            }
        ]
        
        stored_health = 0
        stored_conversations = 0
        
        # Store sample health data
        for health_item in sample_health_data:
            if vector_db_service.store_health_data(
                user_id=health_item["user_id"],
                health_data=health_item["health_data"]
            ):
                stored_health += 1
        
        # Store sample conversations
        for conv_item in sample_conversations:
            if vector_db_service.store_conversation(
                conversation_id=conv_item["conversation_id"],
                text=conv_item["text"],
                metadata=conv_item["metadata"]
            ):
                stored_conversations += 1
        
        return {
            "message": "Sample data generated successfully",
            "stored_health_records": stored_health,
            "stored_conversations": stored_conversations,
            "total_samples": len(sample_health_data) + len(sample_conversations)
        }
        
    except Exception as e:
        logging.error(f"Error generating sample data: {e}")
        return {
            "message": f"Error generating sample data: {str(e)}"
        }