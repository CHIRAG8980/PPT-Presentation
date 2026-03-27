from bs4 import BeautifulSoup
from pptx import Presentation
from pptx.util import Inches, Pt
from pathlib import Path
from typing import List

from src.utils.logger import get_logger

logger = get_logger(__name__)

class PPTConverter:
    """
    Parses HTML slides structure and generates a PowerPoint presentation.
    """
    
    def __init__(self, output_path: Path):
        self.output_path = output_path
        self.prs = Presentation()
        
    def add_slides_from_html(self, html_content: str):
        """
        Parses HTML and appends slides to the presentation.
        """
        if not html_content:
            logger.warning("Empty HTML content received. Skipping.")
            return
            
        soup = BeautifulSoup(html_content, 'html.parser')
        sections = soup.find_all('section', class_='slide')
        
        logger.info(f"Found {len(sections)} slides in HTML content.")
        
        for idx, section in enumerate(sections):
            self._create_slide(section, idx)

    def _create_slide(self, section_soup, idx: int):
        """
        Creates a single slide from a beautifulsoup section element.
        """
        # Use slide layout 1 (Title and Content)
        slide_layout = self.prs.slide_layouts[1]
        slide = self.prs.slides.add_slide(slide_layout)
        
        # Extract title
        title_tag = section_soup.find('h1')
        title_text = title_tag.get_text(strip=True) if title_tag else "Untitled Slide"
        
        title_shape = slide.shapes.title
        title_shape.text = title_text
        
        # Extract bullets
        body_shape = slide.shapes.placeholders[1]
        text_frame = body_shape.text_frame
        
        ul_tag = section_soup.find('ul')
        if ul_tag:
            li_tags = ul_tag.find_all('li')
            for i, li in enumerate(li_tags):
                # The first bullet uses the existing paragraph, subsequent bullets need add_paragraph()
                p = text_frame.paragraphs[0] if i == 0 else text_frame.add_paragraph()
                p.text = li.get_text(strip=True)
                p.level = 0
                # Optional styling
                p.font.size = Pt(24)
        else:
            logger.debug(f"Slide {idx+1} '{title_text}' has no bullet points.")
            
    def save(self):
        """
        Saves the PowerPoint file to the output directory.
        """
        try:
            self.prs.save(str(self.output_path))
            logger.info(f"Successfully saved presentation to {self.output_path}")
        except Exception as e:
            logger.error(f"Failed to save PPTX: {str(e)}")
            raise
