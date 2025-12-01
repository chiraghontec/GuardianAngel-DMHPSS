"""
Firebase configuration and integration for Guardian Angel
Handles Firestore database operations for structured data storage
"""

import os
import json
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging

try:
    import firebase_admin
    from firebase_admin import credentials, firestore
except ImportError:
    firebase_admin = None
    credentials = None
    firestore = None

class FirebaseHandler:
    """
    Handler for Firebase/Firestore operations
    """
    
    def __init__(self, credentials_path: str = None):
        self.credentials_path = credentials_path or os.getenv("FIREBASE_CREDENTIALS_PATH")
        self.db = None
        self.logger = self._setup_logging()
        
        if firebase_admin is None:
            self.logger.warning("Firebase admin SDK not available. Operations will be mocked.")
        else:
            self._initialize_firebase()
    
    def _setup_logging(self) -> logging.Logger:
        """Setup logging for Firebase handler"""
        logger = logging.getLogger("FirebaseHandler")
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        
        return logger
    
    def _initialize_firebase(self):
        """Initialize Firebase admin SDK"""
        try:
            if not self.credentials_path or not os.path.exists(self.credentials_path):
                self.logger.warning("Firebase credentials not found. Using mock operations.")
                return
            
            # Initialize Firebase app if not already initialized
            if not firebase_admin._apps:
                cred = credentials.Certificate(self.credentials_path)
                firebase_admin.initialize_app(cred)
            
            self.db = firestore.client()
            self.logger.info("Firebase initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize Firebase: {str(e)}")
            self.db = None
    
    def store_student_data(self, student_data: Dict[str, Any]) -> bool:
        """
        Store student profile data in Firestore
        
        Args:
            student_data: Student information dictionary
            
        Returns:
            Success status
        """
        try:
            if not self.db:
                self.logger.warning("Firebase not available, using mock storage")
                return True
            
            student_id = student_data.get("student_id")
            if not student_id:
                self.logger.error("Student ID is required")
                return False
            
            # Add timestamp
            student_data["created_at"] = datetime.now()
            student_data["updated_at"] = datetime.now()
            
            # Store in Firestore
            doc_ref = self.db.collection("students").document(student_id)
            doc_ref.set(student_data)
            
            self.logger.info(f"Stored student data for: {student_id}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to store student data: {str(e)}")
            return False
    
    def store_health_data(self, student_id: str, health_data: Dict[str, Any]) -> bool:
        """
        Store health data for a student
        
        Args:
            student_id: Student identifier
            health_data: Health metrics dictionary
            
        Returns:
            Success status
        """
        try:
            if not self.db:
                self.logger.warning("Firebase not available, using mock storage")
                return True
            
            # Add metadata
            health_record = {
                "student_id": student_id,
                "data": health_data,
                "recorded_at": datetime.now(),
                "data_source": health_data.get("source", "manual")
            }
            
            # Store in Firestore
            doc_ref = self.db.collection("health_data").add(health_record)
            
            self.logger.info(f"Stored health data for student: {student_id}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to store health data: {str(e)}")
            return False
    
    def store_incident(self, incident_data: Dict[str, Any]) -> bool:
        """
        Store bullying incident data
        
        Args:
            incident_data: Incident information dictionary
            
        Returns:
            Success status
        """
        try:
            if not self.db:
                self.logger.warning("Firebase not available, using mock storage")
                return True
            
            incident_id = incident_data.get("incident_id")
            if not incident_id:
                incident_id = f"INC_{datetime.now().strftime('%d%m%y_%H%M%S')}"
                incident_data["incident_id"] = incident_id
            
            # Add timestamp
            incident_data["created_at"] = datetime.now()
            
            # Store in Firestore
            doc_ref = self.db.collection("incidents").document(incident_id)
            doc_ref.set(incident_data)
            
            self.logger.info(f"Stored incident: {incident_id}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to store incident: {str(e)}")
            return False
    
    def get_student_data(self, student_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve student profile data
        
        Args:
            student_id: Student identifier
            
        Returns:
            Student data dictionary or None
        """
        try:
            if not self.db:
                # Return mock data for demo
                return self._get_mock_student_data(student_id)
            
            doc_ref = self.db.collection("students").document(student_id)
            doc = doc_ref.get()
            
            if doc.exists:
                return doc.to_dict()
            else:
                self.logger.warning(f"Student not found: {student_id}")
                return None
                
        except Exception as e:
            self.logger.error(f"Failed to get student data: {str(e)}")
            return None
    
    def get_health_data(self, student_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Retrieve health data for a student
        
        Args:
            student_id: Student identifier
            limit: Maximum number of records to return
            
        Returns:
            List of health data records
        """
        try:
            if not self.db:
                # Return mock data for demo
                return self._get_mock_health_data(student_id, limit)
            
            query = (self.db.collection("health_data")
                    .where("student_id", "==", student_id)
                    .order_by("recorded_at", direction=firestore.Query.DESCENDING)
                    .limit(limit))
            
            docs = query.stream()
            health_records = []
            
            for doc in docs:
                record = doc.to_dict()
                record["id"] = doc.id
                health_records.append(record)
            
            return health_records
            
        except Exception as e:
            self.logger.error(f"Failed to get health data: {str(e)}")
            return []
    
    def get_incidents(self, student_id: str = None, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Retrieve incident records
        
        Args:
            student_id: Optional student filter
            limit: Maximum number of records to return
            
        Returns:
            List of incident records
        """
        try:
            if not self.db:
                # Return mock data for demo
                return self._get_mock_incidents(student_id, limit)
            
            query = self.db.collection("incidents")
            
            if student_id:
                query = query.where("student_id", "==", student_id)
            
            query = query.order_by("created_at", direction=firestore.Query.DESCENDING).limit(limit)
            
            docs = query.stream()
            incidents = []
            
            for doc in docs:
                incident = doc.to_dict()
                incident["id"] = doc.id
                incidents.append(incident)
            
            return incidents
            
        except Exception as e:
            self.logger.error(f"Failed to get incidents: {str(e)}")
            return []
    
    def update_incident_status(self, incident_id: str, status: str, notes: str = "") -> bool:
        """
        Update incident status
        
        Args:
            incident_id: Incident identifier
            status: New status
            notes: Optional notes
            
        Returns:
            Success status
        """
        try:
            if not self.db:
                self.logger.warning("Firebase not available, using mock update")
                return True
            
            doc_ref = self.db.collection("incidents").document(incident_id)
            doc_ref.update({
                "status": status,
                "status_notes": notes,
                "updated_at": datetime.now()
            })
            
            self.logger.info(f"Updated incident {incident_id} status to: {status}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to update incident status: {str(e)}")
            return False
    
    def _get_mock_student_data(self, student_id: str) -> Dict[str, Any]:
        """Generate mock student data for demo"""
        return {
            "student_id": student_id,
            "name": f"Student {student_id}",
            "grade": "10",
            "institution": "Demo High School",
            "parent_contact": "+1234567890",
            "counselor_assigned": "Dr. Smith",
            "created_at": datetime.now(),
            "mock": True
        }
    
    def _get_mock_health_data(self, student_id: str, limit: int) -> List[Dict[str, Any]]:
        """Generate mock health data for demo"""
        import random
        
        records = []
        for i in range(min(limit, 10)):
            record = {
                "id": f"health_{i}",
                "student_id": student_id,
                "data": {
                    "heart_rate": random.randint(60, 100),
                    "steps": random.randint(5000, 12000),
                    "calories_burned": random.randint(200, 800),
                    "sleep_hours": round(random.uniform(6, 9), 1),
                    "stress_level": random.choice(["low", "medium", "high"])
                },
                "recorded_at": datetime.now(),
                "mock": True
            }
            records.append(record)
        
        return records
    
    def _get_mock_incidents(self, student_id: str, limit: int) -> List[Dict[str, Any]]:
        """Generate mock incident data for demo"""
        incidents = []
        
        if student_id:
            incidents.append({
                "id": "inc_001",
                "incident_id": "INC_001",
                "student_id": student_id,
                "severity": "medium",
                "status": "detected",
                "description": "Potential bullying language detected in audio",
                "triggers": ["stupid", "loser"],
                "created_at": datetime.now(),
                "mock": True
            })
        
        return incidents[:limit]