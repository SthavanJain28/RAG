# RAG Chatbot Setup Script for Windows
Write-Host "================================" -ForegroundColor Cyan
Write-Host "RAG Chatbot Setup" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "Error: Python is not installed" -ForegroundColor Red
    exit 1
}
Write-Host "✓ Python found" -ForegroundColor Green

# Create .env if needed
if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "✓ Created .env file" -ForegroundColor Green
}

# Create venv
if (-not (Test-Path "venv")) {
    python -m venv venv
    Write-Host "✓ Virtual environment created" -ForegroundColor Green
}

# Activate venv
& ".\venv\Scripts\Activate.ps1"

# Install requirements
pip install -r requirements.txt
Write-Host "✓ Dependencies installed" -ForegroundColor Green

# Create uploads folder
New-Item -ItemType Directory -Path "uploaded_docs" -Force | Out-Null
Write-Host "✓ Created uploaded_docs directory" -ForegroundColor Green

Write-Host ""
Write-Host "Setup complete! Run: python main.py" -ForegroundColor Green
