"""
Example Python client for RAG Chatbot API
"""

import requests
import json
from pathlib import Path
from typing import Optional

class RAGChatbotClient:
    """Python client for RAG Chatbot API."""

    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        Initialize the client.

        Args:
            base_url: Base URL of the API
        """
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()

    def health_check(self) -> dict:
        """Check API health."""
        response = self.session.get(f"{self.base_url}/health")
        response.raise_for_status()
        return response.json()

    def upload_document(self, file_path: str) -> dict:
        """
        Upload a document.

        Args:
            file_path: Path to the document file

        Returns:
            Response from the API
        """
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        with open(file_path, "rb") as f:
            files = {"file": f}
            response = self.session.post(f"{self.base_url}/upload", files=files)
            response.raise_for_status()
            return response.json()

    def query(self, query: str, top_k: int = 5) -> dict:
        """
        Query the documents.

        Args:
            query: The query string
            top_k: Number of top results to retrieve

        Returns:
            Response containing answer and retrieved documents
        """
        params = {"query": query, "top_k": top_k}
        response = self.session.post(f"{self.base_url}/query", params=params)
        response.raise_for_status()
        return response.json()

    def query_stream(self, query: str, top_k: int = 5):
        """
        Query the documents with streaming response.

        Args:
            query: The query string
            top_k: Number of top results to retrieve

        Yields:
            Response chunks
        """
        params = {"query": query, "top_k": top_k}
        response = self.session.post(
            f"{self.base_url}/query-stream",
            params=params,
            stream=True,
        )
        response.raise_for_status()
        for chunk in response.iter_content(chunk_size=50, decode_unicode=True):
            if chunk:
                yield chunk

    def get_documents_info(self) -> dict:
        """Get information about stored documents."""
        response = self.session.get(f"{self.base_url}/documents-info")
        response.raise_for_status()
        return response.json()

    def clear_database(self) -> dict:
        """Clear all documents from the database."""
        response = self.session.delete(f"{self.base_url}/clear-database")
        response.raise_for_status()
        return response.json()

    def custom_query(
        self,
        query: str,
        system_prompt: Optional[str] = None,
        use_retrieval: bool = True,
        top_k: int = 5,
    ) -> dict:
        """
        Query with custom system prompt.

        Args:
            query: The query string
            system_prompt: Optional custom system prompt
            use_retrieval: Whether to use document retrieval
            top_k: Number of top results to retrieve

        Returns:
            Response from the API
        """
        params = {
            "query": query,
            "top_k": top_k,
            "use_retrieval": use_retrieval,
        }
        if system_prompt:
            params["system_prompt"] = system_prompt

        response = self.session.post(f"{self.base_url}/custom-llm-query", params=params)
        response.raise_for_status()
        return response.json()


# Example usage
if __name__ == "__main__":
    # Initialize client
    client = RAGChatbotClient("http://localhost:8000")

    try:
        # Check health
        print("Checking API health...")
        health = client.health_check()
        print(f"Health: {json.dumps(health, indent=2)}\n")

        # Upload a document
        print("Uploading document...")
        # Adjust the path to your test document
        # result = client.upload_document("./test_document.pdf")
        # print(f"Upload result: {json.dumps(result, indent=2)}\n")

        # Query documents
        print("Querying documents...")
        query_text = "What is the main topic of the documents?"
        result = client.query(query_text, top_k=3)
        print(f"Query: {query_text}")
        print(f"Response: {result['response']}\n")
        print(f"Retrieved {len(result['retrieved_documents'])} documents")

        # Get documents info
        print("\nGetting documents info...")
        info = client.get_documents_info()
        print(f"Documents info: {json.dumps(info, indent=2)}\n")

        # Custom query with system prompt
        print("Custom query with system prompt...")
        custom_result = client.custom_query(
            query="Summarize the key points",
            system_prompt="You are an expert summarizer. Provide concise summaries.",
            use_retrieval=True,
            top_k=5,
        )
        print(f"Custom response: {custom_result['response']}\n")

    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to the API.")
        print("Make sure the FastAPI server is running on http://localhost:8000")
    except Exception as e:
        print(f"Error: {str(e)}")
