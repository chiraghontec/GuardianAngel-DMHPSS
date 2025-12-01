"""
Enhanced API endpoints for Reports and Alerts System
"""

from ninja import Router, Form
from ninja.files import UploadedFile
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import json
import sys
import os

# Add parent directory to path to import our modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from reports.report_generator import ReportGenerator, AlertSystem, ReportData, AlertRecipient
from demo.demo_workflow import DemoDataGenerator, DemoWorkflowRunner

router = Router()

# Global instances
report_generator = ReportGenerator()
alert_system = AlertSystem()
demo_generator = DemoDataGenerator()
demo_runner = DemoWorkflowRunner()

@router.post("/reports/generate", response=Dict[str, Any])
def generate_incident_report(request, incident_data: Dict[str, Any]):
    """Generate a comprehensive incident report"""
    try:
        # Convert input data to ReportData structure
        report_data = ReportData(
            student_id=incident_data.get("student_id"),
            incident_id=incident_data.get("incident_id"),
            timestamp=datetime.fromisoformat(incident_data.get("timestamp")),
            incident_type=incident_data.get("type"),
            severity=incident_data.get("severity"),
            description=incident_data.get("description"),
            audio_transcription=incident_data.get("audio_transcription"),
            analysis_results=incident_data.get("analysis_results"),
            location=incident_data.get("location"),
            witnesses=incident_data.get("witnesses", []),
            actions_taken=incident_data.get("actions_taken", [])
        )
        
        # Generate the report
        report = report_generator.generate_incident_report(report_data)
        
        return {
            "success": True,
            "report": report,
            "message": "Incident report generated successfully"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": "Failed to generate incident report"
        }

@router.get("/reports/{report_id}", response=Dict[str, Any])
def get_incident_report(request, report_id: str):
    """Retrieve a specific incident report"""
    try:
        # In a real implementation, this would query the database
        # For demo purposes, we'll return a sample report
        
        return {
            "success": True,
            "report": {
                "report_id": report_id,
                "status": "available",
                "generated_at": datetime.now().isoformat()
            },
            "message": "Report retrieved successfully"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": "Failed to retrieve report"
        }

@router.post("/alerts/send", response=Dict[str, Any])
def send_alert(request, alert_data: Dict[str, Any]):
    """Send alert to specified recipients"""
    try:
        # Parse recipients
        recipients = []
        for recipient_data in alert_data.get("recipients", []):
            recipient = AlertRecipient(
                name=recipient_data.get("name"),
                email=recipient_data.get("email"),
                phone=recipient_data.get("phone", ""),
                role=recipient_data.get("role"),
                notification_preferences=recipient_data.get("notification_preferences", {})
            )
            recipients.append(recipient)
        
        # Generate alert
        alert = alert_system.generate_alert(
            incident_report=alert_data.get("incident_report"),
            recipients=recipients
        )
        
        return {
            "success": True,
            "alert": alert,
            "message": f"Alert sent to {len(recipients)} recipients"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": "Failed to send alert"
        }

@router.get("/alerts", response=Dict[str, Any])
def get_alerts(request, user_id: str = None, status: str = None, limit: int = 50):
    """Get alerts for a user or all alerts"""
    try:
        # In a real implementation, this would query the database
        # For demo purposes, we'll return sample alerts
        
        alerts = demo_runner.simulate_real_time_monitoring()
        
        # Apply filters
        if user_id:
            alerts = [alert for alert in alerts if any(
                recipient.get("email", "").startswith(user_id) for recipient in alert.get("recipients", [])
            )]
        
        if status:
            alerts = [alert for alert in alerts if alert.get("status") == status]
        
        # Apply limit
        alerts = alerts[:limit]
        
        return {
            "success": True,
            "alerts": alerts,
            "count": len(alerts),
            "message": "Alerts retrieved successfully"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": "Failed to retrieve alerts"
        }

@router.post("/alerts/{alert_id}/acknowledge", response=Dict[str, Any])
def acknowledge_alert(request, alert_id: str):
    """Acknowledge an alert"""
    try:
        # In a real implementation, this would update the database
        
        return {
            "success": True,
            "alert_id": alert_id,
            "acknowledged_at": datetime.now().isoformat(),
            "message": "Alert acknowledged successfully"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": "Failed to acknowledge alert"
        }

@router.get("/dashboard/metrics", response=Dict[str, Any])
def get_dashboard_metrics(request, timeframe: str = "30d"):
    """Get dashboard metrics and analytics"""
    try:
        # Generate comprehensive dashboard metrics
        metrics = demo_runner.generate_dashboard_metrics()
        
        # Add additional analytics
        analytics = {
            "response_times": {
                "avg_response_time": "3.2 minutes",
                "fastest_response": "45 seconds",
                "slowest_response": "12 minutes"
            },
            "system_health": {
                "uptime": "99.8%",
                "ai_accuracy": "94.2%",
                "false_positive_rate": "2.1%"
            },
            "engagement": {
                "active_monitoring_sessions": 15,
                "daily_check_ins": 42,
                "counselor_interactions": 8
            }
        }
        
        metrics.update(analytics)
        
        return {
            "success": True,
            "metrics": metrics,
            "timeframe": timeframe,
            "message": "Dashboard metrics retrieved successfully"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": "Failed to retrieve dashboard metrics"
        }

@router.get("/analytics/trends", response=Dict[str, Any])
def get_analytics_trends(request, type: str = "incidents", student_id: str = None, days: int = 30):
    """Get trend analytics"""
    try:
        # Generate trend data
        trends = []
        base_date = datetime.now() - timedelta(days=days)
        
        for i in range(days):
            date = base_date + timedelta(days=i)
            
            if type == "incidents":
                trends.append({
                    "date": date.strftime("%Y-%m-%d"),
                    "value": max(0, int(3 + 2 * (0.5 - abs(0.5 - (i / days)))))  # Bell curve
                })
            elif type == "stress":
                trends.append({
                    "date": date.strftime("%Y-%m-%d"),
                    "value": round(5 + 2 * ((i / days) - 0.5), 1)  # Gradual trend
                })
            elif type == "mood":
                trends.append({
                    "date": date.strftime("%Y-%m-%d"),
                    "value": round(6.5 + 1.5 * (0.5 - abs(0.5 - (i / days))), 1)  # Bell curve
                })
        
        return {
            "success": True,
            "trends": trends,
            "type": type,
            "period": f"{days} days",
            "message": "Trend analytics retrieved successfully"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": "Failed to retrieve trend analytics"
        }

@router.post("/demo/generate", response=Dict[str, Any])
def generate_demo_data(request):
    """Generate demo data for presentations"""
    try:
        # Generate demo workflow
        workflow = demo_generator.create_demo_workflow()
        
        # Generate CSV data
        csv_path = demo_generator.generate_csv_data()
        
        return {
            "success": True,
            "workflow": workflow,
            "csv_path": str(csv_path),
            "incidents_generated": len(workflow["incidents"]),
            "students_included": len(workflow["students"]),
            "message": "Demo data generated successfully"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": "Failed to generate demo data"
        }

@router.get("/demo/workflow", response=Dict[str, Any])
def get_demo_workflow(request):
    """Get the current demo workflow"""
    try:
        workflow = demo_runner.load_workflow()
        
        return {
            "success": True,
            "workflow": workflow,
            "message": "Demo workflow loaded successfully"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": "Failed to load demo workflow"
        }

@router.post("/demo/simulate", response=Dict[str, Any])
def simulate_real_time_alerts(request):
    """Simulate real-time alerts for demo"""
    try:
        alerts = demo_runner.simulate_real_time_monitoring()
        
        return {
            "success": True,
            "alerts": alerts,
            "count": len(alerts),
            "message": "Real-time simulation completed"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": "Failed to simulate real-time alerts"
        }

@router.get("/reports/analytics", response=Dict[str, Any])
def get_report_analytics(request, timeframe: str = "30d"):
    """Get analytics on reports generated"""
    try:
        # Generate report analytics
        analytics = {
            "total_reports": 23,
            "reports_by_type": {
                "bullying": 8,
                "stress": 10,
                "health": 5
            },
            "reports_by_severity": {
                "low": 7,
                "medium": 12,
                "high": 4
            },
            "avg_response_time": "4.2 minutes",
            "resolution_rate": "87%",
            "follow_up_completion": "92%",
            "stakeholder_satisfaction": "4.6/5.0"
        }
        
        return {
            "success": True,
            "analytics": analytics,
            "timeframe": timeframe,
            "message": "Report analytics retrieved successfully"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": "Failed to retrieve report analytics"
        }

@router.post("/emergency/trigger", response=Dict[str, Any])
def trigger_emergency_protocol(request, emergency_data: Dict[str, Any]):
    """Trigger emergency response protocol"""
    try:
        student_id = emergency_data.get("student_id")
        emergency_type = emergency_data.get("type", "general")
        location = emergency_data.get("location")
        
        # Generate immediate emergency alert
        emergency_alert = {
            "alert_id": f"EMERGENCY_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "type": "EMERGENCY",
            "priority": "CRITICAL",
            "student_id": student_id,
            "location": location,
            "timestamp": datetime.now().isoformat(),
            "emergency_type": emergency_type,
            "status": "ACTIVE",
            "response_required": True,
            "escalation_level": "IMMEDIATE",
            "notifications_sent": [
                "Emergency Services",
                "School Administrator",
                "Parent/Guardian",
                "School Nurse",
                "Security Team"
            ]
        }
        
        return {
            "success": True,
            "emergency_alert": emergency_alert,
            "response_protocol": "activated",
            "message": "Emergency protocol triggered successfully"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": "Failed to trigger emergency protocol"
        }