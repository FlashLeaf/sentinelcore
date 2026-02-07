"""Test script for SentinelCore functionality."""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint."""
    print("\n" + "="*60)
    print("TEST 1: Health Check")
    print("="*60)
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.status_code == 200

def test_pii_redaction():
    """Test PII redaction."""
    print("\n" + "="*60)
    print("TEST 2: PII Redaction")
    print("="*60)
    
    payload = {
        "user_id": "test_user_1",
        "prompt": "My email is john.doe@example.com and my SSN is 123-45-6789. Call me at 555-123-4567."
    }
    
    print(f"Input: {payload['prompt']}")
    response = requests.post(f"{BASE_URL}/chat/", json=payload)
    print(f"\nStatus: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Response: {data['response']}")
        print(f"\nRedactions made: {len(data['redactions'])}")
        for redaction in data['redactions']:
            print(f"  - {redaction['type']}: {redaction['original']} → {redaction['redacted']}")
        return True
    else:
        print(f"Error: {response.text}")
        return False

def test_policy_enforcement():
    """Test policy enforcement (blocked keywords)."""
    print("\n" + "="*60)
    print("TEST 3: Policy Enforcement")
    print("="*60)
    
    payload = {
        "user_id": "test_user_2",
        "prompt": "What is my password?"
    }
    
    print(f"Input: {payload['prompt']}")
    response = requests.post(f"{BASE_URL}/chat/", json=payload)
    print(f"\nStatus: {response.status_code}")
    
    if response.status_code == 403:
        print("✓ Request correctly blocked by policy")
        print(f"Reason: {response.json()['detail']}")
        return True
    else:
        print("✗ Request should have been blocked")
        return False

def test_memory_storage():
    """Test memory storage and retrieval."""
    print("\n" + "="*60)
    print("TEST 4: Memory Storage & Retrieval")
    print("="*60)
    
    user_id = "test_user_3"
    
    # Send a few messages
    for i in range(3):
        payload = {
            "user_id": user_id,
            "prompt": f"Test message {i+1}"
        }
        requests.post(f"{BASE_URL}/chat/", json=payload)
    
    # Retrieve history
    response = requests.get(f"{BASE_URL}/chat/history/{user_id}")
    data = response.json()
    
    print(f"Stored memories: {data['memory_count']}")
    print(f"Status: {response.status_code}")
    
    return data['memory_count'] >= 3

def test_forget_me():
    """Test forget me functionality."""
    print("\n" + "="*60)
    print("TEST 5: Forget Me (User Rights)")
    print("="*60)
    
    user_id = "test_user_4"
    
    # Create some memories
    for i in range(2):
        payload = {
            "user_id": user_id,
            "prompt": f"Sensitive data {i+1}"
        }
        requests.post(f"{BASE_URL}/chat/", json=payload)
    
    # Check memories exist
    response = requests.get(f"{BASE_URL}/chat/history/{user_id}")
    before_count = response.json()['memory_count']
    print(f"Memories before deletion: {before_count}")
    
    # Forget me
    response = requests.delete(f"{BASE_URL}/memory/forget?user_id={user_id}")
    data = response.json()
    print(f"Deleted: {data['deleted_count']} memories")
    
    # Verify deletion
    response = requests.get(f"{BASE_URL}/chat/history/{user_id}")
    after_count = response.json()['memory_count']
    print(f"Memories after deletion: {after_count}")
    
    return after_count == 0

def test_audit_logs():
    """Test audit log retrieval."""
    print("\n" + "="*60)
    print("TEST 6: Audit Logs")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/audit/logs?limit=5")
    data = response.json()
    
    print(f"Recent audit logs: {data['count']}")
    print(f"Status: {response.status_code}")
    
    if data['count'] > 0:
        print("\nSample log entry:")
        log = data['logs'][0]
        print(f"  User: {log['user_id']}")
        print(f"  Type: {log['request_type']}")
        print(f"  Policy: {log['policy_applied']}")
        print(f"  Success: {log['success']}")
    
    return response.status_code == 200

if __name__ == "__main__":
    print("\n" + "="*60)
    print("SentinelCore - Automated Test Suite")
    print("="*60)
    print("\nMake sure the server is running at http://localhost:8000")
    print("Press Enter to start tests...")
    input()
    
    results = []
    
    try:
        results.append(("Health Check", test_health()))
        results.append(("PII Redaction", test_pii_redaction()))
        results.append(("Policy Enforcement", test_policy_enforcement()))
        results.append(("Memory Storage", test_memory_storage()))
        results.append(("Forget Me", test_forget_me()))
        results.append(("Audit Logs", test_audit_logs()))
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Cannot connect to server at http://localhost:8000")
        print("Please start the server first: python -m uvicorn backend.main:app --reload")
        exit(1)
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    for test_name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status}: {test_name}")
    
    passed_count = sum(1 for _, passed in results if passed)
    total_count = len(results)
    
    print(f"\nTotal: {passed_count}/{total_count} tests passed")
    print("="*60 + "\n")
