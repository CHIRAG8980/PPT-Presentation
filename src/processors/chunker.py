from typing import List
from src.utils.logger import get_logger

logger = get_logger(__name__)

class TextChunker:
    """
    Splits long text into manageable chunks using a word-based approach with overlap.
    """
    
    def __init__(self, chunk_size: int = 3000, overlap: int = 300):
        """
        Args:
            chunk_size (int): Max number of words per chunk.
            overlap (int): Number of overlapping words between consecutive chunks.
        """
        if chunk_size <= overlap:
            raise ValueError("chunk_size must be greater than overlap.")
            
        self.chunk_size = chunk_size
        self.overlap = overlap
        
    def chunk(self, text: str) -> List[str]:
        """
        Splits text into chunks preserving context overlap.
        """
        if not text:
            return []
            
        words = text.split()
        total_words = len(words)
        
        if total_words <= self.chunk_size:
            logger.info(f"Text length ({total_words} words) is smaller than chunk size. Returning single chunk.")
            return [text]
            
        chunks = []
        start_idx = 0
        
        while start_idx < total_words:
            end_idx = min(start_idx + self.chunk_size, total_words)
            chunk_text = " ".join(words[start_idx:end_idx])
            chunks.append(chunk_text)
            
            logger.debug(f"Created chunk {len(chunks)} from word {start_idx} to {end_idx}")
            
            if end_idx == total_words:
                break
                
            # Move the window forward, subtracting overlap
            start_idx = end_idx - self.overlap
            
        logger.info(f"Split text into {len(chunks)} chunks.")
        return chunks
