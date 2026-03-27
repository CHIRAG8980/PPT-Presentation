import asyncio
import argparse
from pathlib import Path
from src.pipeline import Pipeline
from src.utils.logger import get_logger

logger = get_logger(__name__)

async def main():
    parser = argparse.ArgumentParser(description="Generate PowerPoint from Text using Gemini API.")
    parser.add_argument("--input", "-i", type=str, help="Path to input document (txt, pdf, docx).")
    parser.add_argument("--output", "-o", type=str, default="presentation.pptx", help="Output filename for the PPTX file.")
    
    args = parser.parse_args()
    
    input_val = args.input
    if not input_val:
        input_val = input("Please enter the path to the input document (txt, pdf, docx): ").strip()
        if not input_val:
            logger.error("No input file provided. Exiting.")
            return
            
    input_path = Path(input_val).resolve()
    from src.config import config
    
    if not config.GEMINI_API_KEY:
        logger.error("GEMINI_API_KEY is missing! Please copy .env.example to .env and add your valid Google API key.")
        return
        
    output_path = config.OUTPUT_DIR / args.output
    
    if not input_path.exists():
        logger.error(f"Input path does not exist: {input_path}")
        return
        
    if not input_path.is_file():
        logger.error(f"Input path is not a file: {input_path}")
        return
        
    pipeline = Pipeline(input_file=input_path, output_file=output_path)
    
    try:
        await pipeline.run()
    except Exception as e:
        logger.error(f"Pipeline failed: {str(e)}")

if __name__ == "__main__":
    # Check for asyncio loop closing issues in Windows
    import sys
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
        
    asyncio.run(main())
