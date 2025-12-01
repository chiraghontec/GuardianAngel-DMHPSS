#!/usr/bin/env python3
"""
Test Health Data Retrieval in Guardian Angel Agent
Tests if the agent can properly access and present health data from vector database
"""

import asyncio
from ai_agent.google_adk_agent import adk_guardian_agent

async def test_health_data_access():
    """Test health data retrieval functionality"""
    
    print("🧪 Testing Guardian Angel Health Data Access")
    print("=" * 60)
    
    # Test user ID (matches the loaded data)
    test_user_id = "user_demo_123"
    
    test_queries = [
        {
            "name": "Sleep Data Query",
            "message": "i am not sleeping properly. what does my sleep time from last week look like?",
            "expected_data": "sleep"
        },
        {
            "name": "Activity Data Query", 
            "message": "show me my activity data from this week",
            "expected_data": "activity"
        },
        {
            "name": "Heart Rate Query",
            "message": "what's my heart rate been like recently?",
            "expected_data": "heart_rate"
        },
        {
            "name": "General Health Query",
            "message": "can you give me an overview of my health data?",
            "expected_data": "general"
        }
    ]
    
    for i, test in enumerate(test_queries, 1):
        print(f"\n📋 Test {i}: {test['name']}")
        print(f"💬 Query: {test['message']}")
        print(f"🎯 Expected: {test['expected_data']} data")
        print("-" * 50)
        
        try:
            # Test the agent's health context retrieval
            response = await adk_guardian_agent.chat_with_health_context(
                message=test['message'],
                user_id=test_user_id,
                session_id=f"test_health_{i}"
            )
            
            # Extract response details
            agent_message = response.get('response', {}).get('text', 'No response')
            health_context = response.get('context', {}).get('health_insights', {})
            
            print(f"🤖 Agent Response: {agent_message[:200]}...")
            
            # Check health context
            health_assessment = health_context.get('health_assessment', {})
            data_available = health_assessment.get('data_availability', False)
            
            print(f"📊 Data Available: {data_available}")
            
            if data_available:
                print(f"🔍 Health Records Found: {health_assessment.get('total_health_records', 0)}")
                
                # Check specific data types
                sleep_data = health_context.get('sleep_data', {})
                activity_data = health_context.get('activity_data', {})
                hr_data = health_context.get('heart_rate_data', {})
                
                if sleep_data.get('total_records', 0) > 0:
                    print(f"😴 Sleep Records: {sleep_data['total_records']}, Avg Duration: {sleep_data.get('avg_duration', 0):.1f}h")
                
                if activity_data.get('total_records', 0) > 0:
                    print(f"🏃 Activity Records: {activity_data['total_records']}, Avg Steps: {activity_data.get('avg_steps', 0):,.0f}")
                
                if hr_data.get('total_records', 0) > 0:
                    print(f"❤️ Heart Rate Records: {hr_data['total_records']}, Avg Resting HR: {hr_data.get('avg_resting_hr', 0):.0f} bpm")
                
                # Check if the response mentions specific data
                response_lower = agent_message.lower()
                if test['expected_data'] == 'sleep' and any(word in response_lower for word in ['sleep', 'hours', 'duration']):
                    print("✅ Sleep data correctly referenced in response")
                elif test['expected_data'] == 'activity' and any(word in response_lower for word in ['steps', 'activity', 'exercise']):
                    print("✅ Activity data correctly referenced in response")
                elif test['expected_data'] == 'heart_rate' and any(word in response_lower for word in ['heart rate', 'bpm', 'resting']):
                    print("✅ Heart rate data correctly referenced in response")
                elif test['expected_data'] == 'general' and any(word in response_lower for word in ['health', 'score', 'overview']):
                    print("✅ General health data correctly referenced in response")
                else:
                    print("⚠️ Expected data type not clearly referenced in response")
            else:
                print("❌ No health data available - check vector database connection")
            
            print("✅ Test completed")
            
        except Exception as e:
            print(f"❌ Error in test: {str(e)}")
    
    print("\n" + "=" * 60)
    print("🏁 Health Data Access Test Summary")
    print("=" * 60)
    print("If all tests show 'Data Available: True', the integration is working!")
    print("The agent should now be able to access and present health data.")

async def test_vector_db_direct():
    """Test direct vector database access"""
    print("\n🔍 Testing Direct Vector Database Access")
    print("-" * 40)
    
    try:
        from ai_agent.vector_database_service_simple import vector_db_service
        
        if vector_db_service.index:
            # Get index stats
            stats = vector_db_service.index.describe_index_stats()
            print(f"📊 Vector Count: {stats.get('total_vector_count', 0)}")
            print(f"📏 Dimension: {stats.get('dimension', 0)}")
            
            # Try a direct query
            query_embedding = vector_db_service._generate_embedding("health data user_demo_123")
            results = vector_db_service.index.query(
                vector=query_embedding,
                top_k=5,
                include_metadata=True,
                filter={"type": "health_data", "user_id": "user_demo_123"}
            )
            
            print(f"🔍 Direct Query Results: {len(results.matches)} matches")
            for i, match in enumerate(results.matches[:3], 1):
                metadata = match.metadata
                print(f"   {i}. {metadata.get('data_type', 'unknown')} - {metadata.get('date', 'unknown')}")
            
            print("✅ Direct vector database access working")
        else:
            print("❌ Vector database not connected")
            
    except Exception as e:
        print(f"❌ Error testing direct access: {e}")

if __name__ == "__main__":
    async def main():
        await test_vector_db_direct()
        await test_health_data_access()
    
    asyncio.run(main())