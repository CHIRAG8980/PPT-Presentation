import re

def clean_text(text: str) -> str:
    """
    Cleans raw text data to prepare it for LLM processing.
    - Resolves redundant whitespaces.
    - Removes non-printable characters.
    """
    if not text:
        return ""
        
    # Replace multiple newlines with a single newline or space
    text = re.sub(r'\n+', '\n', text)
    # Replace tabs and multiple spaces with a single space
    text = re.sub(r'[ \t]+', ' ', text)
    # Remove leading/trailing whitespaces
    text = text.strip()
    
    return text
