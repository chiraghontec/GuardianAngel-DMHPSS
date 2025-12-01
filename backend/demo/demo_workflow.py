"""
Demo Data Generator and Workflow System for Guardian Angel
Creates realistic test scenarios for demonstration purposes
"""

import json
import random
from datetime import datetime, timedelta
from typing import Dict, List, Any
import uuid
from pathlib import Path

class DemoDataGenerator:
    """Generate realistic demo data for testing and presentations"""
    
    def __init__(self, output_dir: str = "demo_data"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Demo student profiles
        self.demo_students = [
            {"id": "STU001", "name": "Alex Johnson", "grade": "9", "age": 14},
            {"id": "STU002", "name": "Maya Patel", "grade": "10", "age": 15},
            {"id": "STU003", "name": "Jordan Smith", "grade": "11", "age": 16},
            {"id": "STU004", "name": "Sam Wilson", "grade": "9", "age": 14},
            {"id": "STU005", "name": "Taylor Brown", "grade": "10", "age": 15}
        ]
        
        # Demo scenarios
        self.scenarios = {
            "bullying": {
                "trigger_words": ["stop it", "leave me alone", "I'll tell", "you're hurting me"],
                "descriptions": [
                    "Verbal harassment during lunch break",
                    "Physical intimidation in hallway",
                    "Cyberbullying through social media",
                    "Group exclusion and social isolation"
                ],
                "locations": ["cafeteria", "hallway", "locker room", "classroom", "playground"]
            },
            "stress": {
                "trigger_words": ["can't handle this", "too much pressure", "I'm exhausted", "breaking down"],
                "descriptions": [
                    "Academic pressure during exam period",
                    "Social anxiety in group settings",
                    "Family issues affecting school performance",
                    "Overwhelming extracurricular commitments"
                ],
                "locations": ["library", "classroom", "counselor office", "study hall"]
            },
            "health": {
                "trigger_words": ["feeling sick", "can't breathe", "dizzy", "chest pain"],
                "descriptions": [
                    "Panic attack during presentation",
                    "Allergic reaction during lunch",
                    "Asthma episode during physical activity",
                    "Dehydration during hot weather"
                ],
                "locations": ["gym", "cafeteria", "nurse office", "outdoor area"]
            }
        }
    
    def generate_demo_incident(self, incident_type: str = None) -> Dict[str, Any]:
        """Generate a realistic demo incident"""
        if not incident_type:
            incident_type = random.choice(list(self.scenarios.keys()))
        
        student = random.choice(self.demo_students)
        scenario = self.scenarios[incident_type]
        
        # Generate timestamp (recent past for realism)
        base_time = datetime.now() - timedelta(days=random.randint(0, 7))
        timestamp = base_time.replace(
            hour=random.randint(8, 17),
            minute=random.randint(0, 59),
            second=random.randint(0, 59)
        )
        
        incident = {
            "id": str(uuid.uuid4()),
            "student_id": student["id"],
            "student_name": student["name"],
            "type": incident_type,
            "severity": random.choice(["low", "medium", "high"]),
            "timestamp": timestamp.isoformat(),
            "location": random.choice(scenario["locations"]),
            "description": random.choice(scenario["descriptions"]),
            "trigger_words": random.sample(scenario["trigger_words"], random.randint(1, 3)),
            "audio_available": random.choice([True, False]),
            "witnesses": random.randint(0, 3)
        }
        
        # Add audio transcription if available
        if incident["audio_available"]:
            incident["audio_transcription"] = self._generate_audio_transcription(incident_type, incident["trigger_words"])
            incident["audio_analysis"] = self._generate_audio_analysis(incident_type)
        
        return incident
    
    def _generate_audio_transcription(self, incident_type: str, trigger_words: List[str]) -> str:
        """Generate realistic audio transcription"""
        templates = {
            "bullying": [
                f"Hey, {random.choice(trigger_words)}! I said {random.choice(trigger_words)}. Why are you doing this to me? Please just stop.",
                f"No, don't do that. {random.choice(trigger_words)}. Someone help me please.",
                f"I don't want to fight. {random.choice(trigger_words)}. This isn't fair."
            ],
            "stress": [
                f"I {random.choice(trigger_words)}. This is all too much for me right now.",
                f"I feel like {random.choice(trigger_words)}. I need help with this situation.",
                f"Everything is {random.choice(trigger_words)} and I don't know what to do."
            ],
            "health": [
                f"I'm {random.choice(trigger_words)}. Something's wrong, I need help.",
                f"I {random.choice(trigger_words)}. Can someone please get the nurse?",
                f"Help, I'm {random.choice(trigger_words)}. I think I need medical attention."
            ]
        }
        
        return random.choice(templates.get(incident_type, ["Help me please."]))
    
    def _generate_audio_analysis(self, incident_type: str) -> Dict[str, Any]:
        """Generate realistic audio analysis results"""
        base_emotions = {
            "bullying": {"fear": 0.8, "anger": 0.6, "sadness": 0.7, "joy": 0.1, "surprise": 0.3},
            "stress": {"fear": 0.6, "anger": 0.3, "sadness": 0.8, "joy": 0.1, "surprise": 0.2},
            "health": {"fear": 0.9, "anger": 0.2, "sadness": 0.4, "joy": 0.0, "surprise": 0.7}
        }
        
        emotions = base_emotions.get(incident_type, {})
        
        return {
            "confidence": round(random.uniform(0.7, 0.95), 2),
            "sentiment": "negative",
            "emotions": emotions,
            "stress_indicators": random.randint(2, 5),
            "urgency_score": round(random.uniform(0.6, 0.9), 2)
        }
    
    def generate_health_data_batch(self, student_id: str, days: int = 30) -> List[Dict[str, Any]]:
        """Generate health data for a student over specified days"""
        health_data = []
        base_date = datetime.now() - timedelta(days=days)
        
        for day in range(days):
            date = base_date + timedelta(days=day)
            
            # Generate 3-5 data points per day
            for _ in range(random.randint(3, 5)):
                time_offset = timedelta(
                    hours=random.randint(7, 22),
                    minutes=random.randint(0, 59)
                )
                timestamp = date + time_offset
                
                # Generate realistic health metrics
                health_data.append({
                    "id": str(uuid.uuid4()),
                    "student_id": student_id,
                    "timestamp": timestamp.isoformat(),
                    "heart_rate": random.randint(60, 120),
                    "stress_level": round(random.uniform(1, 10), 1),
                    "activity_level": round(random.uniform(0, 10), 1),
                    "mood_score": round(random.uniform(1, 10), 1),
                    "sleep_hours": round(random.uniform(5, 10), 1),
                    "notes": random.choice([
                        "Feeling good today",
                        "A bit tired",
                        "Stressed about exams",
                        "Great workout session",
                        "Had trouble sleeping",
                        ""
                    ])
                })
        
        return health_data
    
    def generate_csv_data(self, filename: str = "demo_health_data.csv") -> str:
        """Generate CSV file with demo health data"""
        import csv
        
        csv_path = self.output_dir / filename
        
        with open(csv_path, 'w', newline='') as csvfile:
            fieldnames = [
                'student_id', 'timestamp', 'heart_rate', 'stress_level',
                'activity_level', 'mood_score', 'sleep_hours', 'notes'
            ]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            # Generate data for all demo students
            for student in self.demo_students:
                health_data = self.generate_health_data_batch(student["id"])
                for record in health_data:
                    # Remove 'id' field for CSV
                    csv_record = {k: v for k, v in record.items() if k != 'id'}
                    writer.writerow(csv_record)
        
        return str(csv_path)
    
    def create_demo_workflow(self) -> Dict[str, Any]:
        """Create a complete demo workflow with multiple incidents"""
        workflow = {
            "workflow_id": str(uuid.uuid4()),
            "created_at": datetime.now().isoformat(),
            "name": "Guardian Angel Demo Workflow",
            "description": "Comprehensive demonstration of the Guardian Angel system",
            "incidents": [],
            "students": self.demo_students,
            "timeline": []
        }
        
        # Generate 5-8 incidents across different types
        for _ in range(random.randint(5, 8)):
            incident = self.generate_demo_incident()
            workflow["incidents"].append(incident)
            
            # Add to timeline
            workflow["timeline"].append({
                "timestamp": incident["timestamp"],
                "event": f"{incident['type'].title()} incident detected",
                "student": incident["student_name"],
                "severity": incident["severity"],
                "location": incident["location"]
            })
        
        # Sort timeline by timestamp
        workflow["timeline"].sort(key=lambda x: x["timestamp"])
        
        # Save workflow
        workflow_path = self.output_dir / "demo_workflow.json"
        with open(workflow_path, 'w') as f:
            json.dump(workflow, f, indent=2)
        
        return workflow

class DemoWorkflowRunner:
    """Run demo workflows for presentations"""
    
    def __init__(self, demo_data_dir: str = "demo_data"):
        self.demo_data_dir = Path(demo_data_dir)
        self.current_workflow = None
        
    def load_workflow(self, workflow_file: str = "demo_workflow.json") -> Dict[str, Any]:
        """Load a demo workflow"""
        workflow_path = self.demo_data_dir / workflow_file
        
        if not workflow_path.exists():
            # Generate new workflow if none exists
            generator = DemoDataGenerator()
            workflow = generator.create_demo_workflow()
        else:
            with open(workflow_path, 'r') as f:
                workflow = json.load(f)
        
        self.current_workflow = workflow
        return workflow
    
    def simulate_real_time_monitoring(self) -> List[Dict[str, Any]]:
        """Simulate real-time monitoring alerts"""
        if not self.current_workflow:
            self.load_workflow()
        
        alerts = []
        current_time = datetime.now()
        
        for incident in self.current_workflow["incidents"]:
            # Simulate alerts happening "now" regardless of original timestamp
            alert = {
                "alert_id": str(uuid.uuid4()),
                "incident_id": incident["id"],
                "timestamp": current_time.isoformat(),
                "type": incident["type"],
                "severity": incident["severity"],
                "student_name": incident["student_name"],
                "location": incident["location"],
                "message": f"{incident['type'].title()} incident detected for {incident['student_name']} at {incident['location']}",
                "priority": self._calculate_priority(incident),
                "recipients": self._get_alert_recipients(incident),
                "status": "new"
            }
            alerts.append(alert)
            
            # Space out alerts by a few seconds for demo
            current_time += timedelta(seconds=random.randint(3, 10))
        
        return alerts
    
    def _calculate_priority(self, incident: Dict[str, Any]) -> str:
        """Calculate alert priority"""
        priority_map = {
            "low": "low",
            "medium": "medium", 
            "high": "high"
        }
        
        base_priority = priority_map.get(incident["severity"], "low")
        
        # Escalate if audio is available (more evidence)
        if incident.get("audio_available"):
            if base_priority == "low":
                return "medium"
            elif base_priority == "medium":
                return "high"
        
        return base_priority
    
    def _get_alert_recipients(self, incident: Dict[str, Any]) -> List[Dict[str, str]]:
        """Get alert recipients based on incident type and severity"""
        recipients = []
        
        # Always include counselor
        recipients.append({
            "role": "counselor",
            "name": "Dr. Sarah Wilson",
            "email": "s.wilson@school.edu"
        })
        
        # Include admin for medium/high severity
        if incident["severity"] in ["medium", "high"]:
            recipients.append({
                "role": "admin",
                "name": "Principal Martinez",
                "email": "principal@school.edu"
            })
        
        # Include parents for high severity or health incidents
        if incident["severity"] == "high" or incident["type"] == "health":
            recipients.append({
                "role": "parent",
                "name": f"Parent of {incident['student_name']}",
                "email": f"parent.{incident['student_id'].lower()}@email.com"
            })
        
        return recipients
    
    def generate_dashboard_metrics(self) -> Dict[str, Any]:
        """Generate dashboard metrics from workflow data"""
        if not self.current_workflow:
            self.load_workflow()
        
        incidents = self.current_workflow["incidents"]
        
        # Calculate metrics
        total_incidents = len(incidents)
        incident_types = {}
        severity_counts = {}
        
        for incident in incidents:
            incident_types[incident["type"]] = incident_types.get(incident["type"], 0) + 1
            severity_counts[incident["severity"]] = severity_counts.get(incident["severity"], 0) + 1
        
        # Generate trends data (last 7 days)
        trends_data = []
        for i in range(7):
            date = datetime.now() - timedelta(days=6-i)
            trends_data.append({
                "date": date.strftime("%Y-%m-%d"),
                "incidents": random.randint(0, 3),
                "stress_level": round(random.uniform(3, 8), 1),
                "mood_score": round(random.uniform(4, 9), 1)
            })
        
        return {
            "total_students": len(self.current_workflow["students"]),
            "total_incidents": total_incidents,
            "active_incidents": sum(1 for inc in incidents if inc["severity"] in ["medium", "high"]),
            "resolved_incidents": total_incidents - sum(1 for inc in incidents if inc["severity"] in ["medium", "high"]),
            "incident_types": incident_types,
            "severity_distribution": severity_counts,
            "avg_stress_level": round(random.uniform(4, 7), 1),
            "avg_mood_score": round(random.uniform(5, 8), 1),
            "alerts_sent_today": random.randint(3, 12),
            "trends_data": trends_data,
            "last_updated": datetime.now().isoformat()
        }

# Usage example and CLI interface
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "generate":
            generator = DemoDataGenerator()
            
            # Generate demo workflow
            workflow = generator.create_demo_workflow()
            print(f"Generated demo workflow with {len(workflow['incidents'])} incidents")
            
            # Generate CSV data
            csv_path = generator.generate_csv_data()
            print(f"Generated CSV data: {csv_path}")
            
        elif command == "run":
            runner = DemoWorkflowRunner()
            
            # Load workflow
            workflow = runner.load_workflow()
            print(f"Loaded workflow: {workflow['name']}")
            
            # Generate alerts
            alerts = runner.simulate_real_time_monitoring()
            print(f"Generated {len(alerts)} real-time alerts")
            
            # Generate dashboard metrics
            metrics = runner.generate_dashboard_metrics()
            print(f"Dashboard metrics: {metrics['total_incidents']} total incidents")
            
        else:
            print("Usage: python demo_workflow.py [generate|run]")
    else:
        print("Guardian Angel Demo System")
        print("Available commands:")
        print("  generate - Create demo data and workflows")
        print("  run      - Simulate real-time monitoring")