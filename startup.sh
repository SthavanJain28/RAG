#!/bin/bash
# Startup script for RAG Chatbot

echo "================================"
echo "RAG Chatbot Startup Script"
echo "================================"

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

echo "✓ Python 3 found"

# Check if .env file exists
if [ ! -f .env ]; then
    echo "Creating .env from .env.example..."
    cp .env.example .env
    echo "✓ .env created - please update with your configuration"
fi

# Install dependencies if needed
if ! python3 -c "import fastapi" 2>/dev/null; then
    echo "Installing Python dependencies..."
    pip install -r requirements.txt
    echo "✓ Dependencies installed"
else
    echo "✓ Dependencies already installed"
fi

# Create uploaded_docs directory
if [ ! -d "uploaded_docs" ]; then
    mkdir -p uploaded_docs
    echo "✓ Created uploaded_docs directory"
fi

echo ""
echo "================================"
echo "Setup Instructions"
echo "================================"
echo ""
echo "1. Start Docker services (in another terminal):"
echo "   docker-compose up -d"
echo ""
echo "2. Pull Ollama models (after Ollama is running):"
echo "   ollama pull llama2"
echo "   ollama pull mxbai-embed-large:latest"
echo ""
echo "3. Start the FastAPI server:"
echo "   python main.py"
echo ""
echo "4. Access the API:"
echo "   http://localhost:8000/docs"
echo ""
