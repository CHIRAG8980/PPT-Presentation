import os
from pathlib import Path
from src.utils.logger import get_logger

logger = get_logger(__name__)

class DocumentLoader:
    """
    A unified document loader handle txt, pdf, docx files.
    """
    
    @staticmethod
    def load(file_path: Path | str) -> str:
        file_path = Path(file_path)
        if not file_path.exists():
            logger.error(f"File not found: {file_path}")
            raise FileNotFoundError(f"File not found: {file_path}")
            
        ext = file_path.suffix.lower()
        
        logger.info(f"Loading document: {file_path}")
        try:
            if ext == '.txt':
                return DocumentLoader._load_txt(file_path)
            elif ext == '.pdf':
                return DocumentLoader._load_pdf(file_path)
            elif ext == '.docx':
                return DocumentLoader._load_docx(file_path)
            else:
                logger.error(f"Unsupported file format: {ext}")
                raise ValueError(f"Unsupported file format: {ext}")
        except Exception as e:
            logger.error(f"Error loading {file_path}: {str(e)}")
            raise
            
    @staticmethod
    def _load_txt(file_path: Path) -> str:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
            
    @staticmethod
    def _load_pdf(file_path: Path) -> str:
        try:
            import fitz  # PyMuPDF
        except ImportError:
            logger.error("PyMuPDF is required. Please install it using `pip install PyMuPDF`.")
            raise
        
        doc = fitz.open(file_path)
        text_parts = []
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            text_parts.append(page.get_text())
        doc.close()
        return "\n".join(text_parts)
            
    @staticmethod
    def _load_docx(file_path: Path) -> str:
        try:
            import docx
        except ImportError:
            logger.error("python-docx is required. Please install it using `pip install python-docx`.")
            raise
            
        doc = docx.Document(file_path)
        return "\n".join([para.text for para in doc.paragraphs])
