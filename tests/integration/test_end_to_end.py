# tests/integration/test_end_to_end.py
import requests
import time
import pytest
import json

class TestEndToEnd:
    """End-to-end integration tests"""
    
    BASE_URL = "http://localhost:8080"
    
    def setup_method(self):
        """Setup for each test method"""
        # Wait for services to be ready
        self.wait_for_service_health()
    
    def wait_for_service_health(self, timeout=60):
        """Wait for all services to be healthy"""
        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                response = requests.get(f"{self.BASE_URL}/health", timeout=5)
                if response.status_code == 200:
                    return True
            except requests.exceptions.RequestException:
                pass
            time.sleep(2)
        
        pytest.fail("Services did not become healthy within timeout")
    
    def test_health_endpoint(self):
        """Test health check endpoint"""
        response = requests.get(f"{self.BASE_URL}/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
    
    def test_chat_basic_functionality(self):
        """Test basic chat functionality"""
        payload = {
            "user_id": "test_user_123",
            "message": "I forgot my password"
        }
        
        response = requests.post(f"{self.BASE_URL}/chat", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert "response" in data
        assert "intent" in data
        assert "session_id" in data
        assert len(data["response"]) > 0
    
    def test_intent_classification(self):
        """Test intent classification accuracy"""
        test_cases = [
            {"message": "reset my password", "expected_intent": "account_security"},
            {"message": "where is my invoice", "expected_intent": "billing_support"},
            {"message": "website not working", "expected_intent": "technical_support"},
            {"message": "track my order", "expected_intent": "shipping_support"},
        ]
        
        for case in test_cases:
            payload = {
                "user_id": "test_user",
                "message": case["message"]
            }
            
            response = requests.post(f"{self.BASE_URL}/chat", json=payload)
            assert response.status_code == 200
            
            data = response.json()
            assert data["intent"] == case["expected_intent"], \
                f"Expected {case['expected_intent']}, got {data['intent']} for message: {case['message']}"
    
    def test_response_quality(self):
        """Test response quality and relevance"""
        payload = {
            "user_id": "test_user",
            "message": "How do I reset my password?"
        }
        
        response = requests.post(f"{self.BASE_URL}/chat", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        response_text = data["response"].lower()
        
        # Check if response contains relevant keywords
        relevant_keywords = ["password", "reset", "login", "email", "steps"]
        assert any(keyword in response_text for keyword in relevant_keywords), \
            "Response doesn't contain relevant keywords for password reset"
    
    def test_session_management(self):
        """Test session management across multiple requests"""
        session_id = None
        user_id = "test_user_session"
        
        # First message
        payload1 = {
            "user_id": user_id,
            "message": "I need help with billing"
        }
        
        response1 = requests.post(f"{self.BASE_URL}/chat", json=payload1)
        assert response1.status_code == 200
        
        data1 = response1.json()
        session_id = data1["session_id"]
        assert session_id is not None
        
        # Second message with same session
        payload2 = {
            "user_id": user_id,
            "message": "What payment methods do you accept?",
            "session_id": session_id
        }
        
        response2 = requests.post(f"{self.BASE_URL}/chat", json=payload2)
        assert response2.status_code == 200
        
        data2 = response2.json()
        assert data2["session_id"] == session_id
    
    def test_error_handling(self):
        """Test error handling for invalid requests"""
        # Test missing required fields
        response = requests.post(f"{self.BASE_URL}/chat", json={})
        assert response.status_code == 422  # Validation error
        
        # Test invalid JSON
        response = requests.post(
            f"{self.BASE_URL}/chat",
            data="invalid json",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 422
    
    def test_load_handling(self):
        """Test system under moderate load"""
        import concurrent.futures
        import threading
        
        def send_request(i):
            payload = {
                "user_id": f"load_test_user_{i}",
                "message": f"Test message number {i}"
            }
            response = requests.post(f"{self.BASE_URL}/chat", json=payload, timeout=30)
            return response.status_code == 200
        
        # Send 20 concurrent requests
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(send_request, i) for i in range(20)]
            results = [future.result() for future in concurrent.futures.as_completed(futures)]
        
        # At least 90% should succeed
        success_rate = sum(results) / len(results)
        assert success_rate >= 0.9, f"Success rate {success_rate} is below 90%"

if __name__ == "__main__":
    pytest.main([__file__, "-v"])

