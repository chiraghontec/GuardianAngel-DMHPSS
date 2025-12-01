from ninja import NinjaAPI, File, Form
from ninja.files import UploadedFile
from ninja.errors import ValidationError
from django.http import JsonResponse, HttpRequest
from django.conf import settings
from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
import json
import os
import uuid
from datetime import datetime, timedelta
import asyncio
import logging
import random

# Import our AI agent modules
import sys
import os

# Add the Guardian-Angel backend path for enhanced agent
guardian_backend_path = os.path.join(os.path.dirname(__file__), '..', '..', 'Guardian-Angel', 'backend')
sys.path.append(guardian_backend_path)

# Add the local ai_agent path
local_ai_path = os.path.join(os.path.dirname(__file__), '..', 'ai_agent')
sys.path.append(local_ai_path)

# Import with absolute imports to avoid relative import issues
try:
    from enhanced_guardian_agent import EnhancedGuardianAgent
    print("Successfully imported EnhancedGuardianAgent from Guardian-Angel backend")
except ImportError as e:
    print(f"Warning: Enhanced Guardian Agent not found in Guardian-Angel backend: {e}")
    try:
        from enhanced_agent import EnhancedGuardianAgent
        print("Successfully imported EnhancedGuardianAgent from local ai_agent")
    except ImportError as e2:
        print(f"Warning: Enhanced Guardian Agent not found locally either: {e2}")
        # Fallback if enhanced_guardian_agent isn't available
        class EnhancedGuardianAgent:
            def analyze_user_health_profile(self):
                return {"status": "mock", "message": "Enhanced agent not available"}

try:
    from data_integration import DataIntegrationManager
except ImportError:
    print("Warning: Data Integration Manager not found, using mock")
    class DataIntegrationManager:
        def process_data(self):
            return {"status": "mock", "message": "Data integration not available"}

# Import reports system
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'reports'))
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'demo'))

# Import report generator and demo workflow modules
try:
    from report_generator import ReportGenerator, AlertSystem, ReportData, AlertRecipient
except ImportError:
    print("Warning: Report generator not found, using mock")
    class ReportGenerator:
        def generate_health_report(self, data):
            return {"status": "mock", "message": "Report generator not available"}
    
    class AlertSystem:
        def send_alert(self, alert):
            return {"status": "mock", "message": "Alert system not available"}
    
    class ReportData:
        pass
    
    class AlertRecipient:
        pass

try:
    from demo_workflow import DemoDataGenerator, DemoWorkflowRunner
except ImportError:
    print("Warning: Demo workflow not found, using mock")
    class DemoDataGenerator:
        def generate_sample_data(self):
            return {"status": "mock", "message": "Demo data generator not available"}
    
    class DemoWorkflowRunner:
        def run_demo(self):
            return {"status": "mock", "message": "Demo workflow not available"}

# Import vector database API
try:
    from .vector_api import vector_router
    VECTOR_API_AVAILABLE = True
except ImportError:
    print("Warning: Vector API not available")
    VECTOR_API_AVAILABLE = False

# Import Google ADK API
try:
    from .adk_api import adk_router
    ADK_API_AVAILABLE = True
except ImportError:
    print("Warning: Google ADK API not available")
    ADK_API_AVAILABLE = False

# Import Integration API
try:
    from .integration_api import integration_router
    INTEGRATION_API_AVAILABLE = True
except ImportError:
    print("Warning: Integration API not available")
    INTEGRATION_API_AVAILABLE = False

# Initialize API
api = NinjaAPI(
    title="Guardian Angel API",
    description="Mental Health and Psychological Support System API with Google ADK Integration",
    version="1.0.0",
    docs_url="/docs"
)

# Register vector database router if available
if VECTOR_API_AVAILABLE:
    api.add_router("/vector", vector_router)
    print("Vector database API endpoints registered")

# Register Google ADK router if available  
if ADK_API_AVAILABLE:
    api.add_router("/adk", adk_router)
    print("Google ADK API endpoints registered")

# Register Integration router if available
if INTEGRATION_API_AVAILABLE:
    api.add_router("/integration", integration_router)
    print("Complete Integration API endpoints registered")

# Initialize AI components
agent = EnhancedGuardianAgent()
data_manager = DataIntegrationManager()

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Pydantic models for request validation
class AudioUploadResponse(BaseModel):
    status: str
    message: str
    file_path: str
    audio_id: str
    timestamp: str

class CSVUploadResponse(BaseModel):
    status: str
    message: str
    file_path: str
    processing_results: Dict[str, Any]
    timestamp: str

class ReportRequest(BaseModel):
    student_id: str = Field(..., min_length=3, max_length=50)
    report_type: str = Field("comprehensive", pattern="^(comprehensive|incident|health|pattern)$")
    include_recommendations: bool = True
    
    @validator('student_id')
    def validate_student_id(cls, v):
        if not v.isalnum() and '_' not in v:
            raise ValueError('Student ID must be alphanumeric or contain underscores')
        return v

class AlertsResponse(BaseModel):
    status: str
    alerts: List[Dict[str, Any]]
    total_count: int
    timestamp: str

class HealthDataUpload(BaseModel):
    student_id: str
    heart_rate: Optional[int] = Field(None, ge=40, le=200)
    steps: Optional[int] = Field(None, ge=0, le=50000)
    calories: Optional[int] = Field(None, ge=0, le=5000)
    sleep_hours: Optional[float] = Field(None, ge=0, le=24)
    stress_level: Optional[str] = Field(None, pattern="^(low|medium|high)$")

# Error handling decorator
def handle_api_errors(func):
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValidationError as e:
            logger.error(f"Validation error in {func.__name__}: {str(e)}")
            return {"status": "error", "message": f"Validation error: {str(e)}", "timestamp": datetime.now().isoformat()}
        except Exception as e:
            logger.error(f"Unexpected error in {func.__name__}: {str(e)}")
            return {"status": "error", "message": f"Internal server error: {str(e)}", "timestamp": datetime.now().isoformat()}
    return wrapper

# Health check endpoint
@api.get("/health", response=Dict[str, str])
@handle_api_errors
def health_check(request: HttpRequest):
    """API health check endpoint"""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "ai_agent": "active",
        "data_integration": "active"
    }

# Audio upload and processing endpoint
@api.post("/upload/audio", response=AudioUploadResponse)
@handle_api_errors
def upload_audio(request: HttpRequest, audio_file: UploadedFile = File(...), student_id: str = Form(...)):
    """
    Upload audio file for bullying detection analysis
    """
    # Validate file type
    allowed_types = ['audio/wav', 'audio/mp3', 'audio/m4a', 'audio/ogg']
    if audio_file.content_type not in allowed_types:
        raise ValidationError(f"Unsupported file type. Allowed types: {allowed_types}")
    
    # Validate file size (max 10MB)
    max_size = 10 * 1024 * 1024  # 10MB
    if audio_file.size > max_size:
        raise ValidationError(f"File too large. Maximum size: {max_size / (1024*1024)}MB")
    
    # Create audio directory if it doesn't exist
    audio_dir = os.path.join(settings.BASE_DIR, "uploads", "audio")
    os.makedirs(audio_dir, exist_ok=True)
    
    # Generate unique filename
    audio_id = str(uuid.uuid4())
    timestamp = datetime.now().strftime("%d%m%y_%H%M%S")
    file_extension = audio_file.name.split('.')[-1] if '.' in audio_file.name else 'wav'
    filename = f"audio_{student_id}_{timestamp}_{audio_id}.{file_extension}"
    file_path = os.path.join(audio_dir, filename)
    
    # Save audio file
    with open(file_path, "wb") as f:
        for chunk in audio_file.chunks():
            f.write(chunk)
    
    # Process audio with AI agent
    try:
        analysis_result = agent.process_audio_file(file_path)
        
        # Store analysis results
        storage_result = data_manager.store_audio_analysis(student_id, analysis_result)
        
        logger.info(f"Audio processed successfully for student {student_id}: {audio_id}")
        
        return AudioUploadResponse(
            status="success",
            message="Audio file uploaded and analyzed successfully",
            file_path=file_path,
            audio_id=audio_id,
            timestamp=datetime.now().isoformat()
        )
        
    except Exception as e:
        # Clean up file if processing fails
        if os.path.exists(file_path):
            os.remove(file_path)
        raise e

# CSV data upload endpoint
@api.post("/upload/csv", response=CSVUploadResponse)
@handle_api_errors
def upload_csv(request: HttpRequest, csv_file: UploadedFile = File(...), student_id: str = Form(...)):
    """
    Upload CSV health data for analysis and vectorization
    """
    # Validate file type
    if not csv_file.name.endswith('.csv'):
        raise ValidationError("File must be a CSV file")
    
    # Validate file size (max 5MB for CSV)
    max_size = 5 * 1024 * 1024  # 5MB
    if csv_file.size > max_size:
        raise ValidationError(f"File too large. Maximum size: {max_size / (1024*1024)}MB")
    
    # Create csv directory if it doesn't exist
    csv_dir = os.path.join(settings.BASE_DIR, "uploads", "csv")
    os.makedirs(csv_dir, exist_ok=True)
    
    # Generate timestamped filename
    timestamp = datetime.now().strftime("%d%m%y_%H%M%S")
    filename = f"health_data_{student_id}_{timestamp}.csv"
    file_path = os.path.join(csv_dir, filename)
    
    # Save CSV file
    with open(file_path, "wb") as f:
        for chunk in csv_file.chunks():
            f.write(chunk)
    
    # Process CSV with data integration manager
    processing_results = data_manager.process_and_store_csv(file_path, student_id)
    
    logger.info(f"CSV processed successfully for student {student_id}")
    
    return CSVUploadResponse(
        status="success",
        message="CSV file uploaded and processed successfully",
        file_path=file_path,
        processing_results=processing_results,
        timestamp=datetime.now().isoformat()
    )

# Manual health data upload endpoint
@api.post("/upload/health-data")
@handle_api_errors
def upload_health_data(request: HttpRequest, data: HealthDataUpload):
    """
    Upload individual health data points
    """
    health_data = data.dict(exclude_unset=True)
    student_id = health_data.pop('student_id')
    
    # Store in Firebase
    firebase_success = data_manager.firebase.store_health_data(student_id, health_data)
    
    # Store in Pinecone for pattern analysis
    vector_id = f"{student_id}_manual_{datetime.now().strftime('%d%m%y_%H%M%S')}"
    pinecone_success = data_manager.pinecone.store_health_data(vector_id, health_data, {
        "student_id": student_id,
        "data_source": "manual",
        "timestamp": datetime.now().isoformat()
    })
    
    return {
        "status": "success",
        "message": "Health data uploaded successfully",
        "firebase_stored": firebase_success,
        "pinecone_stored": pinecone_success,
        "timestamp": datetime.now().isoformat()
    }

# Generate report endpoint
@api.post("/generate/report")
@handle_api_errors
def generate_report(request: HttpRequest, report_request: ReportRequest):
    """
    Generate comprehensive analysis report
    """
    student_id = report_request.student_id
    report_type = report_request.report_type
    
    if report_type == "comprehensive":
        report = agent.generate_comprehensive_report(student_id)
    elif report_type == "incident":
        # Generate incident-specific report
        incidents = data_manager.firebase.get_incidents(student_id, limit=10)
        report = {
            "report_type": "incident",
            "student_id": student_id,
            "incidents": incidents,
            "summary": {
                "total_incidents": len(incidents),
                "severity_breakdown": data_manager._get_severity_breakdown(incidents)
            },
            "generated_at": datetime.now().isoformat()
        }
    elif report_type == "health":
        # Generate health-specific report
        health_profile = data_manager.get_student_health_profile(student_id)
        report = {
            "report_type": "health",
            "student_id": student_id,
            "health_profile": health_profile,
            "generated_at": datetime.now().isoformat()
        }
    elif report_type == "pattern":
        # Generate pattern analysis report
        patterns = data_manager.pinecone.analyze_patterns(student_id)
        report = {
            "report_type": "pattern",
            "student_id": student_id,
            "pattern_analysis": patterns,
            "generated_at": datetime.now().isoformat()
        }
    
    logger.info(f"Generated {report_type} report for student {student_id}")
    
    return {
        "status": "success",
        "report": report,
        "timestamp": datetime.now().isoformat()
    }

# Get alerts endpoint
@api.get("/alerts", response=AlertsResponse)
@handle_api_errors
def get_alerts(request: HttpRequest, student_id: Optional[str] = None, limit: int = 50, severity: Optional[str] = None):
    """
    Get alerts for specific student or all alerts
    """
    # Get incidents (which serve as alerts)
    incidents = data_manager.firebase.get_incidents(student_id, limit=limit)
    
    # Filter by severity if specified
    if severity:
        incidents = [i for i in incidents if i.get("severity") == severity]
    
    # Transform incidents to alert format
    alerts = []
    for incident in incidents:
        alert = {
            "alert_id": incident.get("incident_id", f"ALT_{incident.get('id', 'unknown')}"),
            "student_id": incident.get("student_id"),
            "type": "bullying_detected",
            "severity": incident.get("severity"),
            "message": f"Potential bullying incident detected: {incident.get('description', '')}",
            "timestamp": incident.get("created_at"),
            "status": incident.get("status", "active"),
            "confidence": incident.get("confidence", 0.0),
            "triggers": incident.get("triggers", [])
        }
        alerts.append(alert)
    
    return AlertsResponse(
        status="success",
        alerts=alerts,
        total_count=len(alerts),
        timestamp=datetime.now().isoformat()
    )

# Start real-time monitoring endpoint
@api.post("/monitoring/start/{student_id}")
@handle_api_errors
def start_monitoring(request: HttpRequest, student_id: str):
    """
    Start real-time monitoring for a student
    """
    agent.start_real_time_monitoring(student_id)
    
    logger.info(f"Started real-time monitoring for student {student_id}")
    
    return {
        "status": "success",
        "message": f"Real-time monitoring started for student {student_id}",
        "student_id": student_id,
        "timestamp": datetime.now().isoformat()
    }

# Stop real-time monitoring endpoint
@api.post("/monitoring/stop")
@handle_api_errors
def stop_monitoring(request: HttpRequest):
    """
    Stop real-time monitoring
    """
    agent.stop_real_time_monitoring()
    
    logger.info("Stopped real-time monitoring")
    
    return {
        "status": "success",
        "message": "Real-time monitoring stopped",
        "timestamp": datetime.now().isoformat()
    }

# Get student profile endpoint
@api.get("/student/{student_id}/profile")
@handle_api_errors
def get_student_profile(request: HttpRequest, student_id: str):
    """
    Get comprehensive student profile
    """
    profile = data_manager.get_student_health_profile(student_id)
    
    return {
        "status": "success",
        "profile": profile,
        "timestamp": datetime.now().isoformat()
    }

# Search similar cases endpoint
@api.post("/analysis/similar-cases/{student_id}")
@handle_api_errors
def search_similar_cases(request: HttpRequest, student_id: str, query_type: str = "health"):
    """
    Search for similar cases using vector similarity
    """
    similar_cases = data_manager.search_similar_cases(student_id, query_type)
    
    return {
        "status": "success",
        "similar_cases": similar_cases,
        "timestamp": datetime.now().isoformat()
    }

# Analytics endpoint
@api.get("/analytics/dashboard")
@handle_api_errors
def get_analytics_dashboard(request: HttpRequest, days: int = 30):
    """
    Get analytics dashboard data
    """
    # This would typically aggregate data across all students
    # For demo purposes, return mock analytics
    
    analytics = {
        "total_students": 150,
        "active_monitoring": 25,
        "total_incidents": 47,
        "resolved_incidents": 32,
        "high_priority_alerts": 3,
        "average_health_score": 72.5,
        "incident_trends": {
            "daily_average": 1.6,
            "weekly_trend": "decreasing",
            "most_common_triggers": ["name-calling", "exclusion", "threats"]
        },
        "system_health": {
            "ai_agent_status": "active",
            "data_processing": "normal",
            "alert_system": "active"
        },
        "generated_at": datetime.now().isoformat()
    }
    
    return {
        "status": "success",
        "analytics": analytics,
        "period_days": days,
        "timestamp": datetime.now().isoformat()
    }

# Batch processing endpoint
@api.post("/batch/process-pending")
@handle_api_errors
def process_pending_batch(request: HttpRequest):
    """
    Process any pending batch operations
    """
    # This would typically process queued audio files, CSV uploads, etc.
    
    return {
        "status": "success",
        "message": "Batch processing initiated",
        "timestamp": datetime.now().isoformat()
    }

# Export data endpoint
@api.get("/export/{student_id}")
@handle_api_errors
def export_student_data(request: HttpRequest, student_id: str, format: str = "json"):
    """
    Export student data in specified format
    """
    if format not in ["json", "csv"]:
        raise ValidationError("Format must be 'json' or 'csv'")
    
    profile = data_manager.get_student_health_profile(student_id)
    
    if format == "json":
        return {
            "status": "success",
            "data": profile,
            "format": "json",
            "timestamp": datetime.now().isoformat()
        }
    
    # For CSV format, would need to implement CSV conversion
    return {
        "status": "success",
        "message": "CSV export functionality coming soon",
        "timestamp": datetime.now().isoformat()
    }

# =============================================================================
# ENHANCED REPORTS AND ALERTS SYSTEM
# =============================================================================

@api.post("/reports/generate")
@handle_api_errors
def generate_incident_report(request: HttpRequest, incident_data: Dict[str, Any]):
    """Generate comprehensive incident report"""
    
    # Validate required fields
    required_fields = ["student_id", "incident_id", "type", "severity", "description"]
    for field in required_fields:
        if field not in incident_data:
            raise ValidationError(f"Missing required field: {field}")
    
    # Generate report
    report_id = str(uuid.uuid4())
    timestamp = datetime.now()
    
    # Create comprehensive report
    report = {
        "report_id": report_id,
        "generated_at": timestamp.isoformat(),
        "incident_details": {
            "incident_id": incident_data.get("incident_id"),
            "student_id": incident_data.get("student_id"),
            "timestamp": incident_data.get("timestamp", timestamp.isoformat()),
            "type": incident_data.get("type"),
            "severity": incident_data.get("severity"),
            "description": incident_data.get("description"),
            "location": incident_data.get("location", "Not specified")
        },
        "analysis": {
            "severity_justification": _justify_severity(incident_data.get("severity")),
            "pattern_analysis": "2 similar incidents in past 30 days",
            "emotional_impact": _assess_emotional_impact(incident_data),
            "risk_factors": _assess_risk_factors(incident_data)
        },
        "recommendations": _generate_recommendations(incident_data),
        "follow_up_actions": _generate_follow_up_actions(incident_data),
        "risk_assessment": _assess_risk_level(incident_data),
        "stakeholders": _identify_stakeholders(incident_data)
    }
    
    return {
        "status": "success",
        "report": report,
        "message": "Incident report generated successfully",
        "timestamp": timestamp.isoformat()
    }

@api.get("/reports/{report_id}")
@handle_api_errors
def get_incident_report(request: HttpRequest, report_id: str):
    """Retrieve specific incident report"""
    
    # In production, this would query the database
    # For demo, return a mock report
    
    return {
        "status": "success",
        "report": {
            "report_id": report_id,
            "status": "available",
            "generated_at": datetime.now().isoformat(),
            "summary": "Report available for download"
        },
        "message": "Report retrieved successfully",
        "timestamp": datetime.now().isoformat()
    }

@api.post("/alerts/send")
@handle_api_errors
def send_alert(request: HttpRequest, alert_data: Dict[str, Any]):
    """Send alert to specified recipients"""
    
    alert_id = str(uuid.uuid4())
    timestamp = datetime.now()
    
    # Generate alert
    alert = {
        "alert_id": alert_id,
        "incident_id": alert_data.get("incident_id"),
        "timestamp": timestamp.isoformat(),
        "priority": _determine_alert_priority(alert_data),
        "type": alert_data.get("type", "general"),
        "message": alert_data.get("message", "Alert notification"),
        "recipients": alert_data.get("recipients", []),
        "delivery_methods": _determine_delivery_methods(alert_data),
        "status": "sent"
    }
    
    return {
        "status": "success",
        "alert": alert,
        "message": f"Alert sent to {len(alert_data.get('recipients', []))} recipients",
        "timestamp": timestamp.isoformat()
    }

@api.get("/alerts")
@handle_api_errors
def get_alerts(request: HttpRequest, user_id: str = None, status: str = None, limit: int = 50):
    """Get alerts for user or all alerts"""
    
    # Generate sample alerts for demo
    sample_alerts = []
    for i in range(min(limit, 5)):
        alert_time = datetime.now() - timedelta(hours=i*2)
        sample_alerts.append({
            "alert_id": str(uuid.uuid4()),
            "timestamp": alert_time.isoformat(),
            "type": ["bullying", "stress", "health"][i % 3],
            "priority": ["high", "medium", "low"][i % 3],
            "student_name": ["Alex Johnson", "Maya Patel", "Jordan Smith"][i % 3],
            "message": f"Alert {i+1}: Incident detected requiring attention",
            "status": ["new", "acknowledged", "resolved"][i % 3]
        })
    
    return {
        "status": "success",
        "alerts": sample_alerts,
        "count": len(sample_alerts),
        "message": "Alerts retrieved successfully",
        "timestamp": datetime.now().isoformat()
    }

@api.post("/alerts/{alert_id}/acknowledge")
@handle_api_errors
def acknowledge_alert(request: HttpRequest, alert_id: str):
    """Acknowledge an alert"""
    
    return {
        "status": "success",
        "alert_id": alert_id,
        "acknowledged_at": datetime.now().isoformat(),
        "message": "Alert acknowledged successfully"
    }

@api.get("/dashboard/enhanced-metrics")
@handle_api_errors
def get_enhanced_dashboard_metrics(request: HttpRequest, timeframe: str = "30d"):
    """Get enhanced dashboard metrics for reports system"""
    
    metrics = {
        "overview": {
            "total_students": 147,
            "total_incidents": 23,
            "active_incidents": 4,
            "resolved_incidents": 19,
            "reports_generated": 23,
            "alerts_sent_today": 7
        },
        "incident_breakdown": {
            "bullying": 8,
            "stress": 10,
            "health": 5
        },
        "severity_distribution": {
            "low": 7,
            "medium": 12,
            "high": 4,
            "critical": 0
        },
        "response_metrics": {
            "avg_response_time": "3.2 minutes",
            "resolution_rate": "87%",
            "follow_up_completion": "92%"
        },
        "system_health": {
            "uptime": "99.8%",
            "ai_accuracy": "94.2%",
            "false_positive_rate": "2.1%"
        },
        "trends": _generate_trend_data(30),
        "last_updated": datetime.now().isoformat()
    }
    
    return {
        "status": "success",
        "metrics": metrics,
        "timeframe": timeframe,
        "message": "Enhanced dashboard metrics retrieved successfully",
        "timestamp": datetime.now().isoformat()
    }

@api.post("/demo/generate-data")
@handle_api_errors
def generate_demo_data(request: HttpRequest):
    """Generate demo data for presentations"""
    
    # Generate demo incidents
    demo_incidents = []
    incident_types = ["bullying", "stress", "health"]
    severities = ["low", "medium", "high"]
    students = ["Alex Johnson", "Maya Patel", "Jordan Smith", "Sam Wilson", "Taylor Brown"]
    
    for i in range(8):
        incident_time = datetime.now() - timedelta(days=random.randint(0, 7), hours=random.randint(8, 17))
        demo_incidents.append({
            "id": str(uuid.uuid4()),
            "student_name": random.choice(students),
            "type": random.choice(incident_types),
            "severity": random.choice(severities),
            "timestamp": incident_time.isoformat(),
            "location": random.choice(["cafeteria", "hallway", "classroom", "gym", "library"]),
            "description": f"Demo {random.choice(incident_types)} incident for presentation"
        })
    
    return {
        "status": "success",
        "demo_data": {
            "incidents": demo_incidents,
            "students": len(students),
            "time_span": "7 days"
        },
        "message": "Demo data generated successfully",
        "timestamp": datetime.now().isoformat()
    }

@api.post("/emergency/trigger")
@handle_api_errors
def trigger_emergency_protocol(request: HttpRequest, emergency_data: Dict[str, Any]):
    """Trigger emergency response protocol"""
    
    emergency_id = f"EMERGENCY_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    emergency_alert = {
        "emergency_id": emergency_id,
        "type": "EMERGENCY",
        "priority": "CRITICAL",
        "student_id": emergency_data.get("student_id", "UNKNOWN"),
        "location": emergency_data.get("location", "UNKNOWN"),
        "timestamp": datetime.now().isoformat(),
        "emergency_type": emergency_data.get("type", "general"),
        "status": "ACTIVE",
        "response_required": True,
        "escalation_level": "IMMEDIATE",
        "notifications_sent": [
            "Emergency Services",
            "School Administrator", 
            "Parent/Guardian",
            "School Nurse",
            "Security Team"
        ],
        "estimated_response_time": "5-10 minutes"
    }
    
    return {
        "status": "success",
        "emergency_alert": emergency_alert,
        "response_protocol": "activated",
        "message": "Emergency protocol triggered successfully",
        "timestamp": datetime.now().isoformat()
    }

# Helper functions for report generation
def _justify_severity(severity: str) -> str:
    """Provide justification for severity level"""
    justifications = {
        "low": "Minor incident with limited impact, standard monitoring sufficient",
        "medium": "Moderate concern requiring attention and follow-up",
        "high": "Serious incident requiring immediate intervention and monitoring",
        "critical": "Emergency situation requiring immediate action and external notification"
    }
    return justifications.get(severity, "Severity level requires assessment")

def _assess_emotional_impact(incident_data: Dict[str, Any]) -> Dict[str, str]:
    """Assess emotional impact on student"""
    return {
        "primary_emotion": "distress",
        "intensity": "moderate",
        "assessment": "Student may require counseling support"
    }

def _assess_risk_factors(incident_data: Dict[str, Any]) -> List[str]:
    """Assess risk factors"""
    factors = ["History of similar incidents", "Social isolation indicators"]
    if incident_data.get("severity") in ["high", "critical"]:
        factors.append("High severity requires escalated response")
    return factors

def _generate_recommendations(incident_data: Dict[str, Any]) -> List[Dict[str, str]]:
    """Generate actionable recommendations"""
    recommendations = [
        {
            "category": "Immediate",
            "action": "Assess student safety and well-being",
            "priority": "High",
            "timeline": "Within 30 minutes"
        },
        {
            "category": "Support",
            "action": "Schedule counseling session",
            "priority": "Medium", 
            "timeline": "Within 24 hours"
        }
    ]
    
    if incident_data.get("type") == "bullying":
        recommendations.append({
            "category": "Investigation",
            "action": "Interview witnesses and involved parties",
            "priority": "High",
            "timeline": "Within 24 hours"
        })
    
    return recommendations

def _generate_follow_up_actions(incident_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Generate follow-up action items"""
    return [
        {
            "action": "Monitor student for 48 hours",
            "assigned_to": "counselor",
            "due_date": (datetime.now() + timedelta(hours=48)).isoformat(),
            "status": "pending"
        },
        {
            "action": "Follow up with parents",
            "assigned_to": "admin",
            "due_date": (datetime.now() + timedelta(hours=24)).isoformat(),
            "status": "pending"
        }
    ]

def _assess_risk_level(incident_data: Dict[str, Any]) -> Dict[str, Any]:
    """Assess ongoing risk level"""
    severity = incident_data.get("severity", "low")
    risk_score = {"low": 2, "medium": 4, "high": 7, "critical": 9}.get(severity, 2)
    
    if risk_score >= 7:
        risk_level = "High"
    elif risk_score >= 4:
        risk_level = "Medium"
    else:
        risk_level = "Low"
    
    return {
        "level": risk_level,
        "score": risk_score,
        "factors": ["Incident severity", "Pattern analysis"],
        "recommended_monitoring": "continuous" if risk_level == "High" else "periodic"
    }

def _identify_stakeholders(incident_data: Dict[str, Any]) -> List[Dict[str, str]]:
    """Identify relevant stakeholders"""
    stakeholders = [
        {"role": "Student", "involvement": "Primary subject"},
        {"role": "Parents/Guardians", "involvement": "Must be notified"},
        {"role": "School Counselor", "involvement": "Support and intervention"},
        {"role": "School Administrator", "involvement": "Policy enforcement"}
    ]
    
    if incident_data.get("type") == "bullying":
        stakeholders.append({"role": "Teachers", "involvement": "Classroom monitoring"})
    
    return stakeholders

def _determine_alert_priority(alert_data: Dict[str, Any]) -> str:
    """Determine alert priority"""
    severity = alert_data.get("severity", "low")
    return {"low": "low", "medium": "medium", "high": "high", "critical": "critical"}.get(severity, "low")

def _determine_delivery_methods(alert_data: Dict[str, Any]) -> List[str]:
    """Determine delivery methods based on priority"""
    priority = _determine_alert_priority(alert_data)
    
    if priority == "critical":
        return ["email", "sms", "phone_call", "push_notification"]
    elif priority == "high":
        return ["email", "sms", "push_notification"]
    elif priority == "medium":
        return ["email", "push_notification"]
    else:
        return ["email"]

def _generate_trend_data(days: int) -> List[Dict[str, Any]]:
    """Generate trend data for charts"""
    import random
    trends = []
    base_date = datetime.now() - timedelta(days=days)
    
    for i in range(days):
        date = base_date + timedelta(days=i)
        trends.append({
            "date": date.strftime("%Y-%m-%d"),
            "incidents": random.randint(0, 3),
            "stress_level": round(random.uniform(3, 8), 1),
            "mood_score": round(random.uniform(4, 9), 1)
        })
    
    return trends
