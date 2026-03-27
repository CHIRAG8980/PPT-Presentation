import asyncio
from pathlib import Path
from typing import Optional

from src.loaders.document_loader import DocumentLoader
from src.processors.text_cleaner import clean_text
from src.processors.chunker import TextChunker
from src.llm.gemini_client import GeminiAsyncClient
from src.generators.ppt_converter import PPTConverter
from src.config import config
from src.utils.logger import get_logger

logger = get_logger(__name__)

class Pipeline:
    """
    Main orchestrator for the PPT Generation pipeline.
    """
    
    def __init__(self, input_file: Path, output_file: Path):
        self.input_file = input_file
        self.output_file = output_file
        
        self.chunker = TextChunker(chunk_size=config.CHUNK_SIZE, overlap=config.CHUNK_OVERLAP)
        self.llm_client = GeminiAsyncClient()
        self.ppt_converter = PPTConverter(output_path=self.output_file)
        
    async def run(self):
        """
        Executes the end-to-end pipeline.
        """
        logger.info(f"Starting pipeline for {self.input_file} -> {self.output_file}")
        
        # 1. Load Document
        raw_text = DocumentLoader.load(self.input_file)
        logger.info(f"Loaded {len(raw_text)} characters from document.")
        
        # 2. Clean Text
        cleaned_text = clean_text(raw_text)
        logger.info("Text cleaning completed.")
        
        # 3. Chunk Text
        chunks = self.chunker.chunk(cleaned_text)
        logger.info(f"Generated {len(chunks)} chunks for LLM processing.")
        
        # 4. Generate HTML Slides (Async Parallel processing)
        # Using aiohttp ClientSession internally to limit concurrency with Semaphore
        html_responses = await self.llm_client.generate_slides_for_chunks(chunks)
        
        if not html_responses:
            logger.error("No valid HTML slides were generated. Aborting pipeline.")
            return
            
        logger.info(f"Received valid HTML structures for {len(html_responses)} out of {len(chunks)} chunks.")
        
        # 5. Build PowerPoint Presentation
        for html_resp in html_responses:
            self.ppt_converter.add_slides_from_html(html_resp)
            
        self.ppt_converter.save()
        logger.info("Pipeline execution completed successfully.")
