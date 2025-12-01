"""
Complete Integration API for Guardian Angel
Combines audio processing, health data vectorization, AI agent, and Google ADK
"""

from ninja import Router, File
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
import logging
import asyncio
import os
import tempfile
from datetime import datetime

# Import our components
try:
    from ai_agent.google_adk_agent import adk_guardian_agent
    from ai_agent.csv_health_vectorizer import health_data_vectorizer
    from ai_agent.vector_database_service_simple import vector_db_service
    ADK_INTEGRATION_AVAILABLE = True
except ImportError:
    ADK_INTEGRATION_AVAILABLE = False

# Create router for complete integration
integration_router = Router()

class CompleteAnalysisRequest(BaseModel):
    user_id: str = Field(..., description="User identifier")
    include_health_analysis: bool = Field(True, description="Include health data analysis")
    include_conversation_history: bool = Field(True, description="Include conversation patterns")
    include_audio_processing: bool = Field(True, description="Include audio analysis if available")
    analysis_timeframe_days: int = Field(30, description="Days to analyze")
    generate_recommendations: bool = Field(True, description="Generate personalized recommendations")

class AudioProcessingRequest(BaseModel):
    user_id: str = Field(..., description="User identifier")
    session_id: Optional[str] = Field(None, description="Session identifier")
    auto_respond: bool = Field(True, description="Generate automatic ADK response")
    store_in_vector_db: bool = Field(True, description="Store results in vector database")

class HealthDataUploadRequest(BaseModel):
    user_id: str = Field(..., description="User identifier")
    data_source: str = Field("csv_upload", description="Source of health data")
    auto_vectorize: bool = Field(True, description="Automatically create vector embeddings")
    auto_analyze: bool = Field(True, description="Automatically analyze patterns")

@integration_router.post("/complete-analysis",
                        summary="Complete user analysis with all components",
                        description="Get comprehensive analysis combining health data, conversations, and AI insights",
                        tags=["Complete Integration"])
def complete_user_analysis(request, analysis_request: CompleteAnalysisRequest):
    """
    Perform complete user analysis combining all Guardian Angel components
    """
    if not ADK_INTEGRATION_AVAILABLE:
        return {
            "user_id": analysis_request.user_id,
            "error": "Integration components not available",
            "mock": True
        }
    
    try:
        analysis_results = {
            "user_id": analysis_request.user_id,
            "analysis_timestamp": datetime.now().isoformat(),
            "analysis_scope": {
                "health_analysis": analysis_request.include_health_analysis,
                "conversation_history": analysis_request.include_conversation_history,
                "audio_processing": analysis_request.include_audio_processing,
                "timeframe_days": analysis_request.analysis_timeframe_days
            },
            "results": {}
        }
        
        # Health Data Analysis
        if analysis_request.include_health_analysis:
            try:
                health_analysis = asyncio.run(adk_guardian_agent._get_user_health_context(analysis_request.user_id))
                
                # Get vector database health trends
                if vector_db_service:
                    vector_trends = vector_db_service.analyze_health_trends(
                        analysis_request.user_id, 
                        analysis_request.analysis_timeframe_days
                    )
                    health_analysis["vector_trends"] = vector_trends
                
                analysis_results["results"]["health_analysis"] = health_analysis
                
            except Exception as e:
                analysis_results["results"]["health_analysis"] = {"error": str(e)}
        
        # Conversation Pattern Analysis
        if analysis_request.include_conversation_history:
            try:
                conversation_patterns = asyncio.run(adk_guardian_agent._analyze_conversation_patterns(
                    "comprehensive analysis", 
                    analysis_request.user_id
                ))
                analysis_results["results"]["conversation_patterns"] = conversation_patterns
                
            except Exception as e:
                analysis_results["results"]["conversation_patterns"] = {"error": str(e)}
        
        # User Context and Risk Assessment
        try:
            user_context = adk_guardian_agent.user_context.get(analysis_request.user_id, {})
            
            # Risk assessment based on all available data
            risk_assessment = _calculate_comprehensive_risk_assessment(
                analysis_results["results"].get("health_analysis", {}),
                analysis_results["results"].get("conversation_patterns", {}),
                user_context
            )
            
            analysis_results["results"]["risk_assessment"] = risk_assessment
            analysis_results["results"]["user_context"] = user_context
            
        except Exception as e:
            analysis_results["results"]["risk_assessment"] = {"error": str(e)}
        
        # Generate Comprehensive Recommendations
        if analysis_request.generate_recommendations:
            try:
                recommendations = _generate_comprehensive_recommendations(
                    analysis_results["results"],
                    analysis_request.user_id
                )
                analysis_results["results"]["recommendations"] = recommendations
                
            except Exception as e:
                analysis_results["results"]["recommendations"] = {"error": str(e)}
        
        # ADK Integration Summary
        analysis_results["adk_integration"] = {
            "agent_status": "active",
            "vector_database_connected": bool(vector_db_service),
            "health_data_available": bool(analysis_results["results"].get("health_analysis")),
            "conversation_data_available": bool(analysis_results["results"].get("conversation_patterns")),
            "suitable_for_adk_web": True
        }
        
        return analysis_results
        
    except Exception as e:
        logging.error(f"Error in complete analysis: {e}")
        return {
            "user_id": analysis_request.user_id,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

@integration_router.post("/process-audio-complete",
                        summary="Complete audio processing with ADK integration",
                        description="Process audio through complete pipeline with ADK response and vector storage",
                        tags=["Complete Integration"])
def process_audio_complete(request, audio_request: AudioProcessingRequest, audio_file = File(...)):
    """
    Process audio file through complete Guardian Angel pipeline
    """
    if not ADK_INTEGRATION_AVAILABLE:
        return {
            "user_id": audio_request.user_id,
            "error": "Audio processing integration not available",
            "mock": True
        }
    
    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as temp_file:
            for chunk in audio_file.chunks():
                temp_file.write(chunk)
            temp_file_path = temp_file.name
        
        processing_results = {
            "user_id": audio_request.user_id,
            "session_id": audio_request.session_id,
            "processing_timestamp": datetime.now().isoformat(),
            "audio_file_info": {
                "filename": audio_file.name,
                "size": audio_file.size,
                "content_type": audio_file.content_type
            },
            "processing_steps": {}
        }
        
        # Step 1: Audio transcription (mock for now - would integrate with actual audio API)
        transcription_result = _process_audio_transcription(temp_file_path)
        processing_results["processing_steps"]["transcription"] = transcription_result
        
        # Step 2: Trigger word analysis
        if transcription_result.get("transcription"):
            trigger_analysis = asyncio.run(adk_guardian_agent._analyze_message(
                transcription_result["transcription"],
                audio_request.user_id
            ))
            processing_results["processing_steps"]["trigger_analysis"] = trigger_analysis
            
            # Step 3: Generate ADK response if requested
            if audio_request.auto_respond:
                adk_response = asyncio.run(adk_guardian_agent.process_user_message(
                    message=transcription_result["transcription"],
                    user_id=audio_request.user_id,
                    session_id=audio_request.session_id
                ))
                processing_results["processing_steps"]["adk_response"] = adk_response
            
            # Step 4: Store in vector database if requested
            if audio_request.store_in_vector_db and vector_db_service:
                conversation_id = f"audio_{audio_request.user_id}_{datetime.now().timestamp()}"
                metadata = {
                    "source": "audio_upload",
                    "session_id": audio_request.session_id,
                    "trigger_analysis": trigger_analysis,
                    "audio_file": audio_file.name
                }
                
                storage_success = vector_db_service.store_conversation(
                    conversation_id,
                    transcription_result["transcription"],
                    metadata
                )
                processing_results["processing_steps"]["vector_storage"] = {
                    "success": storage_success,
                    "conversation_id": conversation_id
                }
        
        # Cleanup temporary file
        os.unlink(temp_file_path)
        
        # Summary
        processing_results["summary"] = {
            "transcription_successful": bool(transcription_result.get("transcription")),
            "triggers_detected": len(processing_results["processing_steps"].get("trigger_analysis", {}).get("triggers_detected", [])),
            "adk_response_generated": bool(processing_results["processing_steps"].get("adk_response")),
            "stored_in_vector_db": processing_results["processing_steps"].get("vector_storage", {}).get("success", False),
            "requires_intervention": processing_results["processing_steps"].get("trigger_analysis", {}).get("requires_intervention", False)
        }
        
        return processing_results
        
    except Exception as e:
        logging.error(f"Error in complete audio processing: {e}")
        return {
            "user_id": audio_request.user_id,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

@integration_router.post("/upload-health-data-complete",
                        summary="Complete health data upload and processing",
                        description="Upload CSV health data and process through complete pipeline",
                        tags=["Complete Integration"])
def upload_health_data_complete(request, upload_request: HealthDataUploadRequest, csv_file = File(...)):
    """
    Upload and process CSV health data through complete Guardian Angel pipeline
    """
    if not ADK_INTEGRATION_AVAILABLE:
        return {
            "user_id": upload_request.user_id,
            "error": "Health data processing integration not available",
            "mock": True
        }
    
    try:
        # Save uploaded CSV file
        upload_dir = "./uploads/health"
        os.makedirs(upload_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        csv_filename = f"health_data_{upload_request.user_id}_{timestamp}.csv"
        csv_file_path = os.path.join(upload_dir, csv_filename)
        
        with open(csv_file_path, 'wb') as f:
            for chunk in csv_file.chunks():
                f.write(chunk)
        
        processing_results = {
            "user_id": upload_request.user_id,
            "processing_timestamp": datetime.now().isoformat(),
            "csv_file_info": {
                "filename": csv_file.name,
                "size": csv_file.size,
                "saved_as": csv_filename
            },
            "processing_steps": {}
        }
        
        # Step 1: CSV Processing and Vectorization
        if upload_request.auto_vectorize:
            vectorization_result = health_data_vectorizer.process_csv_file(
                csv_file_path,
                upload_request.user_id,
                metadata={
                    "upload_timestamp": datetime.now().isoformat(),
                    "source": "web_upload",
                    "original_filename": csv_file.name
                }
            )
            processing_results["processing_steps"]["vectorization"] = vectorization_result
        
        # Step 2: Pattern Analysis
        if upload_request.auto_analyze and vector_db_service:
            health_trends = vector_db_service.analyze_health_trends(
                upload_request.user_id,
                days=90  # Analyze more days for health data
            )
            processing_results["processing_steps"]["pattern_analysis"] = health_trends
        
        # Step 3: Integration with ADK Agent Context
        try:
            # Update user health context in ADK agent
            health_context = asyncio.run(adk_guardian_agent._get_user_health_context(upload_request.user_id))
            processing_results["processing_steps"]["adk_health_context"] = health_context
            
            # Generate health-based insights
            health_insights = _generate_health_upload_insights(
                processing_results["processing_steps"].get("vectorization", {}),
                health_context
            )
            processing_results["processing_steps"]["health_insights"] = health_insights
            
        except Exception as e:
            processing_results["processing_steps"]["adk_integration_error"] = str(e)
        
        # Summary
        processing_results["summary"] = {
            "csv_processed": bool(processing_results["processing_steps"].get("vectorization")),
            "records_processed": processing_results["processing_steps"].get("vectorization", {}).get("statistics", {}).get("total_records", 0),
            "vector_embeddings_created": processing_results["processing_steps"].get("vectorization", {}).get("statistics", {}).get("vector_embeddings_created", 0),
            "pattern_analysis_completed": bool(processing_results["processing_steps"].get("pattern_analysis")),
            "adk_integration_successful": bool(processing_results["processing_steps"].get("adk_health_context")),
            "health_insights_generated": bool(processing_results["processing_steps"].get("health_insights"))
        }
        
        return processing_results
        
    except Exception as e:
        logging.error(f"Error in complete health data upload: {e}")
        return {
            "user_id": upload_request.user_id,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

@integration_router.get("/integration-status",
                      summary="Get integration status",
                      description="Check status of all Guardian Angel integration components",
                      tags=["Complete Integration"])
def integration_status(request):
    """
    Get comprehensive status of all Guardian Angel integration components
    """
    try:
        status = {
            "timestamp": datetime.now().isoformat(),
            "components": {
                "adk_agent": {
                    "available": ADK_INTEGRATION_AVAILABLE,
                    "status": "active" if ADK_INTEGRATION_AVAILABLE else "offline"
                },
                "vector_database": {
                    "available": bool(vector_db_service),
                    "status": "connected" if vector_db_service else "disconnected"
                },
                "health_vectorizer": {
                    "available": bool(health_data_vectorizer),
                    "status": "ready" if health_data_vectorizer else "unavailable"
                }
            },
            "integration_capabilities": {
                "complete_audio_processing": ADK_INTEGRATION_AVAILABLE,
                "health_data_vectorization": bool(health_data_vectorizer),
                "conversation_analysis": ADK_INTEGRATION_AVAILABLE and bool(vector_db_service),
                "risk_assessment": ADK_INTEGRATION_AVAILABLE,
                "adk_web_compatible": ADK_INTEGRATION_AVAILABLE,
                "real_time_monitoring": ADK_INTEGRATION_AVAILABLE
            },
            "api_endpoints": {
                "complete_analysis": "/api/integration/complete-analysis",
                "audio_processing": "/api/integration/process-audio-complete",
                "health_data_upload": "/api/integration/upload-health-data-complete",
                "adk_chat": "/api/adk/chat",
                "vector_operations": "/api/vector/",
                "status_check": "/api/integration/integration-status"
            }
        }
        
        # Add Google ADK specific info if available
        if ADK_INTEGRATION_AVAILABLE:
            adk_config = adk_guardian_agent.get_adk_agent_config()
            status["adk_configuration"] = adk_config
        
        return status
        
    except Exception as e:
        logging.error(f"Error getting integration status: {e}")
        return {
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

# Helper functions

def _process_audio_transcription(audio_file_path: str) -> Dict[str, Any]:
    """Process audio transcription (mock implementation)"""
    # This would integrate with the actual audio processing API
    return {
        "transcription": "This is a mock transcription of the audio file",
        "confidence": 0.85,
        "duration": 10.5,
        "language": "en",
        "processing_time": 2.3
    }

def _calculate_comprehensive_risk_assessment(health_analysis: Dict, conversation_patterns: Dict, user_context: Dict) -> Dict[str, Any]:
    """Calculate comprehensive risk assessment"""
    risk_factors = []
    risk_level = "low"
    
    # Check conversation patterns for risk indicators
    if conversation_patterns.get("similar_conversations"):
        for conv in conversation_patterns["similar_conversations"]:
            if conv.get("metadata", {}).get("analysis", {}).get("severity_level") in ["high", "critical"]:
                risk_factors.append("concerning_conversation_patterns")
                risk_level = "medium"
    
    # Check user context for escalation
    if user_context.get("concern_level") in ["high", "critical"]:
        risk_factors.append("elevated_concern_level")
        risk_level = "high"
    
    # Check health patterns
    if health_analysis.get("vector_trends", {}).get("analysis", {}).get("error"):
        # No health data available
        pass
    else:
        # Would analyze health trends for risk indicators
        pass
    
    return {
        "overall_risk_level": risk_level,
        "risk_factors": risk_factors,
        "confidence": 0.75,
        "last_assessment": datetime.now().isoformat(),
        "requires_intervention": risk_level in ["high", "critical"],
        "recommended_actions": _get_recommended_actions(risk_level, risk_factors)
    }

def _get_recommended_actions(risk_level: str, risk_factors: List[str]) -> List[str]:
    """Get recommended actions based on risk assessment"""
    actions = []
    
    if risk_level == "critical":
        actions.extend([
            "Immediate counselor intervention",
            "Emergency contact notification", 
            "Crisis protocol activation"
        ])
    elif risk_level == "high":
        actions.extend([
            "Schedule counselor meeting within 24 hours",
            "Increase monitoring frequency",
            "Check-in with support network"
        ])
    elif risk_level == "medium":
        actions.extend([
            "Schedule routine counselor check-in",
            "Provide self-help resources",
            "Monitor conversation patterns"
        ])
    else:
        actions.extend([
            "Continue regular monitoring",
            "Provide wellness tips"
        ])
    
    return actions

def _generate_comprehensive_recommendations(analysis_results: Dict, user_id: str) -> Dict[str, Any]:
    """Generate comprehensive recommendations"""
    recommendations = {
        "immediate_actions": [],
        "short_term_goals": [],
        "long_term_strategies": [],
        "resources": []
    }
    
    # Analyze results and generate appropriate recommendations
    risk_assessment = analysis_results.get("risk_assessment", {})
    
    if risk_assessment.get("overall_risk_level") == "high":
        recommendations["immediate_actions"].extend([
            "Speak with a counselor today",
            "Use crisis support resources if needed",
            "Contact trusted friend or family member"
        ])
    
    # Add health-based recommendations
    health_analysis = analysis_results.get("health_analysis", {})
    if health_analysis.get("recent_metrics"):
        # Would analyze health metrics for specific recommendations
        pass
    
    return recommendations

def _generate_health_upload_insights(vectorization_result: Dict, health_context: Dict) -> Dict[str, Any]:
    """Generate insights from health data upload"""
    insights = {
        "data_quality": "good",
        "pattern_detection": [],
        "recommendations": [],
        "integration_success": True
    }
    
    # Analyze vectorization results
    if vectorization_result.get("statistics", {}).get("total_records", 0) > 0:
        insights["data_quality"] = "good"
        insights["pattern_detection"].append("Sufficient data for analysis")
    
    return insights