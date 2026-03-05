import os
import logging
from pathlib import Path
from typing import List, Optional
import config

logger = logging.getLogger(__name__)

try:
    from PyPDF2 import PdfReader
    PDF_SUPPORT = True
except ImportError:
    PDF_SUPPORT = False

try:
    from docx import Document
    DOCX_SUPPORT = True
except ImportError:
    DOCX_SUPPORT = False


class DocumentProcessor:
    """Handle document processing with multiple format support."""

    def __init__(self):
        self.upload_dir = Path(config.UPLOAD_DIRECTORY)
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    def extract_text_from_pdf(self, file_path: str) -> Optional[str]:
        """Extract text from PDF."""
        if not PDF_SUPPORT:
            logger.error("PyPDF2 not installed")
            return None
        
        try:
            text = []
            with open(file_path, 'rb') as f:
                reader = PdfReader(f)
                for page in reader.pages:
                    text.append(page.extract_text())
            return '\n'.join(text)
        except Exception as e:
            logger.error(f"Error extracting PDF: {str(e)}")
            return None

    def extract_text_from_docx(self, file_path: str) -> Optional[str]:
        """Extract text from DOCX."""
        if not DOCX_SUPPORT:
            logger.error("python-docx not installed")
            return None
        
        try:
            doc = Document(file_path)
            text = []
            for para in doc.paragraphs:
                text.append(para.text)
            return '\n'.join(text)
        except Exception as e:
            logger.error(f"Error extracting DOCX: {str(e)}")
            return None

    def extract_text_from_txt(self, file_path: str) -> Optional[str]:
        """Extract text from TXT."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            logger.error(f"Error extracting TXT: {str(e)}")
            return None

    def extract_text_from_md(self, file_path: str) -> Optional[str]:
        """Extract text from MD."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            logger.error(f"Error extracting MD: {str(e)}")
            return None

    def extract_text_from_file(self, file_path: str) -> Optional[str]:
        """
        Extract text content from a document.

        Args:
            file_path: Path to the document file

        Returns:
            Extracted text content or None if extraction fails
        """
        try:
            logger.info(f"Processing file: {file_path}")
            
            ext = self.get_file_extension(file_path)
            
            if ext == 'pdf':
                text_content = self.extract_text_from_pdf(file_path)
            elif ext == 'docx':
                text_content = self.extract_text_from_docx(file_path)
            elif ext == 'txt':
                text_content = self.extract_text_from_txt(file_path)
            elif ext == 'md':
                text_content = self.extract_text_from_md(file_path)
            else:
                logger.warning(f"Unsupported file type: {ext}")
                return None
            
            if not text_content:
                logger.warning(f"No text extracted from {file_path}")
                return None

            logger.info(f"Successfully extracted text from {file_path}")
            return text_content

        except Exception as e:
            logger.error(f"Error processing file {file_path}: {str(e)}")
            return None

    def split_text_into_chunks(
        self, text: str, chunk_size: int = 1000, overlap: int = 100
    ) -> List[str]:
        """
        Split text into overlapping chunks.

        Args:
            text: Text to split
            chunk_size: Size of each chunk
            overlap: Overlap between chunks

        Returns:
            List of text chunks
        """
        chunks = []
        start = 0

        while start < len(text):
            end = start + chunk_size
            chunk = text[start:end]
            chunks.append(chunk)
            start = end - overlap

        return chunks

    def process_document(self, file_path: str) -> Optional[List[str]]:
        """
        Process a document and return text chunks.

        Args:
            file_path: Path to the document

        Returns:
            List of text chunks or None if processing fails
        """
        text = self.extract_text_from_file(file_path)
        if not text:
            return None

        chunks = self.split_text_into_chunks(text)
        return chunks

    def save_uploaded_file(self, file_content: bytes, filename: str) -> str:
        """
        Save uploaded file to the upload directory.

        Args:
            file_content: File content in bytes
            filename: Original filename

        Returns:
            Path to saved file
        """
        try:
            file_path = self.upload_dir / filename
            
            with open(file_path, "wb") as f:
                f.write(file_content)

            logger.info(f"File saved: {file_path}")
            return str(file_path)

        except Exception as e:
            logger.error(f"Error saving file: {str(e)}")
            raise

    def get_file_extension(self, filename: str) -> str:
        """Get file extension."""
        return Path(filename).suffix.lower().lstrip(".")

    def is_allowed_extension(self, filename: str) -> bool:
        """Check if file extension is allowed."""
        ext = self.get_file_extension(filename)
        return ext in config.ALLOWED_EXTENSIONS
