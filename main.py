import logging
import os
from fastapi import FastAPI, File, UploadFile, HTTPException, Query
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from pathlib import Path
import config
from document_processor import DocumentProcessor
from qdrant_handler import QdrantHandler
from llm_handler import LLMHandler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="RAG Chatbot API",
    description="Retrieval-Augmented Generation Chatbot with Ollama and Qdrant",
    version="1.0.0",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize handlers
doc_processor = DocumentProcessor()
qdrant_handler = QdrantHandler()
llm_handler = LLMHandler()


@app.on_event("startup")
async def startup_event():
    """Initialize on startup."""
    logger.info("RAG Chatbot API starting up...")
    logger.info(f"Upload directory: {config.UPLOAD_DIRECTORY}")
    logger.info(f"Ollama Base URL: {config.OLLAMA_BASE_URL}")
    logger.info(f"Qdrant URL: {config.QDRANT_URL}")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("RAG Chatbot API shutting down...")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "RAG Chatbot API is running",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    try:
        collection_info = qdrant_handler.get_collection_info()
        return {
            "status": "healthy",
            "qdrant": collection_info,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """
    Upload a document for RAG processing.

    - **file**: The document file to upload (PDF, DOCX, TXT, MD, DOC)
    """
    try:
        # Validate file extension
        if not doc_processor.is_allowed_extension(file.filename):
            raise HTTPException(
                status_code=400,
                detail=f"File type not allowed. Allowed types: {', '.join(config.ALLOWED_EXTENSIONS)}",
            )

        # Read file content
        file_content = await file.read()

        # Check file size
        if len(file_content) > config.MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail=f"File size exceeds maximum allowed ({config.MAX_FILE_SIZE / 1024 / 1024}MB)",
            )

        # Save file
        saved_path = doc_processor.save_uploaded_file(file_content, file.filename)
        logger.info(f"File saved: {saved_path}")

        # Process document
        logger.info(f"Processing document: {file.filename}")
        chunks = doc_processor.process_document(saved_path)

        if not chunks:
            raise HTTPException(
                status_code=400,
                detail="Could not extract text from document",
            )

        # Add to Qdrant
        logger.info(f"Adding {len(chunks)} chunks to Qdrant")
        doc_ids = qdrant_handler.add_documents(
            texts=chunks,
            metadata={
                "filename": file.filename,
                "file_path": saved_path,
            },
        )

        return {
            "message": "Document uploaded and processed successfully",
            "filename": file.filename,
            "chunks_count": len(chunks),
            "document_ids": doc_ids,
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading document: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/query")
async def query_documents(
    query: str = Query(..., description="The query to search in documents"),
    top_k: int = Query(5, description="Number of top results to retrieve"),
):
    """
    Query the documents using RAG.

    - **query**: The search query
    - **top_k**: Number of top relevant documents to retrieve (default: 5)
    """
    try:
        if not query.strip():
            raise HTTPException(status_code=400, detail="Query cannot be empty")

        logger.info(f"Processing query: {query}")

        # Search for relevant documents
        retrieved_docs = qdrant_handler.search_documents(query, top_k=top_k)

        if not retrieved_docs:
            return {
                "query": query,
                "response": "No relevant documents found in the database.",
                "retrieved_documents": [],
            }

        # Generate response using LLM
        response = llm_handler.rag_query(query, retrieved_docs)

        return {
            "query": query,
            "response": response,
            "retrieved_documents": [
                {
                    "id": doc["id"],
                    "score": doc["score"],
                    "text": doc["text"][:200] + "..." if len(doc["text"]) > 200 else doc["text"],
                    "metadata": doc.get("metadata", {}),
                }
                for doc in retrieved_docs
            ],
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/query-stream")
async def query_documents_stream(
    query: str = Query(..., description="The query to search in documents"),
    top_k: int = Query(5, description="Number of top results to retrieve"),
):
    """
    Query the documents using RAG with streaming response.

    - **query**: The search query
    - **top_k**: Number of top relevant documents to retrieve (default: 5)
    """
    try:
        if not query.strip():
            raise HTTPException(status_code=400, detail="Query cannot be empty")

        logger.info(f"Processing streaming query: {query}")

        # Search for relevant documents
        retrieved_docs = qdrant_handler.search_documents(query, top_k=top_k)

        if not retrieved_docs:
            return StreamingResponse(
                iter(["No relevant documents found in the database."]),
                media_type="text/event-stream",
            )

        # Generate and stream response
        def response_generator():
            for chunk in llm_handler.stream_response(
                query,
                [doc["text"] for doc in retrieved_docs],
            ):
                yield chunk

        return StreamingResponse(response_generator(), media_type="text/event-stream")

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error streaming query: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/documents-info")
async def get_documents_info():
    """Get information about stored documents."""
    try:
        info = qdrant_handler.get_collection_info()
        return info
    except Exception as e:
        logger.error(f"Error getting documents info: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/clear-database")
async def clear_database():
    """Clear all documents from the database."""
    try:
        result = qdrant_handler.delete_collection()
        if result:
            # Reinitialize collection
            qdrant_handler._initialize_collection()
            return {"message": "Database cleared successfully"}
        else:
            raise HTTPException(status_code=500, detail="Failed to clear database")
    except Exception as e:
        logger.error(f"Error clearing database: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/custom-llm-query")
async def custom_llm_query(
    query: str = Query(..., description="The query"),
    system_prompt: str = Query(None, description="Optional custom system prompt"),
    use_retrieval: bool = Query(True, description="Whether to use document retrieval"),
    top_k: int = Query(5, description="Number of top results to retrieve"),
):
    """
    Query with custom system prompt.

    - **query**: The query
    - **system_prompt**: Optional custom system prompt
    - **use_retrieval**: Whether to retrieve from documents (default: True)
    - **top_k**: Number of top results to retrieve (default: 5)
    """
    try:
        if not query.strip():
            raise HTTPException(status_code=400, detail="Query cannot be empty")

        logger.info(f"Processing custom LLM query: {query}")

        if use_retrieval:
            # Search for relevant documents
            retrieved_docs = qdrant_handler.search_documents(query, top_k=top_k)
            response = llm_handler.rag_query(query, retrieved_docs, system_prompt)
        else:
            # Direct LLM query without retrieval
            response = llm_handler.generate_response(query, [], system_prompt)

        return {
            "query": query,
            "response": response,
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in custom LLM query: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=config.API_HOST,
        port=config.API_PORT,
        reload=True,
        log_level="info",
    )
