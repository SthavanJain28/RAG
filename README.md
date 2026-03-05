# RAG Chatbot with Ollama and Qdrant

A powerful Retrieval-Augmented Generation (RAG) chatbot system built with FastAPI, Ollama, Qdrant, and Docling. This application allows you to upload documents, extract their content, store embeddings in a vector database, and query the documents using natural language.

## Features

- 🚀 **FastAPI backend** for high-performance API
- 📄 **Document processing** with Docling (supports PDF, DOCX, TXT, MD, DOC)
- 🔍 **Vector database** with Qdrant for efficient similarity search
- 🧠 **LLM integration** with Ollama for local inference
- 🎯 **RAG pipeline** combining retrieval and generation
- 📊 **Streaming responses** for real-time results
- 🔐 **Local deployment** - no external API dependencies

## Architecture

```
┌─────────────────┐
│   FastAPI       │
│   Application   │
└────────┬────────┘
         │
    ┌────┴────────────────────┐
    │                         │
┌───▼────────┐        ┌──────▼─────────┐
│ Ollama     │        │  Qdrant        │
│ (LLM +     │        │  (Vector DB)   │
│ Embeddings)│        │                │
└────────────┘        └────────────────┘
         ▲                      ▲
         │                      │
    ┌────┴──────────────────────┴─────┐
    │  Document Processor              │
    │  (Docling)                       │
    └──────────────────────────────────┘
```

## Prerequisites

### System Requirements

- Python 3.10+
- 8GB+ RAM (recommended)
- Docker (for running Ollama and Qdrant)

### Required Services

1. **Ollama** - For LLM and embeddings
2. **Qdrant** - Vector database

## Installation

### 1. Clone/Setup Repository

```bash
cd c:\Users\Sthavan.jain\RAG
```

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 3. Setup Environment Variables

Copy `.env.example` to `.env` and update the values:

```bash
copy .env.example .env
```

Edit `.env` with your configuration:

```env
# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_LLM_MODEL=llama2
OLLAMA_EMBEDDING_MODEL=mxbai-embed-large:latest

# Qdrant Configuration
QDRANT_URL=http://localhost:6333
QDRANT_API_KEY=
QDRANT_COLLECTION_NAME=documents

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
```

## Running Services

### Option 1: Using Docker Compose

Create a `docker-compose.yml`:

```yaml
version: '3.8'

services:
  ollama:
    image: ollama/ollama:latest
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama
    environment:
      - OLLAMA_HOST=0.0.0.0:11434

  qdrant:
    image: qdrant/qdrant:latest
    ports:
      - "6333:6333"
      - "6334:6334"
    volumes:
      - qdrant_data:/qdrant/storage
    environment:
      - QDRANT_API_KEY=

volumes:
  ollama_data:
  qdrant_data:
```

Start services:

```bash
docker-compose up -d
```

### Option 2: Manual Installation

#### Install Ollama

1. Download from https://ollama.ai
2. Run: `ollama serve`
3. In another terminal, pull models:
   ```bash
   ollama pull llama2
   ollama pull mxbai-embed-large
   ```

#### Install Qdrant

```bash
docker run -d -p 6333:6333 -v qdrant_storage:/qdrant/storage qdrant/qdrant
```

## Running the Application

### Start the FastAPI Server

```bash
python main.py
```

The API will be available at: `http://localhost:8000`

API Documentation:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## API Endpoints

### 1. Health Check

```bash
GET /health
```

Returns the status of the application and Qdrant collection info.

### 2. Upload Document

```bash
POST /upload
```

Upload a document for processing.

**Request:**
```bash
curl -X POST "http://localhost:8000/upload" \
  -H "accept: application/json" \
  -F "file=@document.pdf"
```

**Response:**
```json
{
  "message": "Document uploaded and processed successfully",
  "filename": "document.pdf",
  "chunks_count": 45,
  "document_ids": ["id1", "id2", ...]
}
```

### 3. Query Documents (Standard Response)

```bash
POST /query
```

Query documents and get a response.

**Request:**
```bash
curl -X POST "http://localhost:8000/query?query=What+is+the+main+topic?" \
  -H "accept: application/json"
```

**Response:**
```json
{
  "query": "What is the main topic?",
  "response": "Based on the documents, the main topic is...",
  "retrieved_documents": [
    {
      "id": "doc-id",
      "score": 0.85,
      "text": "Relevant text snippet...",
      "metadata": {
        "filename": "document.pdf"
      }
    }
  ]
}
```

### 4. Query Documents (Streaming Response)

```bash
POST /query-stream
```

Query documents with streaming response.

**Request:**
```bash
curl -X POST "http://localhost:8000/query-stream?query=What+is+the+main+topic?" \
  -H "accept: text/event-stream"
```

### 5. Get Documents Info

```bash
GET /documents-info
```

Get information about stored documents.

**Response:**
```json
{
  "name": "documents",
  "vectors_count": 150,
  "points_count": 150
}
```

### 6. Clear Database

```bash
DELETE /clear-database
```

Delete all documents from the vector database.

### 7. Custom LLM Query

```bash
POST /custom-llm-query
```

Query with custom system prompt.

**Parameters:**
- `query` (required): The question
- `system_prompt` (optional): Custom system prompt
- `use_retrieval` (optional): Whether to use document retrieval (default: true)
- `top_k` (optional): Number of top results (default: 5)

**Example:**
```bash
curl -X POST "http://localhost:8000/custom-llm-query" \
  -H "accept: application/json" \
  -d "query=Summarize the document&system_prompt=You are an expert summarizer&use_retrieval=true&top_k=3"
```

## Project Structure

```
RAG/
├── main.py                 # FastAPI application
├── config.py              # Configuration settings
├── document_processor.py   # Docling integration for document processing
├── qdrant_handler.py      # Qdrant vector database operations
├── llm_handler.py         # Ollama LLM operations
├── requirements.txt       # Python dependencies
├── .env.example           # Environment variables template
├── .env                   # Local environment variables (create from .env.example)
├── uploaded_docs/         # Directory for uploaded documents
└── README.md             # This file
```

## Configuration Options

### Ollama Models

Popular models to use:

- **LLM Models:**
  - `llama2` - 7B model (faster, lower memory)
  - `llama2:13b` - 13B model (better quality)
  - `mistral` - Mistral 7B (good performance)
  - `neural-chat` - Optimized for chat

- **Embedding Models:**
  - `mxbai-embed-large:latest` - Large embeddings (1024-dim)
  - `all-minilm` - Lighter embeddings (384-dim)
  - `nomic-embed-text` - Good balance

Change models in `.env`:

```env
OLLAMA_LLM_MODEL=llama2
OLLAMA_EMBEDDING_MODEL=mxbai-embed-large:latest
```

### Document Processing Options

Edit `document_processor.py` to adjust:

```python
CHUNK_SIZE = 1000      # Size of text chunks
CHUNK_OVERLAP = 100    # Overlap between chunks
```

## Usage Examples

### Python Client Example

```python
import requests

BASE_URL = "http://localhost:8000"

# Upload document
with open("document.pdf", "rb") as f:
    files = {"file": f}
    response = requests.post(f"{BASE_URL}/upload", files=files)
    print(response.json())

# Query documents
query = "What is the main topic?"
response = requests.post(
    f"{BASE_URL}/query",
    params={"query": query, "top_k": 5}
)
result = response.json()
print(f"Response: {result['response']}")
print(f"Sources: {len(result['retrieved_documents'])} documents")
```

### cURL Examples

```bash
# Upload document
curl -X POST http://localhost:8000/upload \
  -F "file=@document.pdf"

# Query
curl -X POST "http://localhost:8000/query?query=What%20is%20this%20about?"

# Get stats
curl http://localhost:8000/documents-info

# Clear database
curl -X DELETE http://localhost:8000/clear-database
```

## Performance Tips

1. **Chunk Size**: Larger chunks (1500-2000) work better for complex documents
2. **Top-K**: Start with 5, increase for more context
3. **Embedding Model**: Use `mxbai-embed-large` for better quality (slower) or `all-minilm` for speed
4. **LLM Model**: Use llama2 for speed or llama2:13b for better quality
5. **Qdrant**: Use SSD for better vector search performance

## Troubleshooting

### Ollama Connection Error

If you get "Connection refused" errors:

1. Ensure Ollama is running: `ollama serve`
2. Check the base URL in `.env`
3. Verify the port: `http://localhost:11434`

### Qdrant Connection Error

If you get Qdrant connection errors:

1. Ensure Qdrant is running
2. Check URL and API key in `.env`
3. Verify the port: `http://localhost:6333`

### Out of Memory

If you get OOM errors:

1. Use smaller LLM: `ollama pull llama2` (7B instead of 13B)
2. Reduce chunk size
3. Reduce top_k parameter
4. Reduce batch processing

### Slow Responses

If responses are slow:

1. Profile with: `http://localhost:8000/docs` - check timing
2. Use faster model: `neural-chat` or `mistral`
3. Increase Qdrant resources
4. Check network connectivity

## Advanced Usage

### Custom System Prompts

```bash
curl -X POST "http://localhost:8000/custom-llm-query" \
  -d "query=Summarize&system_prompt=You are an expert analyst&use_retrieval=true"
```

### Batch Upload

Create `batch_upload.py`:

```python
import requests
from pathlib import Path

BASE_URL = "http://localhost:8000"
docs_dir = Path("./documents")

for doc_path in docs_dir.glob("**/*"):
    if doc_path.is_file():
        with open(doc_path, "rb") as f:
            files = {"file": f}
            response = requests.post(f"{BASE_URL}/upload", files=files)
            print(f"Uploaded {doc_path.name}: {response.status_code}")
```

## Contributing

Feel free to extend the project with:

- Additional document formats
- Different vector databases
- Alternative LLM providers
- Web frontend
- Database persistence

## License

MIT License

## Support

For issues and questions:

1. Check the Troubleshooting section
2. Review logs in the terminal
3. Check Qdrant dashboard: `http://localhost:6333/dashboard`
4. Check Ollama models: `ollama list`

## Model Information

### LLM (Language Model)
- **Model**: Llama 2
- **Source**: Meta
- **Type**: General-purpose conversational LLM
- **License**: Llama 2 Community License

### Embedding Model
- **Model**: mxbai-embed-large
- **Dimensions**: 1024
- **Purpose**: Converting text to dense vectors for semantic search

## Resources

- [Ollama Documentation](https://github.com/ollama/ollama)
- [Qdrant Documentation](https://qdrant.tech/documentation/)
- [LangChain Documentation](https://python.langchain.com/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Docling Documentation](https://ds4sd.github.io/docling/)
