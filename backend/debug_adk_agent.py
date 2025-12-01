#!/usr/bin/env python3
"""
Debug script to test ADK Web agent health data access
"""

import os
import sys
import asyncio
from pathlib import Path

# Add the current directory to the path
sys.path.append(str(Path(__file__).parent))

# Import the agent
from agent import GuardianAngel

async def test_adk_agent():
    print("🧪 Testing ADK Web Agent Health Data Access")
    print("=" * 60)
    
    # Create agent instance
    agent = GuardianAngel()
    print(f"✅ Agent created: {agent.name}")
    
    # Test health data queries
    test_queries = [
        "what does my sleep time from last week look like?",
        "show me my activity data",
        "what's my heart rate been like?",
        "can you give me an overview of my health data?"
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n📋 Test {i}: {query}")
        print("-" * 50)
        
        try:
            # Use a test user context
            context = {"user_id": "user_demo_123"}
            response = await agent.chat(query, context)
            
            print(f"🤖 Response: {response[:200]}...")
            
            # Check if response contains health data
            health_indicators = ["sleep", "steps", "heart rate", "bpm", "hours", "calories"]
            has_health_data = any(indicator in response.lower() for indicator in health_indicators)
            
            if has_health_data:
                print("✅ Health data found in response")
            else:
                print("❌ No health data found in response")
                
        except Exception as e:
            print(f"❌ Error: {e}")
    
    print("\n" + "=" * 60)
    print("🏁 ADK Web Agent Test Complete")

if __name__ == "__main__":
    asyncio.run(test_adk_agent())