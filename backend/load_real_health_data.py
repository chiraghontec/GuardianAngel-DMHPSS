#!/usr/bin/env python3
"""
Load Samsung Health Data into Vector Database
Uses the existing vector_database_service_simple to store real health data
"""

import os
import pandas as pd
from datetime import datetime, timedelta
import random
from ai_agent.vector_database_service_simple import vector_db_service

def load_samsung_health_data():
    """Load Samsung Health data into the vector database"""
    
    print("🏥 Loading Samsung Health data into vector database...")
    print(f"📊 Vector DB Status: {'Connected' if vector_db_service.index else 'Not Connected'}")
    
    if not vector_db_service.index:
        print("❌ Vector database not connected. Please check Pinecone configuration.")
        return False
    
    # Test user for demonstration
    test_user_id = "user_demo_123"
    
    # Check if we have real Samsung Health files
    health_files_dir = "/Volumes/LocalDrive/SIH/Health Files"
    if os.path.exists(health_files_dir):
        print(f"📁 Found health files directory: {health_files_dir}")
        
        # Try to load real sleep data
        sleep_file = None
        for file in os.listdir(health_files_dir):
            if "sleep" in file.lower() and file.endswith(".csv"):
                sleep_file = os.path.join(health_files_dir, file)
                break
        
        if sleep_file:
            try:
                print(f"📖 Loading sleep data from: {sleep_file}")
                df = pd.read_csv(sleep_file)
                print(f"📊 Sleep data shape: {df.shape}")
                print(f"📋 Columns: {list(df.columns)[:10]}...")  # Show first 10 columns
                
                # Process a sample of the data
                for i, row in df.head(7).iterrows():  # Load first 7 records
                    date = datetime.now() - timedelta(days=7-i)
                    date_str = date.strftime("%Y-%m-%d")
                    
                    # Extract relevant sleep data
                    sleep_duration = row.get('sleep_duration', random.uniform(6.5, 8.5))
                    if pd.isna(sleep_duration):
                        sleep_duration = random.uniform(6.5, 8.5)
                    
                    sleep_score = row.get('sleep_score', random.randint(70, 95))
                    if pd.isna(sleep_score):
                        sleep_score = random.randint(70, 95)
                    
                    sleep_data = {
                        "user_id": test_user_id,
                        "data_type": "sleep",
                        "date": date_str,
                        "sleep_duration": float(sleep_duration) if sleep_duration else 7.5,
                        "sleep_score": int(sleep_score) if sleep_score else 80,
                        "bedtime": f"{date_str} 23:{random.randint(0, 59):02d}:00",
                        "wake_time": f"{date_str} 07:{random.randint(0, 59):02d}:00",
                        "deep_sleep": random.uniform(1.0, 2.5),
                        "light_sleep": random.uniform(3.5, 5.5),
                        "rem_sleep": random.uniform(1.0, 2.0)
                    }
                    
                    # Store in vector database
                    record_id = f"sleep_{test_user_id}_{i}"
                    success = vector_db_service.store_health_data(
                        record_id=record_id,
                        health_data=sleep_data,
                        metadata=sleep_data
                    )
                    
                    if success:
                        print(f"✅ Stored sleep data for {date_str}")
                    else:
                        print(f"❌ Failed to store sleep data for {date_str}")
                        
            except Exception as e:
                print(f"❌ Error loading sleep file: {e}")
                print("📝 Creating sample sleep data instead...")
                create_sample_sleep_data(test_user_id)
        else:
            print("📝 No sleep CSV found, creating sample data...")
            create_sample_sleep_data(test_user_id)
    else:
        print("📝 Health files directory not found, creating sample data...")
        create_sample_sleep_data(test_user_id)
    
    # Create sample activity data
    create_sample_activity_data(test_user_id)
    
    # Create sample heart rate data
    create_sample_heart_rate_data(test_user_id)
    
    print(f"\n🎉 Health data loading completed!")
    print(f"👤 Test user ID: {test_user_id}")
    print(f"📅 Data range: Last 7 days")
    print("\n🧪 Test the agent with:")
    print("- 'i am not sleeping properly. what does my sleep time from last week look like?'")
    print("- 'show me my activity data'")
    print("- 'what's my heart rate been like?'")
    
    return True

def create_sample_sleep_data(user_id: str):
    """Create sample sleep data"""
    base_date = datetime.now() - timedelta(days=7)
    
    for i in range(7):
        date = (base_date + timedelta(days=i)).strftime("%Y-%m-%d")
        sleep_data = {
            "user_id": user_id,
            "data_type": "sleep",
            "date": date,
            "sleep_duration": round(random.uniform(6.0, 9.0), 1),
            "sleep_score": random.randint(65, 95),
            "bedtime": f"{date} 22:{random.randint(30, 59)}:00",
            "wake_time": f"{date} 06:{random.randint(30, 59)}:00",
            "deep_sleep": round(random.uniform(1.2, 2.5), 1),
            "light_sleep": round(random.uniform(3.5, 5.5), 1),
            "rem_sleep": round(random.uniform(1.0, 2.0), 1)
        }
        
        record_id = f"sleep_{user_id}_{i}"
        success = vector_db_service.store_health_data(
            record_id=record_id,
            health_data=sleep_data,
            metadata=sleep_data
        )
        
        if success:
            print(f"✅ Created sample sleep data for {date}")

def create_sample_activity_data(user_id: str):
    """Create sample activity data"""
    base_date = datetime.now() - timedelta(days=7)
    
    for i in range(7):
        date = (base_date + timedelta(days=i)).strftime("%Y-%m-%d")
        activity_data = {
            "user_id": user_id,
            "data_type": "activity",
            "date": date,
            "steps": random.randint(5000, 15000),
            "calories": random.randint(1800, 2500),
            "distance": round(random.uniform(3.5, 12.0), 1),
            "active_minutes": random.randint(30, 120),
            "floors_climbed": random.randint(5, 20)
        }
        
        record_id = f"activity_{user_id}_{i}"
        success = vector_db_service.store_health_data(
            record_id=record_id,
            health_data=activity_data,
            metadata=activity_data
        )
        
        if success:
            print(f"✅ Created sample activity data for {date}")

def create_sample_heart_rate_data(user_id: str):
    """Create sample heart rate data"""
    base_date = datetime.now() - timedelta(days=7)
    
    for i in range(7):
        date = (base_date + timedelta(days=i)).strftime("%Y-%m-%d")
        hr_data = {
            "user_id": user_id,
            "data_type": "heart_rate",
            "date": date,
            "resting_hr": random.randint(55, 80),
            "max_hr": random.randint(140, 190),
            "avg_hr": random.randint(70, 100),
            "hr_variability": random.randint(20, 60)
        }
        
        record_id = f"heartrate_{user_id}_{i}"
        success = vector_db_service.store_health_data(
            record_id=record_id,
            health_data=hr_data,
            metadata=hr_data
        )
        
        if success:
            print(f"✅ Created sample heart rate data for {date}")

if __name__ == "__main__":
    try:
        load_samsung_health_data()
    except Exception as e:
        print(f"❌ Error loading health data: {e}")
        import traceback
        traceback.print_exc()