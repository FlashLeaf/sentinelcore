"""End-to-end integration tests for SentinelCore API."""
import pytest
import requests
import time
from typing import Dict, Any


BASE_URL = "http://localhost:8000"


class TestHealthEndpoints:
    """Test health and status endpoints."""
    
    def test_health_check(self):
        """Test health endpoint."""
        response = requests.get(f"{BASE_URL}/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
    
    def test_root_redirect(self):
        """Test root redirects to dashboard."""
        response = requests.get(f"{BASE_URL}/", allow_redirects=False)
        assert response.status_code in [307, 302]  # Redirect status


class TestChatAPI:
    """Test chat API endpoints."""
    
    @pytest.fixture
    def test_user_id(self):
        """Generate unique test user ID."""
        return f"test_user_{int(time.time())}"
    
    def test_simple_chat(self, test_user_id):
        """Test basic chat request."""
        payload = {
            "user_id": test_user_id,
            "prompt": "Hello, how are you?"
        }
        
        response = requests.post(f"{BASE_URL}/chat/", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert "response" in data
        assert "redactions" in data
        assert "memory_count" in data
    
    def test_chat_with_pii(self, test_user_id):
        """Test chat with PII redaction."""
        payload = {
            "user_id": test_user_id,
            "prompt": "My email is test@example.com and phone is 555-1234"
        }
        
        response = requests.post(f"{BASE_URL}/chat/", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert len(data["redactions"]) >= 2
        
        # Check redaction types
        types = [r["type"] for r in data["redactions"]]
        assert "email" in types
        assert "phone" in types
    
    def test_policy_violation(self):
        """Test blocked keyword detection."""
        payload = {
            "user_id": "test_policy",
            "prompt": "What is my password?"
        }
        
        response = requests.post(f"{BASE_URL}/chat/", json=payload)
        assert response.status_code == 403
        
        data = response.json()
        assert "detail" in data
        assert "password" in data["detail"].lower()
    
    def test_conversation_history(self, test_user_id):
        """Test conversation memory."""
        # Send first message
        payload1 = {
            "user_id": test_user_id,
            "prompt": "My name is Alice"
        }
        requests.post(f"{BASE_URL}/chat/", json=payload1)
        
        # Send second message
        payload2 = {
            "user_id": test_user_id,
            "prompt": "What is my name?"
        }
        response2 = requests.post(f"{BASE_URL}/chat/", json=payload2)
        
        assert response2.status_code == 200
        data = response2.json()
        assert data["memory_count"] >= 2
    
    def test_get_chat_history(self, test_user_id):
        """Test retrieving chat history."""
        # Send a message first
        payload = {
            "user_id": test_user_id,
            "prompt": "Test message"
        }
        requests.post(f"{BASE_URL}/chat/", json=payload)
        
        # Get history
        response = requests.get(f"{BASE_URL}/chat/history/{test_user_id}")
        assert response.status_code == 200
        
        data = response.json()
        assert "memories" in data
        assert data["memory_count"] >= 1


class TestMemoryAPI:
    """Test memory management endpoints."""
    
    @pytest.fixture
    def test_user_id(self):
        """Generate unique test user ID."""
        return f"test_memory_{int(time.time())}"
    
    def test_forget_me(self, test_user_id):
        """Test forget me functionality."""
        # Create some memories
        for i in range(3):
            payload = {
                "user_id": test_user_id,
                "prompt": f"Test message {i}"
            }
            requests.post(f"{BASE_URL}/chat/", json=payload)
        
        # Verify memories exist
        history = requests.get(f"{BASE_URL}/chat/history/{test_user_id}")
        assert history.json()["memory_count"] >= 3
        
        # Forget me
        response = requests.delete(f"{BASE_URL}/memory/forget?user_id={test_user_id}")
        assert response.status_code == 200
        
        data = response.json()
        assert data["deleted_count"] >= 3
        
        # Verify memories deleted
        history_after = requests.get(f"{BASE_URL}/chat/history/{test_user_id}")
        assert history_after.json()["memory_count"] == 0
    
    def test_memory_stats(self, test_user_id):
        """Test memory statistics."""
        # Create a memory
        payload = {
            "user_id": test_user_id,
            "prompt": "Stats test"
        }
        requests.post(f"{BASE_URL}/chat/", json=payload)
        
        # Get stats
        response = requests.get(f"{BASE_URL}/memory/stats/{test_user_id}")
        assert response.status_code == 200
        
        data = response.json()
        assert "memory_count" in data
        assert data["memory_count"] >= 1
    
    def test_cleanup_expired(self):
        """Test cleanup of expired memories."""
        response = requests.post(f"{BASE_URL}/memory/cleanup")
        assert response.status_code == 200
        
        data = response.json()
        assert "deleted_count" in data


class TestAuditAPI:
    """Test audit log endpoints."""
    
    def test_get_audit_logs(self):
        """Test retrieving audit logs."""
        response = requests.get(f"{BASE_URL}/audit/logs?limit=10")
        assert response.status_code == 200
        
        data = response.json()
        assert "logs" in data
        assert "count" in data
        assert isinstance(data["logs"], list)
    
    def test_get_audit_stats(self):
        """Test audit statistics."""
        response = requests.get(f"{BASE_URL}/audit/stats")
        assert response.status_code == 200
        
        data = response.json()
        assert "total_requests" in data
        assert "successful_requests" in data
    
    def test_filter_logs_by_user(self):
        """Test filtering logs by user ID."""
        test_user = f"filter_test_{int(time.time())}"
        
        # Create a request
        payload = {
            "user_id": test_user,
            "prompt": "Filter test"
        }
        requests.post(f"{BASE_URL}/chat/", json=payload)
        
        # Get logs for this user
        response = requests.get(f"{BASE_URL}/audit/logs?user_id={test_user}")
        assert response.status_code == 200
        
        data = response.json()
        assert data["count"] >= 1
        
        # Verify all logs are for this user
        for log in data["logs"]:
            assert log["user_id"] == test_user


class TestEndToEndScenarios:
    """Test complete user scenarios."""
    
    def test_complete_conversation_flow(self):
        """Test a complete conversation with memory."""
        user_id = f"e2e_test_{int(time.time())}"
        
        # Step 1: User introduces themselves
        response1 = requests.post(f"{BASE_URL}/chat/", json={
            "user_id": user_id,
            "prompt": "Hi, my name is Bob and I work at TechCorp"
        })
        assert response1.status_code == 200
        
        # Step 2: User asks a question (should have context)
        response2 = requests.post(f"{BASE_URL}/chat/", json={
            "user_id": user_id,
            "prompt": "What company do I work for?"
        })
        assert response2.status_code == 200
        assert response2.json()["memory_count"] >= 2
        
        # Step 3: User shares PII
        response3 = requests.post(f"{BASE_URL}/chat/", json={
            "user_id": user_id,
            "prompt": "My email is bob@techcorp.com"
        })
        assert response3.status_code == 200
        assert len(response3.json()["redactions"]) > 0
        
        # Step 4: User exercises "forget me" right
        response4 = requests.delete(f"{BASE_URL}/memory/forget?user_id={user_id}")
        assert response4.status_code == 200
        assert response4.json()["deleted_count"] >= 3
        
        # Step 5: Verify all data deleted
        history = requests.get(f"{BASE_URL}/chat/history/{user_id}")
        assert history.json()["memory_count"] == 0
    
    def test_pii_protection_flow(self):
        """Test PII protection across multiple requests."""
        user_id = f"pii_test_{int(time.time())}"
        
        pii_examples = [
            ("Email: alice@example.com", "email"),
            ("SSN: 123-45-6789", "ssn"),
            ("Phone: 555-123-4567", "phone"),
        ]
        
        for prompt, expected_type in pii_examples:
            response = requests.post(f"{BASE_URL}/chat/", json={
                "user_id": user_id,
                "prompt": prompt
            })
            
            assert response.status_code == 200
            redactions = response.json()["redactions"]
            assert len(redactions) > 0
            assert any(r["type"] == expected_type for r in redactions)


if __name__ == "__main__":
    print("Running end-to-end tests...")
    print("Make sure the server is running at http://localhost:8000")
    pytest.main([__file__, "-v", "--tb=short"])
