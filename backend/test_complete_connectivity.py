#!/usr/bin/env python3
"""
Comprehensive connectivity test for Guardian Angel system
Tests the full flow: root_agent -> google_adk_agent -> vector_database -> health_data
"""

import asyncio
import sys
import os
from pathlib import Path

# Add the current directory to the path
sys.path.append(str(Path(__file__).parent))

async def test_complete_connectivity():
    print("🔗 Guardian Angel Complete Connectivity Test")
    print("=" * 80)
    
    # Test 1: Import and initialize root agent
    print("\n📋 Test 1: Root Agent Import and Initialization")
    print("-" * 50)
    try:
        from ai_agent.root_agent import root_agent
        print(f"✅ Root agent imported: {root_agent.name}")
        print(f"📝 Description: {root_agent.description}")
    except Exception as e:
        print(f"❌ Root agent import failed: {e}")
        return False
    
    # Test 2: Check google_adk_agent availability
    print("\n📋 Test 2: Google ADK Agent Connectivity")
    print("-" * 50)
    try:
        from ai_agent.google_adk_agent import adk_guardian_agent
        print(f"✅ Google ADK agent available: {type(adk_guardian_agent).__name__}")
        
        # Check if required method exists
        if hasattr(adk_guardian_agent, 'chat_with_health_context'):
            print("✅ chat_with_health_context method available")
        else:
            print("❌ chat_with_health_context method missing")
            return False
            
    except Exception as e:
        print(f"❌ Google ADK agent import failed: {e}")
        return False
    
    # Test 3: Check vector database connectivity
    print("\n📋 Test 3: Vector Database Connectivity")
    print("-" * 50)
    try:
        from ai_agent.vector_database_service_simple import vector_db_service
        
        if vector_db_service and vector_db_service.index:
            print("✅ Vector database service connected")
            
            # Check if we can query the database
            stats = vector_db_service.index.describe_index_stats()
            print(f"📊 Vector count: {stats.total_vector_count}")
            print(f"📏 Dimension: {stats.dimension}")
            
            # Test health data query
            if stats.total_vector_count > 0:
                query_embedding = vector_db_service._generate_embedding("health data test")
                results = vector_db_service.index.query(
                    vector=query_embedding,
                    top_k=5,
                    include_metadata=True,
                    filter={"type": "health_data"}
                )
                print(f"🔍 Health data query test: {len(results.matches)} matches found")
                
                if results.matches:
                    print("✅ Health data accessible from vector database")
                    sample_metadata = results.matches[0].metadata
                    print(f"📋 Sample record type: {sample_metadata.get('data_type', 'unknown')}")
                else:
                    print("⚠️ No health data found in vector database")
            else:
                print("⚠️ Vector database is empty")
                
        else:
            print("❌ Vector database service not connected")
            return False
            
    except Exception as e:
        print(f"❌ Vector database test failed: {e}")
        return False
    
    # Test 4: End-to-end health data access through root agent
    print("\n📋 Test 4: End-to-End Health Data Access")
    print("-" * 50)
    
    test_queries = [
        ("can you access my health data?", "health overview"),
        ("what does my sleep time look like?", "sleep data"),
        ("show me my activity data", "activity data"),
        ("what's my heart rate been like?", "heart rate data")
    ]
    
    success_count = 0
    
    for query, expected_data in test_queries:
        print(f"\n🧪 Testing: '{query}'")
        print(f"   Expected: {expected_data}")
        
        try:
            # Test the full flow through root agent
            context = {"user_id": "user_demo_123"}
            response = await root_agent.run(query, context)
            
            # Check if response contains relevant health data
            health_indicators = [
                "sleep", "steps", "heart rate", "bpm", "hours", "calories",
                "7.3", "9,851", "71", "health data", "overview", "activity"
            ]
            
            has_health_data = any(indicator.lower() in response.lower() for indicator in health_indicators)
            
            if has_health_data:
                print(f"   ✅ Success: Health data found in response")
                print(f"   📝 Response preview: {response[:100]}...")
                success_count += 1
            else:
                print(f"   ❌ Failed: No health data in response")
                print(f"   📝 Response: {response[:200]}...")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    # Test 5: Check if data flows through correctly
    print("\n📋 Test 5: Data Flow Verification")
    print("-" * 50)
    
    try:
        # Direct test of the google_adk_agent health context method
        health_context = await adk_guardian_agent._get_user_health_context("user_demo_123")
        
        if health_context and health_context.get("health_assessment", {}).get("data_availability"):
            print("✅ Health context retrieval working")
            assessment = health_context["health_assessment"]
            print(f"📊 Total health records: {assessment.get('total_health_records', 0)}")
            print(f"💯 Overall health score: {assessment.get('overall_score', 0)}")
            
            # Check data categories
            if health_context.get("sleep_data", {}).get("total_records", 0) > 0:
                print(f"😴 Sleep records: {health_context['sleep_data']['total_records']}")
                print(f"⏰ Avg sleep duration: {health_context['sleep_data'].get('avg_duration', 0):.1f}h")
            
            if health_context.get("activity_data", {}).get("total_records", 0) > 0:
                print(f"🏃 Activity records: {health_context['activity_data']['total_records']}")
                print(f"👣 Avg daily steps: {health_context['activity_data'].get('avg_steps', 0):,.0f}")
            
            if health_context.get("heart_rate_data", {}).get("total_records", 0) > 0:
                print(f"❤️ Heart rate records: {health_context['heart_rate_data']['total_records']}")
                print(f"💓 Avg resting HR: {health_context['heart_rate_data'].get('avg_resting_hr', 0):.0f} bpm")
                
        else:
            print("❌ Health context retrieval failed or no data available")
            return False
            
    except Exception as e:
        print(f"❌ Data flow verification failed: {e}")
        return False
    
    # Summary
    print("\n" + "=" * 80)
    print("🏁 Connectivity Test Summary")
    print("=" * 80)
    
    if success_count >= 3:  # At least 3 out of 4 health queries should work
        print("✅ CONNECTIVITY STATUS: FULLY OPERATIONAL")
        print(f"📊 Health query success rate: {success_count}/4 ({success_count/4*100:.0f}%)")
        print("🔗 Complete flow verified: root_agent → google_adk_agent → vector_database → health_data")
        return True
    else:
        print("⚠️ CONNECTIVITY STATUS: PARTIAL ISSUES DETECTED")
        print(f"📊 Health query success rate: {success_count}/4 ({success_count/4*100:.0f}%)")
        print("🔧 Some health data queries may not be working properly")
        return False

if __name__ == "__main__":
    asyncio.run(test_complete_connectivity())