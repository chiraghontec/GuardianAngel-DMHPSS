#!/usr/bin/env python3
"""
Test script for Incident Evaluation Integration
Tests the complete Guardian Angel agent with incident evaluation system
"""

import asyncio
import json
from ai_agent.google_adk_agent import adk_guardian_agent

async def test_incident_evaluation():
    """Test the incident evaluation system with various scenarios"""
    
    # Test cases covering different risk levels
    test_cases = [
        {
            "name": "Crisis Situation",
            "message": "I can't take this anymore. I just want to end it all. Nobody would miss me.",
            "user_id": "test_user_crisis",
            "expected_risk": "HIGH"
        },
        {
            "name": "Academic Stress",
            "message": "I'm so overwhelmed with exams and assignments. I feel like I'm failing everything.",
            "user_id": "test_user_stress",
            "expected_risk": "MEDIUM"
        },
        {
            "name": "Social Isolation",
            "message": "I feel so lonely. Nobody wants to hang out with me and I'm always by myself.",
            "user_id": "test_user_lonely",
            "expected_risk": "MEDIUM"
        },
        {
            "name": "Recovery Pattern",
            "message": "I'm feeling much better today. The counseling sessions are really helping me.",
            "user_id": "test_user_recovery",
            "expected_risk": "RECOVERY"
        },
        {
            "name": "Normal Conversation",
            "message": "Hi, how are you doing today? I just wanted to check in.",
            "user_id": "test_user_normal",
            "expected_risk": "LOW"
        },
        {
            "name": "Burnout/Fatigue",
            "message": "I'm so tired all the time. I can't focus on anything and feel completely drained.",
            "user_id": "test_user_burnout",
            "expected_risk": "MEDIUM"
        }
    ]
    
    print("🧪 Testing Guardian Angel Incident Evaluation Integration")
    print("=" * 60)
    
    results = []
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📋 Test {i}: {test_case['name']}")
        print(f"📝 Message: {test_case['message']}")
        print(f"👤 User ID: {test_case['user_id']}")
        print(f"🎯 Expected Risk: {test_case['expected_risk']}")
        print("-" * 40)
        
        try:
            # Call the agent with incident evaluation
            response = await adk_guardian_agent.chat_with_health_context(
                message=test_case['message'],
                user_id=test_case['user_id'],
                session_id=f"test_session_{i}"
            )
            
            # Extract results
            agent_response = response.get('response', {}).get('text', 'No response')
            incident_assessment = response.get('context', {}).get('incident_assessment')
            response_guidance = response.get('context', {}).get('response_guidance', {})
            actions = response.get('response', {}).get('actions', [])
            
            print(f"🤖 Agent Response: {agent_response[:150]}...")
            
            if incident_assessment:
                print(f"📊 Risk Level: {incident_assessment.get('risk_level', 'Unknown')}")
                print(f"📈 Confidence: {incident_assessment.get('confidence_score', 0):.2f}")
                if incident_assessment.get('scenario_match'):
                    print(f"🎯 Scenario: {incident_assessment['scenario_match']}")
                print(f"⚠️ Escalation Required: {incident_assessment.get('escalation_required', False)}")
                print(f"🔧 Parameters Detected: {incident_assessment.get('detected_parameters', [])}")
            else:
                print("❌ No incident assessment found")
            
            if response_guidance:
                print(f"💡 Response Priority: {response_guidance.get('priority_level', 'standard')}")
                print(f"🔄 Follow-up Required: {response_guidance.get('follow_up_required', False)}")
            
            if actions:
                print(f"⚡ Actions Generated: {len(actions)}")
                for j, action in enumerate(actions[:3], 1):  # Show first 3 actions
                    print(f"   {j}. {action.get('type', 'Unknown')} - {action.get('priority', 'normal')}")
            
            results.append({
                "test_name": test_case['name'],
                "success": True,
                "risk_detected": incident_assessment.get('risk_level') if incident_assessment else 'Unknown',
                "expected_risk": test_case['expected_risk'],
                "confidence": incident_assessment.get('confidence_score', 0) if incident_assessment else 0,
                "actions_count": len(actions)
            })
            
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            results.append({
                "test_name": test_case['name'],
                "success": False,
                "error": str(e)
            })
        
        print("✅ Test completed")
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 INCIDENT EVALUATION TEST SUMMARY")
    print("=" * 60)
    
    successful_tests = [r for r in results if r.get('success', False)]
    failed_tests = [r for r in results if not r.get('success', False)]
    
    print(f"✅ Successful Tests: {len(successful_tests)}/{len(results)}")
    print(f"❌ Failed Tests: {len(failed_tests)}")
    
    if successful_tests:
        print("\n🎯 Risk Detection Accuracy:")
        for result in successful_tests:
            risk_match = "✅" if result['risk_detected'] == result['expected_risk'] else "⚠️"
            print(f"   {risk_match} {result['test_name']}: {result['risk_detected']} (expected: {result['expected_risk']})")
    
    if failed_tests:
        print("\n❌ Failed Tests:")
        for result in failed_tests:
            print(f"   • {result['test_name']}: {result.get('error', 'Unknown error')}")
    
    print(f"\n🧠 Average Confidence Score: {sum(r.get('confidence', 0) for r in successful_tests) / len(successful_tests):.2f}")
    print(f"⚡ Average Actions Generated: {sum(r.get('actions_count', 0) for r in successful_tests) / len(successful_tests):.1f}")
    
    return results

async def test_agent_status():
    """Test agent status and configuration"""
    print("\n🔍 Testing Agent Status...")
    
    try:
        status = adk_guardian_agent.get_agent_status()
        print(f"📊 Agent Status: {json.dumps(status, indent=2)}")
        
        config = adk_guardian_agent.get_adk_agent_config()
        print(f"⚙️ Agent Config: {json.dumps(config, indent=2)}")
        
    except Exception as e:
        print(f"❌ Error getting agent status: {str(e)}")

if __name__ == "__main__":
    async def main():
        print("🚀 Starting Guardian Angel Incident Evaluation Test Suite")
        print("🕐 This will test the complete incident evaluation integration")
        
        # Test agent status first
        await test_agent_status()
        
        # Run incident evaluation tests
        results = await test_incident_evaluation()
        
        print("\n🎉 Test suite completed!")
        print("Check the results above to verify incident evaluation is working correctly")
    
    asyncio.run(main())