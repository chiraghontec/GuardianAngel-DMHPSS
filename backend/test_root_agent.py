#!/usr/bin/env python3
"""
Test script to debug ADK Web health data access
"""

import asyncio
import sys
import os
from pathlib import Path

# Add the current directory to the path
sys.path.append(str(Path(__file__).parent))

async def test_root_agent():
    print("🧪 Testing ADK Web Root Agent Health Data Access")
    print("=" * 60)
    
    # Import the root agent (same as ADK Web uses)
    from ai_agent.root_agent import root_agent
    
    print(f"✅ Root agent loaded: {root_agent.name}")
    
    # Test health data queries that the user tried
    test_queries = [
        "can you access to my health data?",
        "my health records say about my sleep time?",
        "what does my sleep data look like?",
        "show me my activity data from this week"
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n📋 Test {i}: {query}")
        print("-" * 50)
        
        try:
            # Simulate ADK Web context
            context = {"user_id": "user_demo_123"}
            response = await root_agent.run(query, context)
            
            print(f"🤖 Response: {response[:300]}...")
            
            # Check if response contains health data
            health_indicators = [
                "sleep", "steps", "heart rate", "bpm", "hours", "calories",
                "7.3", "9,851", "71", "health data", "vector database"
            ]
            has_health_data = any(indicator in response.lower() for indicator in health_indicators)
            
            if has_health_data:
                print("✅ Health data found in response")
            else:
                print("❌ No health data found in response")
                print("🔍 Response suggests privacy/access restrictions")
                
        except Exception as e:
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("🏁 Root Agent Test Complete")

if __name__ == "__main__":
    asyncio.run(test_root_agent())