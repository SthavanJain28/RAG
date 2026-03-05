"""
Batch upload multiple documents to the RAG Chatbot
Usage: python batch_upload.py [directory_path]
"""

import os
import sys
import requests
from pathlib import Path
from typing import List
import time

BASE_URL = "http://localhost:8000"
ALLOWED_EXTENSIONS = {"pdf", "txt", "docx", "doc", "md"}

def get_files_to_upload(directory: str) -> List[Path]:
    """Get all allowed files from directory."""
    dir_path = Path(directory)
    
    if not dir_path.exists():
        raise FileNotFoundError(f"Directory not found: {directory}")
    
    files = []
    for ext in ALLOWED_EXTENSIONS:
        files.extend(dir_path.glob(f"**/*.{ext}"))
    
    return sorted(files)

def upload_file(file_path: Path) -> bool:
    """Upload a single file."""
    try:
        print(f"Uploading: {file_path.name}...", end=" ")
        
        with open(file_path, "rb") as f:
            files = {"file": f}
            response = requests.post(f"{BASE_URL}/upload", files=files)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✓ Success ({result['chunks_count']} chunks)")
            return True
        else:
            print(f"✗ Failed (HTTP {response.status_code})")
            print(f"  Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return False

def main():
    """Main function."""
    # Get directory from command line or use current directory
    if len(sys.argv) > 1:
        directory = sys.argv[1]
    else:
        directory = "."
    
    print("\n" + "=" * 60)
    print("  Batch Upload Documents to RAG Chatbot")
    print("=" * 60 + "\n")
    
    # Check API connectivity
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code != 200:
            raise Exception("API not responding")
    except Exception as e:
        print(f"Error: Cannot connect to API at {BASE_URL}")
        print(f"Make sure the FastAPI server is running: python main.py")
        return
    
    # Get files
    try:
        files = get_files_to_upload(directory)
    except FileNotFoundError as e:
        print(f"Error: {str(e)}")
        return
    
    if not files:
        print(f"No documents found in {directory}")
        print(f"Supported formats: {', '.join(ALLOWED_EXTENSIONS)}")
        return
    
    print(f"Found {len(files)} document(s) to upload:\n")
    for f in files:
        print(f"  - {f}")
    
    print(f"\nUploading...\n")
    
    # Upload files
    successful = 0
    failed = 0
    
    for i, file_path in enumerate(files, 1):
        print(f"[{i}/{len(files)}] ", end="")
        
        if upload_file(file_path):
            successful += 1
        else:
            failed += 1
        
        # Small delay between uploads
        if i < len(files):
            time.sleep(1)
    
    # Summary
    print("\n" + "=" * 60)
    print("  Upload Summary")
    print("=" * 60)
    print(f"Total:      {len(files)}")
    print(f"Successful: {successful}")
    print(f"Failed:     {failed}")
    print("=" * 60 + "\n")
    
    if successful == len(files):
        print("✓ All documents uploaded successfully!")
    else:
        print(f"⚠ {failed} document(s) failed to upload")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nBatch upload cancelled by user.")
    except Exception as e:
        print(f"\nUnexpected error: {str(e)}")
