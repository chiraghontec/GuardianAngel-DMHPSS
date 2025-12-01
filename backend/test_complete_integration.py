#!/usr/bin/env python3
"""
Guardian Angel Complete Integration Test Script
Tests all components: Audio processing, Health data vectorization, AI agent, and Google ADK
"""

import os
import sys
import json
import asyncio
import tempfile
import requests
from datetime import datetime
from typing import Dict, Any

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import our components for direct testing
try:
    from ai_agent.google_adk_agent import adk_guardian_agent
    from ai_agent.csv_health_vectorizer import health_data_vectorizer
    from ai_agent.vector_database_service_simple import vector_db_service
    COMPONENTS_AVAILABLE = True
    print("✅ All AI components imported successfully")
except ImportError as e:
    print(f"❌ Error importing components: {e}")
    COMPONENTS_AVAILABLE = False

class GuardianAngelIntegrationTester:
    """Complete integration testing for Guardian Angel system"""
    
    def __init__(self, base_url: str = "http://127.0.0.1:8000"):
        self.base_url = base_url
        self.test_user_id = f"test_user_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.test_results = {}
        
    def print_header(self, title: str):
        """Print formatted test section header"""
        print("\n" + "="*60)
        print(f"🧪 {title}")
        print("="*60)
        
    def print_result(self, test_name: str, success: bool, details: str = ""):
        """Print formatted test result"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
        if details:
            print(f"   └─ {details}")
            
    async def test_direct_components(self):
        """Test components directly (not through API)"""
        self.print_header("Direct Component Testing")
        
        if not COMPONENTS_AVAILABLE:
            self.print_result("Component Import", False, "Required components not available")
            return
            
        # Test 1: Google ADK Agent
        try:
            response = await adk_guardian_agent.process_user_message(
                message="Hello, I'm feeling a bit anxious today",
                user_id=self.test_user_id
            )
            self.print_result("Google ADK Agent", True, f"Response generated: {len(response.get('response', ''))} chars")
            self.test_results["adk_agent"] = True
        except Exception as e:
            self.print_result("Google ADK Agent", False, str(e))
            self.test_results["adk_agent"] = False
            
        # Test 2: Vector Database Service
        try:
            if vector_db_service:
                test_conversation = "This is a test conversation for vector storage"
                success = vector_db_service.store_conversation(
                    f"test_conv_{self.test_user_id}",
                    test_conversation,
                    {"test": True, "timestamp": datetime.now().isoformat()}
                )
                self.print_result("Vector Database", success, "Test conversation stored")
                self.test_results["vector_db"] = success
            else:
                self.print_result("Vector Database", False, "Service not available")
                self.test_results["vector_db"] = False
        except Exception as e:
            self.print_result("Vector Database", False, str(e))
            self.test_results["vector_db"] = False
            
        # Test 3: Health Data Vectorizer
        try:
            # Create a mock CSV file for testing
            mock_csv_path = self.create_mock_health_csv()
            result = health_data_vectorizer.process_csv_file(
                mock_csv_path,
                self.test_user_id,
                {"test": True}
            )
            
            success = result.get("success", False)
            records = result.get("statistics", {}).get("total_records", 0)
            self.print_result("Health Data Vectorizer", success, f"{records} records processed")
            self.test_results["health_vectorizer"] = success
            
            # Cleanup
            os.unlink(mock_csv_path)
            
        except Exception as e:
            self.print_result("Health Data Vectorizer", False, str(e))
            self.test_results["health_vectorizer"] = False
            
    def create_mock_health_csv(self) -> str:
        """Create a mock health CSV file for testing"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            f.write("date,heart_rate,steps,sleep_hours,stress_level,mood\n")
            f.write("2024-01-01,75,8500,7.5,3,7\n")
            f.write("2024-01-02,78,9200,8.0,2,8\n")
            f.write("2024-01-03,82,7800,6.5,4,6\n")
            f.write("2024-01-04,76,10500,8.5,2,9\n")
            f.write("2024-01-05,80,9800,7.0,3,7\n")
            return f.name
            
    def test_api_availability(self):
        """Test if the API server is running"""
        self.print_header("API Server Testing")
        
        try:
            response = requests.get(f"{self.base_url}/docs", timeout=5)
            if response.status_code == 200:
                self.print_result("API Server", True, "Django server is running")
                self.test_results["api_server"] = True
                return True
            else:
                self.print_result("API Server", False, f"Status code: {response.status_code}")
                self.test_results["api_server"] = False
                return False
        except Exception as e:
            self.print_result("API Server", False, str(e))
            self.test_results["api_server"] = False
            return False
            
    def test_integration_endpoints(self):
        """Test integration API endpoints"""
        self.print_header("Integration API Testing")
        
        if not self.test_results.get("api_server", False):
            self.print_result("Integration API", False, "API server not available")
            return
            
        # Test 1: Integration Status
        try:
            response = requests.get(f"{self.base_url}/api/integration/integration-status")
            if response.status_code == 200:
                status_data = response.json()
                adk_available = status_data.get("components", {}).get("adk_agent", {}).get("available", False)
                self.print_result("Integration Status", True, f"ADK Available: {adk_available}")
                self.test_results["integration_status"] = True
            else:
                self.print_result("Integration Status", False, f"Status: {response.status_code}")
                self.test_results["integration_status"] = False
        except Exception as e:
            self.print_result("Integration Status", False, str(e))
            self.test_results["integration_status"] = False
            
        # Test 2: Complete Analysis
        try:
            analysis_request = {
                "user_id": self.test_user_id,
                "include_health_analysis": True,
                "include_conversation_history": True,
                "analysis_timeframe_days": 7
            }
            
            response = requests.post(
                f"{self.base_url}/api/integration/complete-analysis",
                json=analysis_request
            )
            
            if response.status_code == 200:
                analysis_data = response.json()
                has_results = bool(analysis_data.get("results"))
                self.print_result("Complete Analysis", True, f"Analysis completed, has results: {has_results}")
                self.test_results["complete_analysis"] = True
            else:
                self.print_result("Complete Analysis", False, f"Status: {response.status_code}")
                self.test_results["complete_analysis"] = False
                
        except Exception as e:
            self.print_result("Complete Analysis", False, str(e))
            self.test_results["complete_analysis"] = False
            
    def test_adk_endpoints(self):
        """Test Google ADK endpoints"""
        self.print_header("Google ADK API Testing")
        
        if not self.test_results.get("api_server", False):
            self.print_result("ADK API", False, "API server not available")
            return
            
        # Test ADK Chat
        try:
            chat_request = {
                "message": "Hello, I need help with stress management",
                "user_id": self.test_user_id
            }
            
            response = requests.post(
                f"{self.base_url}/api/adk/chat",
                json=chat_request
            )
            
            if response.status_code == 200:
                chat_data = response.json()
                has_response = bool(chat_data.get("response"))
                self.print_result("ADK Chat", True, f"Chat response generated: {has_response}")
                self.test_results["adk_chat"] = True
            else:
                self.print_result("ADK Chat", False, f"Status: {response.status_code}")
                self.test_results["adk_chat"] = False
                
        except Exception as e:
            self.print_result("ADK Chat", False, str(e))
            self.test_results["adk_chat"] = False
            
        # Test ADK Agent Config
        try:
            response = requests.get(f"{self.base_url}/api/adk/agent-config")
            
            if response.status_code == 200:
                config_data = response.json()
                has_capabilities = bool(config_data.get("capabilities"))
                self.print_result("ADK Config", True, f"Config retrieved, has capabilities: {has_capabilities}")
                self.test_results["adk_config"] = True
            else:
                self.print_result("ADK Config", False, f"Status: {response.status_code}")
                self.test_results["adk_config"] = False
                
        except Exception as e:
            self.print_result("ADK Config", False, str(e))
            self.test_results["adk_config"] = False
            
    def generate_test_report(self):
        """Generate comprehensive test report"""
        self.print_header("Test Summary Report")
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results.values() if result)
        success_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        print(f"📊 Test Results: {passed_tests}/{total_tests} passed ({success_rate:.1f}%)")
        print("\n📋 Detailed Results:")
        
        for test_name, result in self.test_results.items():
            status = "✅" if result else "❌"
            print(f"   {status} {test_name.replace('_', ' ').title()}")
            
        print(f"\n🎯 Integration Status:")
        if success_rate >= 80:
            print("   🟢 EXCELLENT - System ready for production")
        elif success_rate >= 60:
            print("   🟡 GOOD - Minor issues to address") 
        elif success_rate >= 40:
            print("   🟠 FAIR - Significant issues to resolve")
        else:
            print("   🔴 POOR - Major integration problems")
            
        # Specific recommendations
        print(f"\n💡 Recommendations:")
        
        if not self.test_results.get("api_server", False):
            print("   - Start Django server: python manage.py runserver")
            
        if not self.test_results.get("adk_agent", False):
            print("   - Check Google ADK agent configuration")
            
        if not self.test_results.get("vector_db", False):
            print("   - Verify Pinecone API key and connection")
            
        if success_rate == 100:
            print("   - 🎉 All systems operational! Ready for frontend integration")
            print("   - 🌐 You can now use ADK Web to visualize the agent's chat window")
            print("   - 📱 Connect frontend to /api/adk/chat for conversational AI")
            print("   - 📊 Use /api/integration endpoints for complete workflows")
            
    async def run_complete_test(self):
        """Run all tests"""
        print("🚀 Guardian Angel Complete Integration Test")
        print(f"🕒 Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"👤 Test User ID: {self.test_user_id}")
        
        # Run tests
        await self.test_direct_components()
        self.test_api_availability()
        self.test_integration_endpoints()
        self.test_adk_endpoints()
        
        # Generate report
        self.generate_test_report()
        
        return self.test_results

async def main():
    """Main test function"""
    tester = GuardianAngelIntegrationTester()
    results = await tester.run_complete_test()
    
    # Exit with appropriate code
    success_rate = sum(1 for result in results.values() if result) / len(results) * 100
    sys.exit(0 if success_rate >= 80 else 1)

if __name__ == "__main__":
    asyncio.run(main())