"""
Test file for RAG Chatbot API
Run this after starting the server: python test_api.py
"""

import requests
import json
import time
from pathlib import Path

BASE_URL = "http://localhost:8000"

def print_section(title: str):
    """Print a section header."""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def test_health():
    """Test health endpoint."""
    print_section("Testing Health Check")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {str(e)}")
        return False

def test_upload_document():
    """Test document upload."""
    print_section("Testing Document Upload")
    
    # Create a test document
    test_file = "test_document.txt"
    test_content = """
    This is a test document for the RAG Chatbot.
    The chatbot can process text documents and answer questions about them.
    
    Key Features:
    - Document Processing with Docling
    - Vector Database with Qdrant
    - LLM Integration with Ollama
    - FastAPI Backend
    
    You can upload PDF, DOCX, TXT, MD, and DOC files.
    The system will extract text and store embeddings for semantic search.
    """
    
    try:
        # Create test file
        with open(test_file, "w") as f:
            f.write(test_content)
        
        # Upload
        with open(test_file, "rb") as f:
            files = {"file": f}
            response = requests.post(f"{BASE_URL}/upload", files=files)
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        # Cleanup
        Path(test_file).unlink()
        
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {str(e)}")
        return False

def test_documents_info():
    """Test documents info endpoint."""
    print_section("Testing Documents Info")
    try:
        response = requests.get(f"{BASE_URL}/documents-info")
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {str(e)}")
        return False

def test_query():
    """Test query endpoint."""
    print_section("Testing Query (Standard Response)")
    try:
        query = "What is this document about?"
        params = {"query": query, "top_k": 3}
        response = requests.post(f"{BASE_URL}/query", params=params)
        
        print(f"Status Code: {response.status_code}")
        result = response.json()
        print(f"Query: {result.get('query')}")
        print(f"Response: {result.get('response')[:200]}...")
        print(f"Retrieved Documents: {len(result.get('retrieved_documents', []))}")
        
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {str(e)}")
        return False

def test_query_stream():
    """Test streaming query endpoint."""
    print_section("Testing Query (Streaming Response)")
    try:
        query = "Tell me about the features"
        params = {"query": query, "top_k": 3}
        response = requests.post(
            f"{BASE_URL}/query-stream",
            params=params,
            stream=True,
        )
        
        print(f"Status Code: {response.status_code}")
        print("Streaming response:")
        
        chunks = []
        for chunk in response.iter_content(chunk_size=10, decode_unicode=True):
            if chunk:
                chunks.append(chunk)
                print(chunk, end="", flush=True)
        
        print("\n")
        print(f"Total chunks received: {len(chunks)}")
        
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {str(e)}")
        return False

def test_custom_query():
    """Test custom query with system prompt."""
    print_section("Testing Custom Query with System Prompt")
    try:
        query = "Summarize the main points"
        system_prompt = "You are an expert summarizer. Provide concise and clear summaries."
        
        params = {
            "query": query,
            "system_prompt": system_prompt,
            "use_retrieval": True,
            "top_k": 5,
        }
        
        response = requests.post(f"{BASE_URL}/custom-llm-query", params=params)
        
        print(f"Status Code: {response.status_code}")
        result = response.json()
        print(f"Query: {result.get('query')}")
        print(f"Response: {result.get('response')[:200]}...")
        
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {str(e)}")
        return False

def run_all_tests():
    """Run all tests."""
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 15 + "RAG CHATBOT API TEST SUITE" + " " * 17 + "║")
    print("╚" + "=" * 58 + "╝")
    
    tests = [
        ("Health Check", test_health),
        ("Documents Info", test_documents_info),
        ("Upload Document", test_upload_document),
        ("Query (Standard)", test_query),
        ("Query (Streaming)", test_query_stream),
        ("Custom Query", test_custom_query),
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results[test_name] = "PASSED" if result else "FAILED"
        except Exception as e:
            results[test_name] = f"ERROR: {str(e)}"
        
        time.sleep(1)  # Small delay between tests
    
    # Print summary
    print_section("Test Results Summary")
    for test_name, result in results.items():
        status_color = "✓" if result == "PASSED" else "✗"
        print(f"{status_color} {test_name}: {result}")
    
    # Count passed tests
    passed = sum(1 for r in results.values() if r == "PASSED")
    total = len(results)
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n✓ All tests passed! The RAG Chatbot API is working correctly.")
    else:
        print(f"\n⚠ {total - passed} test(s) failed. Please check the errors above.")

if __name__ == "__main__":
    try:
        run_all_tests()
    except KeyboardInterrupt:
        print("\n\nTests interrupted by user.")
    except Exception as e:
        print(f"\nUnexpected error: {str(e)}")
