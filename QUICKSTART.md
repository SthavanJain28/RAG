# Quick Start Guide - RAG Chatbot

Get your RAG Chatbot running in 5 minutes!

## Prerequisites

- Python 3.10+
- Docker & Docker Compose
- 8GB+ RAM

## Step 1: Start Services (2 minutes)

```bash
# Start Ollama and Qdrant
docker-compose up -d

# Wait 30 seconds for services to start
```

## Step 2: Pull Models (2-3 minutes)

```bash
# Pull LLM and embedding models
ollama pull llama2
ollama pull mxbai-embed-large
```

## Step 3: Setup & Run Application (1 minute)

### On Windows (PowerShell):
```powershell
# Run startup script
.\startup.ps1

# Then run the server
python main.py
```

### On Linux/Mac (Bash):
```bash
# Run startup script
bash startup.sh

# Then run the server
python main.py
```

## Step 4: Access the API

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Quick Test

### Upload a document:
```bash
curl -X POST "http://localhost:8000/upload" \
  -F "file=@your_document.pdf"
```

### Query:
```bash
curl -X POST "http://localhost:8000/query?query=What%20is%20this%20about?"
```

### Using Python Client:
```bash
python client_example.py
```

### Run Full Test Suite:
```bash
python test_api.py
```

## Troubleshooting

### Port Already in Use
```bash
# Change port in .env
API_PORT=8001
```

### Ollama Not Responding
```bash
# Check if Ollama container is running
docker ps

# View logs
docker logs rag-ollama
```

### Qdrant Connection Error
```bash
# Restart Qdrant
docker restart rag-qdrant
```

### Out of Memory
- Use smaller model: `ollama pull mistral` (5.4B)
- Reduce `top_k` in queries
- Close other applications

## API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/health` | Check API status |
| POST | `/upload` | Upload document |
| POST | `/query` | Query documents |
| POST | `/query-stream` | Query with streaming |
| GET | `/documents-info` | Get database info |
| DELETE | `/clear-database` | Delete all documents |
| POST | `/custom-llm-query` | Query with custom prompt |

## Next Steps

1. **Explore the API**: Visit http://localhost:8000/docs
2. **Upload Documents**: Use `/upload` endpoint or Python client
3. **Query Documents**: Use `/query` endpoint
4. **Check Status**: Use `/documents-info` endpoint
5. **Customize**: Edit `config.py` for custom settings

## Tips

1. **Better Responses**: Use `llama2:13b` instead of `llama2` (requires more RAM)
2. **Faster Queries**: Use `neural-chat` model
3. **Accurate Embeddings**: `mxbai-embed-large` is good quality
4. **Batch Upload**: Use `batch_upload.py` script
5. **Monitor**: Check Qdrant dashboard at http://localhost:6333/dashboard

## Support

- Check logs in terminal
- Review README.md for detailed documentation
- Check Docker logs: `docker logs <container_name>`

---

**Happy Querying! 🎉**
