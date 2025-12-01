"""
Data Integration Module for Guardian Angel
Coordinates between Firebase, Pinecone, and CSV processing
"""

from typing import Dict, List, Any, Optional
from datetime import datetime
import logging
import os

from .firebase_handler import FirebaseHandler
from .pinecone_handler import PineconeHandler
from .csv_processor import CSVProcessor

class DataIntegrationManager:
    """
    Manages data flow between different storage systems and processing modules
    """
    
    def __init__(self):
        self.firebase = FirebaseHandler()
        self.pinecone = PineconeHandler()
        self.csv_processor = CSVProcessor()
        self.logger = self._setup_logging()
    
    def _setup_logging(self) -> logging.Logger:
        """Setup logging for data integration manager"""
        logger = logging.getLogger("DataIntegrationManager")
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        
        return logger
    
    def process_and_store_csv(self, file_path: str, student_id: str) -> Dict[str, Any]:
        """
        Process CSV file and store data in both Firebase and Pinecone
        
        Args:
            file_path: Path to the CSV file
            student_id: Student identifier
            
        Returns:
            Processing results
        """
        try:
            self.logger.info(f"Processing and storing CSV for student {student_id}")
            
            # Process CSV file
            processing_result = self.csv_processor.process_csv_file(file_path, student_id)
            
            if processing_result["status"] != "success":
                return processing_result
            
            # Store structured data in Firebase
            firebase_results = []
            vector_results = []
            
            for vector_record in processing_result["vector_data"]:
                # Store health data in Firebase
                health_data = vector_record["metadata"]["metrics"]
                firebase_success = self.firebase.store_health_data(student_id, health_data)
                firebase_results.append(firebase_success)
                
                # Store vector in Pinecone
                vector_id = f"{student_id}_{vector_record['id']}"
                pinecone_success = self.pinecone.store_health_data(
                    vector_id, 
                    health_data, 
                    vector_record["metadata"]
                )
                vector_results.append(pinecone_success)
            
            # Update processing result
            processing_result.update({
                "firebase_stored": sum(firebase_results),
                "firebase_total": len(firebase_results),
                "pinecone_stored": sum(vector_results),
                "pinecone_total": len(vector_results)
            })
            
            self.logger.info(f"Successfully processed and stored CSV data for {student_id}")
            return processing_result
            
        except Exception as e:
            self.logger.error(f"Failed to process and store CSV: {str(e)}")
            return {
                "status": "error",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def store_audio_analysis(self, student_id: str, analysis_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Store audio analysis results in Firebase and Pinecone
        
        Args:
            student_id: Student identifier
            analysis_result: Audio analysis results
            
        Returns:
            Storage results
        """
        try:
            storage_results = {
                "firebase_success": False,
                "pinecone_success": False,
                "incident_created": False
            }
            
            # If bullying detected, create incident record
            if analysis_result.get("analysis", {}).get("bullying_detected", False):
                incident_data = {
                    "student_id": student_id,
                    "incident_type": "bullying_detection",
                    "severity": analysis_result["analysis"]["severity"],
                    "confidence": analysis_result["analysis"]["confidence"],
                    "transcription": analysis_result["transcription"],
                    "trigger_words": analysis_result["analysis"]["triggers"],
                    "audio_path": analysis_result["audio_path"],
                    "requires_intervention": analysis_result["analysis"]["requires_intervention"]
                }
                
                storage_results["firebase_success"] = self.firebase.store_incident(incident_data)
                storage_results["incident_created"] = True
            
            # Store transcription vector in Pinecone
            transcription_id = f"{student_id}_audio_{datetime.now().strftime('%d%m%y_%H%M%S')}"
            metadata = {
                "student_id": student_id,
                "severity": analysis_result.get("analysis", {}).get("severity", "none"),
                "confidence": analysis_result.get("analysis", {}).get("confidence", 0.0),
                "bullying_detected": analysis_result.get("analysis", {}).get("bullying_detected", False)
            }
            
            storage_results["pinecone_success"] = self.pinecone.store_transcription(
                transcription_id,
                analysis_result["transcription"],
                metadata
            )
            
            return storage_results
            
        except Exception as e:
            self.logger.error(f"Failed to store audio analysis: {str(e)}")
            return {"error": str(e)}
    
    def get_student_health_profile(self, student_id: str) -> Dict[str, Any]:
        """
        Get comprehensive health profile for a student
        
        Args:
            student_id: Student identifier
            
        Returns:
            Comprehensive health profile
        """
        try:
            # Get student basic data
            student_data = self.firebase.get_student_data(student_id)
            
            # Get recent health data
            health_records = self.firebase.get_health_data(student_id, limit=50)
            
            # Get incident history
            incidents = self.firebase.get_incidents(student_id, limit=20)
            
            # Get pattern analysis from Pinecone
            patterns = self.pinecone.analyze_patterns(student_id)
            
            # Calculate health score
            health_score = self._calculate_overall_health_score(health_records)
            
            # Generate recommendations
            recommendations = self._generate_recommendations(health_records, incidents, patterns)
            
            profile = {
                "student_data": student_data,
                "health_score": health_score,
                "recent_health_data": health_records[:10],  # Last 10 records
                "health_trends": self._analyze_health_trends(health_records),
                "incident_summary": {
                    "total_incidents": len(incidents),
                    "recent_incidents": incidents[:5],
                    "severity_breakdown": self._get_severity_breakdown(incidents)
                },
                "pattern_analysis": patterns,
                "recommendations": recommendations,
                "last_updated": datetime.now().isoformat()
            }
            
            return profile
            
        except Exception as e:
            self.logger.error(f"Failed to get student health profile: {str(e)}")
            return {"error": str(e)}
    
    def search_similar_cases(self, student_id: str, query_type: str = "health") -> Dict[str, Any]:
        """
        Search for similar cases using vector similarity
        
        Args:
            student_id: Student identifier
            query_type: Type of search ("health" or "transcription")
            
        Returns:
            Similar cases and recommendations
        """
        try:
            if query_type == "health":
                # Get recent health data for the student
                recent_health = self.firebase.get_health_data(student_id, limit=1)
                if not recent_health:
                    return {"error": "No health data found for student"}
                
                # Search for similar health patterns
                similar_cases = self.pinecone.search_similar_health_patterns(
                    recent_health[0]["data"], 
                    top_k=5
                )
                
            else:  # transcription search
                # Get recent incident for transcription
                recent_incidents = self.firebase.get_incidents(student_id, limit=1)
                if not recent_incidents:
                    return {"error": "No incidents found for student"}
                
                # Search for similar transcriptions
                transcription = recent_incidents[0].get("transcription", "")
                similar_cases = self.pinecone.search_similar_transcriptions(
                    transcription,
                    top_k=5
                )
            
            # Analyze similar cases for insights
            insights = self._analyze_similar_cases(similar_cases)
            
            return {
                "query_type": query_type,
                "student_id": student_id,
                "similar_cases": similar_cases,
                "insights": insights,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Failed to search similar cases: {str(e)}")
            return {"error": str(e)}
    
    def _calculate_overall_health_score(self, health_records: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate overall health score from recent health data"""
        if not health_records:
            return {"score": 0, "status": "no_data"}
        
        recent_data = health_records[0]["data"]  # Most recent record
        
        # Simple scoring algorithm
        score = 50  # Base score
        
        # Heart rate scoring
        hr = recent_data.get("heart_rate", 70)
        if 60 <= hr <= 100:
            score += 20
        elif hr > 100:
            score -= 15
        
        # Steps scoring
        steps = recent_data.get("steps", 0)
        if steps >= 10000:
            score += 20
        elif steps >= 5000:
            score += 10
        
        # Sleep scoring
        sleep = recent_data.get("sleep_hours", 8)
        if 7 <= sleep <= 9:
            score += 10
        elif sleep < 6:
            score -= 15
        
        score = max(0, min(100, score))
        
        if score >= 80:
            status = "excellent"
        elif score >= 60:
            status = "good"
        elif score >= 40:
            status = "needs_attention"
        else:
            status = "concerning"
        
        return {"score": score, "status": status}
    
    def _analyze_health_trends(self, health_records: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze health trends from historical data"""
        if len(health_records) < 2:
            return {"error": "Insufficient data for trend analysis"}
        
        # Simple trend analysis
        trends = {}
        metrics = ["heart_rate", "steps", "sleep_hours", "stress_level"]
        
        for metric in metrics:
            values = [record["data"].get(metric) for record in health_records if record["data"].get(metric) is not None]
            
            if len(values) >= 2:
                recent_avg = sum(values[:3]) / len(values[:3])  # Last 3 records
                older_avg = sum(values[-3:]) / len(values[-3:])  # Oldest 3 records
                
                if recent_avg > older_avg * 1.1:
                    trend = "increasing"
                elif recent_avg < older_avg * 0.9:
                    trend = "decreasing"
                else:
                    trend = "stable"
                
                trends[metric] = {
                    "trend": trend,
                    "recent_average": recent_avg,
                    "change_percent": ((recent_avg - older_avg) / older_avg) * 100 if older_avg != 0 else 0
                }
        
        return trends
    
    def _get_severity_breakdown(self, incidents: List[Dict[str, Any]]) -> Dict[str, int]:
        """Get breakdown of incidents by severity"""
        breakdown = {"low": 0, "medium": 0, "high": 0, "critical": 0}
        
        for incident in incidents:
            severity = incident.get("severity", "medium")
            breakdown[severity] = breakdown.get(severity, 0) + 1
        
        return breakdown
    
    def _generate_recommendations(self, health_records: List[Dict[str, Any]], incidents: List[Dict[str, Any]], patterns: Dict[str, Any]) -> List[str]:
        """Generate personalized recommendations"""
        recommendations = []
        
        # Health-based recommendations
        if health_records:
            recent_data = health_records[0]["data"]
            
            if recent_data.get("steps", 0) < 5000:
                recommendations.append("Increase daily physical activity to improve overall health")
            
            if recent_data.get("sleep_hours", 8) < 7:
                recommendations.append("Focus on improving sleep schedule and duration")
            
            if recent_data.get("stress_level") == "high":
                recommendations.append("Consider stress management techniques and relaxation exercises")
        
        # Incident-based recommendations
        if incidents:
            high_severity_incidents = [i for i in incidents if i.get("severity") in ["high", "critical"]]
            if high_severity_incidents:
                recommendations.append("Schedule immediate counselor consultation due to recent high-severity incidents")
            
            if len(incidents) > 3:
                recommendations.append("Implement enhanced monitoring and support measures")
        
        # Pattern-based recommendations
        if patterns.get("patterns_detected"):
            recommendations.append("Review identified behavioral patterns with mental health professional")
        
        return recommendations
    
    def _analyze_similar_cases(self, similar_cases: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze similar cases for insights"""
        if not similar_cases:
            return {"message": "No similar cases found"}
        
        insights = {
            "total_similar_cases": len(similar_cases),
            "average_similarity": sum(case.get("score", 0) for case in similar_cases) / len(similar_cases),
            "common_patterns": [],
            "recommendations": []
        }
        
        # Analyze common patterns
        if len(similar_cases) >= 3:
            insights["common_patterns"].append("Multiple similar cases suggest potential pattern")
            insights["recommendations"].append("Consider preventive measures based on similar cases")
        
        return insights
    
    def cleanup_old_data(self, days_old: int = 90) -> Dict[str, Any]:
        """
        Cleanup old data from vector storage
        
        Args:
            days_old: Delete data older than this many days
            
        Returns:
            Cleanup results
        """
        try:
            # Cleanup Pinecone vectors
            pinecone_result = self.pinecone.cleanup_old_vectors(days_old)
            
            # Note: Firebase cleanup would need to be implemented based on requirements
            # For now, we just clean up vector data
            
            return {
                "pinecone_cleanup": pinecone_result,
                "cleanup_date": datetime.now().isoformat(),
                "days_old": days_old
            }
            
        except Exception as e:
            self.logger.error(f"Failed to cleanup old data: {str(e)}")
            return {"error": str(e)}