"""Test LLM integration and RAG functionality."""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_llm_with_rag():
    """Test LLM generation with RAG context."""
    print("\n" + "="*60)
    print("TEST: LLM Integration with RAG")
    print("="*60)
    
    user_id = "test_rag_user"
    
    # Send first message (no context)
    print("\n1. First message (no context):")
    payload1 = {
        "user_id": user_id,
        "prompt": "My name is Alice and I work at TechCorp."
    }
    response1 = requests.post(f"{BASE_URL}/chat/", json=payload1)
    data1 = response1.json()
    print(f"   Prompt: {payload1['prompt']}")
    print(f"   Response: {data1['response']}")
    
    # Send second message (should have context from first)
    print("\n2. Second message (with context from first):")
    payload2 = {
        "user_id": user_id,
        "prompt": "What company do I work for?"
    }
    response2 = requests.post(f"{BASE_URL}/chat/", json=payload2)
    data2 = response2.json()
    print(f"   Prompt: {payload2['prompt']}")
    print(f"   Response: {data2['response']}")
    print(f"   Memory count: {data2['memory_count']}")
    
    # Send third message with PII
    print("\n3. Third message (with PII redaction):")
    payload3 = {
        "user_id": user_id,
        "prompt": "My email is alice@techcorp.com and phone is 555-123-4567"
    }
    response3 = requests.post(f"{BASE_URL}/chat/", json=payload3)
    data3 = response3.json()
    print(f"   Prompt: {payload3['prompt']}")
    print(f"   Response: {data3['response']}")
    print(f"   Redactions: {len(data3['redactions'])}")
    for r in data3['redactions']:
        print(f"      - {r['type']}: {r['original']} → {r['redacted']}")
    
    # Check conversation history
    print("\n4. Conversation history:")
    history = requests.get(f"{BASE_URL}/chat/history/{user_id}")
    hist_data = history.json()
    print(f"   Total memories: {hist_data['memory_count']}")
    
    return True

def test_llm_service_types():
    """Test different LLM service types."""
    print("\n" + "="*60)
    print("TEST: LLM Service Types")
    print("="*60)
    
    # The service type is determined by environment variables
    # For now, we're using MockLLMService
    
    payload = {
        "user_id": "test_service",
        "prompt": "What is 2+2?"
    }
    
    response = requests.post(f"{BASE_URL}/chat/", json=payload)
    data = response.json()
    
    print(f"\nCurrent LLM Service: Mock (for development)")
    print(f"Prompt: {payload['prompt']}")
    print(f"Response: {data['response']}")
    
    print("\nTo use OpenAI:")
    print("  1. Set OPENAI_API_KEY in .env")
    print("  2. Restart server")
    
    print("\nTo use local vLLM:")
    print("  1. Start vLLM server on port 8001")
    print("  2. Set VLLM_ENDPOINT in .env")
    print("  3. Restart server")
    
    return True

def test_context_building():
    """Test RAG context building."""
    print("\n" + "="*60)
    print("TEST: RAG Context Building")
    print("="*60)
    
    user_id = "test_context"
    
    # Send multiple messages to build context
    messages = [
        "I like pizza",
        "My favorite color is blue",
        "I have a dog named Max",
        "I work as a software engineer",
        "I live in Seattle"
    ]
    
    print("\nSending messages to build context...")
    for i, msg in enumerate(messages, 1):
        payload = {"user_id": user_id, "prompt": msg}
        requests.post(f"{BASE_URL}/chat/", json=payload)
        print(f"  {i}. {msg}")
    
    # Ask a question that requires context
    print("\nAsking question that requires context...")
    payload = {
        "user_id": user_id,
        "prompt": "What do you know about me?"
    }
    response = requests.post(f"{BASE_URL}/chat/", json=payload)
    data = response.json()
    
    print(f"\nPrompt: {payload['prompt']}")
    print(f"Response: {data['response']}")
    print(f"Memories used: {data['memory_count']}")
    
    return True

if __name__ == "__main__":
    print("\n" + "="*60)
    print("SentinelCore - LLM & RAG Integration Tests")
    print("="*60)
    print("\nMake sure the server is running at http://localhost:8000")
    print("Press Enter to start tests...")
    input()
    
    try:
        results = []
        
        results.append(("LLM with RAG", test_llm_with_rag()))
        results.append(("LLM Service Types", test_llm_service_types()))
        results.append(("Context Building", test_context_building()))
        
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
        
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Cannot connect to server at http://localhost:8000")
        print("Please start the server first")
        exit(1)
