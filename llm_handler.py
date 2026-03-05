import logging
from typing import List, Dict, Any
from langchain_ollama.llms import OllamaLLM
import config

logger = logging.getLogger(__name__)


class LLMHandler:
    """Handle LLM operations using Ollama."""

    def __init__(self):
        """Initialize Ollama LLM."""
        try:
            self.llm = OllamaLLM(
                model=config.OLLAMA_LLM_MODEL,
                base_url=config.OLLAMA_BASE_URL,
            )
            logger.info(f"LLM initialized with model: {config.OLLAMA_LLM_MODEL}")
        except Exception as e:
            logger.error(f"Failed to initialize LLM: {str(e)}")
            raise

    def generate_response(
        self,
        query: str,
        context: List[str],
        system_prompt: str = None,
    ) -> str:
        """
        Generate a response using the LLM based on query and context.

        Args:
            query: User query
            context: List of relevant context snippets
            system_prompt: Optional system prompt

        Returns:
            Generated response
        """
        try:
            # Build the prompt
            if system_prompt is None:
                system_prompt = """You are a helpful assistant that answers questions based on provided documents. 
Use the context provided to answer the user's question accurately. 
If the answer is not found in the context, clearly state that the information is not available in the documents."""

            # Combine context
            context_text = "\n\n".join(context) if context else ""

            # Create the full prompt
            prompt = f"""{system_prompt}

CONTEXT:
{context_text}

QUESTION:
{query}

ANSWER:"""

            logger.info(f"Generating response for query: {query[:100]}...")
            
            # Generate response
            response = self.llm.invoke(prompt)
            
            logger.info("Response generated successfully")
            return response

        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            raise

    def rag_query(
        self,
        query: str,
        retrieved_docs: List[Dict[str, Any]],
        system_prompt: str = None,
    ) -> str:
        """
        Generate a RAG response using retrieved documents.

        Args:
            query: User query
            retrieved_docs: List of retrieved documents from vector DB
            system_prompt: Optional system prompt

        Returns:
            Generated response
        """
        try:
            # Extract text from retrieved documents
            context = [doc["text"] for doc in retrieved_docs]
            
            # Generate response
            response = self.generate_response(query, context, system_prompt)
            
            return response
            
        except Exception as e:
            logger.error(f"Error in RAG query: {str(e)}")
            raise

    def stream_response(
        self,
        query: str,
        context: List[str],
        system_prompt: str = None,
    ):
        """
        Stream a response (generator).

        Args:
            query: User query
            context: List of relevant context snippets
            system_prompt: Optional system prompt

        Yields:
            Response chunks
        """
        try:
            if system_prompt is None:
                system_prompt = """You are a helpful assistant that answers questions based on provided documents. 
Use the context provided to answer the user's question accurately. 
If the answer is not found in the context, clearly state that the information is not available in the documents."""

            context_text = "\n\n".join(context) if context else ""

            prompt = f"""{system_prompt}

CONTEXT:
{context_text}

QUESTION:
{query}

ANSWER:"""

            logger.info(f"Streaming response for query: {query[:100]}...")
            
            # Stream response (note: OllamaLLM's invoke returns string, not streaming)
            # For true streaming, we would need to use a different approach
            response = self.llm.invoke(prompt)
            
            # Yield the response in chunks for compatibility
            chunk_size = 50
            for i in range(0, len(response), chunk_size):
                yield response[i:i+chunk_size]
                
        except Exception as e:
            logger.error(f"Error streaming response: {str(e)}")
            raise
