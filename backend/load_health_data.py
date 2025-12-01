#!/usr/bin/env python3
"""
Samsung Health Data Loader for Vector Database
Loads sleep, activity, and heart rate data for testing agent health access
"""

import pandas as pd
import json
from datetime import datetime, timedelta
import random
from ai_agent.pinecone_handler import PineconeHandler

def load_sample_health_data():
    """Load sample health data into Pinecone for testing"""
    
    # Initialize Pinecone
    pinecone_handler = PineconeHandler()
    
    # Sample user ID for testing
    test_user_id = "test_user_health"
    
    # Generate sample sleep data for last 7 days
    sleep_data = []
    base_date = datetime.now() - timedelta(days=7)
    
    for i in range(7):
        date = (base_date + timedelta(days=i)).strftime("%Y-%m-%d")
        sleep_record = {
            "id": f"sleep_{test_user_id}_{i}",
            "user_id": test_user_id,
            "data_type": "sleep",
            "date": date,
            "sleep_duration": round(random.uniform(6.5, 8.5), 1),  # Hours
            "sleep_score": random.randint(65, 95),
            "deep_sleep": round(random.uniform(1.2, 2.1), 1),
            "light_sleep": round(random.uniform(4.5, 6.0), 1),
            "rem_sleep": round(random.uniform(1.0, 1.8), 1),
            "bedtime": f"{date} 23:{random.randint(15, 45)}:00",
            "wake_time": f"{date} 07:{random.randint(0, 30)}:00"
        }
        sleep_data.append(sleep_record)
    
    # Generate sample activity data for last 7 days
    activity_data = []
    for i in range(7):
        date = (base_date + timedelta(days=i)).strftime("%Y-%m-%d")
        activity_record = {
            "id": f"activity_{test_user_id}_{i}",
            "user_id": test_user_id,
            "data_type": "activity",
            "date": date,
            "steps": random.randint(6000, 12000),
            "calories": random.randint(2000, 2800),
            "distance": round(random.uniform(4.5, 9.2), 1),  # km
            "active_minutes": random.randint(45, 120),
            "floors_climbed": random.randint(8, 25)
        }
        activity_data.append(activity_record)
    
    # Generate sample heart rate data for last 7 days
    hr_data = []
    for i in range(7):
        date = (base_date + timedelta(days=i)).strftime("%Y-%m-%d")
        hr_record = {
            "id": f"heartrate_{test_user_id}_{i}",
            "user_id": test_user_id,
            "data_type": "heart_rate",
            "date": date,
            "resting_hr": random.randint(58, 78),
            "max_hr": random.randint(140, 180),
            "avg_hr": random.randint(70, 95),
            "hr_variability": random.randint(25, 60)
        }
        hr_data.append(hr_record)
    
    print("📊 Loading sample health data into vector database...")
    
    # Store all data in Pinecone
    all_data = sleep_data + activity_data + hr_data
    
    for record in all_data:
        try:
            # Create a text representation for embedding
            if record["data_type"] == "sleep":
                text = f"Sleep data for {record['date']}: {record['sleep_duration']} hours, score {record['sleep_score']}, deep sleep {record['deep_sleep']} hours"
            elif record["data_type"] == "activity":
                text = f"Activity data for {record['date']}: {record['steps']} steps, {record['calories']} calories, {record['distance']}km distance"
            elif record["data_type"] == "heart_rate":
                text = f"Heart rate data for {record['date']}: resting {record['resting_hr']} bpm, max {record['max_hr']} bpm, average {record['avg_hr']} bpm"
            
            # Store in vector database
            success = pinecone_handler.store_health_data(
                health_id=record["id"],
                health_data=record,
                metadata=record
            )
            
            if success:
                print(f"✅ Stored {record['data_type']} data for {record['date']}")
            else:
                print(f"❌ Failed to store {record['data_type']} data for {record['date']}")
                
        except Exception as e:
            print(f"❌ Error storing {record['id']}: {e}")
    
    print(f"\n🎉 Completed loading {len(all_data)} health records")
    print(f"📋 Data types: {len(sleep_data)} sleep, {len(activity_data)} activity, {len(hr_data)} heart rate")
    print(f"👤 Test user ID: {test_user_id}")
    print("\nYou can now test health data queries with:")
    print(f"- 'i am not sleeping properly. what does my sleep time from last week look like?'")
    print(f"- 'show me my activity data'")
    print(f"- 'what's my heart rate been like?'")

if __name__ == "__main__":
    try:
        load_sample_health_data()
    except Exception as e:
        print(f"❌ Error loading health data: {e}")
        print("Make sure Pinecone is properly configured and accessible.")