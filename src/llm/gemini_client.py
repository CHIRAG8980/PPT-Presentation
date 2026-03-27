import asyncio
import aiohttp
from tenacity import retry, wait_exponential, stop_after_attempt, retry_if_exception_type
from typing import List, Optional
import json

from src.config import config
from src.utils.logger import get_logger

logger = get_logger(__name__)

# Prompt forcing strict HTML output
PROMPT_TEMPLATE = """
You are an expert presentation generator. Your task is to summarize the following text and convert it into structured HTML slides.

STRICT INSTRUCTIONS:
1. Output ONLY valid HTML. Do not include markdown code block wrappers (like ```html).
2. Each slide MUST be enclosed in a <section class="slide"> tag.
3. Each slide MUST have one <h1> tag for the title.
4. Each slide MUST have a <ul> list containing EXACTLY 4 to 5 <li> elements representing the key bullet points.
5. Do not include any introductory or concluding text. Only output the <section> tags.
6. The content should be concise, professional, and suitable for a PowerPoint presentation.

TEXT TO SUMMARIZE:
{text}
"""

class GeminiAsyncClient:
    """
    A robust, asynchronous client for the Gemini API.
    Handles parallel processing, rate limiting via Semaphore, and retries.
    """
    
    def __init__(self):
        self.api_key = config.GEMINI_API_KEY
        self.model = config.GEMINI_MODEL
        self.semaphore = asyncio.Semaphore(config.MAX_CONCURRENCY)
        self.url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"
        
    @retry(
        wait=wait_exponential(multiplier=1, min=2, max=10),
        stop=stop_after_attempt(3),
        retry=retry_if_exception_type((aiohttp.ClientError, asyncio.TimeoutError)),
        reraise=True
    )
    async def _call_api(self, session: aiohttp.ClientSession, chunk: str) -> Optional[str]:
        """
        Makes a single API call to Gemini with retry logic.
        """
        prompt = PROMPT_TEMPLATE.format(text=chunk)
        payload = {
            "contents": [{
                "parts": [{"text": prompt}]
            }],
            "generationConfig": {
                "temperature": 0.2,
            }
        }
        
        async with self.semaphore:
            logger.debug("Sending request to Gemini API...")
            try:
                # Add a timeout of 60 seconds per API call to prevent hanging
                async with session.post(self.url, json=payload, timeout=60) as response:
                    response.raise_for_status()
                    data = await response.json()
                    
                    if "candidates" in data and len(data["candidates"]) > 0:
                        content_parts = data["candidates"][0].get("content", {}).get("parts", [])
                        if content_parts:
                            return content_parts[0].get("text", "")
                    
                    logger.warning(f"Unexpected API response format: {data}")
                    return None
                    
            except Exception as e:
                logger.error(f"Error during API call: {str(e)}")
                raise

    async def generate_slides_for_chunks(self, chunks: List[str]) -> List[str]:
        """
        Processes multiple text chunks in parallel using the Gemini API.
        """
        # Create a single session for all tasks to reuse connections
        connector = aiohttp.TCPConnector(limit=config.MAX_CONCURRENCY)
        async with aiohttp.ClientSession(connector=connector) as session:
            tasks = []
            for i, chunk in enumerate(chunks):
                logger.info(f"Scheduling chunk {i+1}/{len(chunks)} for generation.")
                task = asyncio.create_task(self._process_chunk_with_fallback(session, chunk, i))
                tasks.append(task)
                
            # Gather all tasks, allowing some to fail gracefully if they exceed retries
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            valid_results = []
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    logger.error(f"Chunk {i+1} failed permanently after retries: {str(result)}")
                elif result:
                    valid_results.append(result)
                    
            return valid_results
            
    async def _process_chunk_with_fallback(self, session: aiohttp.ClientSession, chunk: str, index: int) -> Optional[str]:
        """
        Wrapper to handle the retry decorator and catch permanent failures.
        """
        try:
            result = await self._call_api(session, chunk)
            logger.info(f"Successfully generated slides for chunk {index+1}.")
            return result
        except Exception as e:
            logger.error(f"Failed to generate slides for chunk {index+1}. Error: {str(e)}")
            return None
