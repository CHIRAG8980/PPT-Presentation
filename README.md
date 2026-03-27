# PPT Generation 🚀

An AI-powered PowerPoint presentation generator that converts text, PDF, and Word documents into structured slides using the Google Gemini API.

## Features ✨

- **Multi-format Support**: Process `.txt`, `.pdf`, and `.docx` files.
- **Intelligent Chunking**: Handles large documents by splitting them into manageable chunks for the LLM.
- **Gemini AI Integration**: Uses advanced AI to extract key points and structure them into slides.
- **Async Processing**: High-performance asynchronous pipeline.
- **Structured Output**: Generates clean, professional `.pptx` files using `python-pptx`.
- **Robust Error Handling**: Includes retry mechanisms and detailed logging.

## Project Structure 📂

```text
PPT Generation/
├── inputs/            # Place your source documents here
├── outputs/           # Generated presentations will appear here
├── src/               # Source code
│   ├── generators/    # PPTX generation logic
│   ├── llm/          # Gemini API interaction
│   ├── loaders/       # File loading (PDF, DOCX, TXT)
│   ├── processors/    # Text processing and chunking
│   ├── utils/         # Logging and helper functions
│   ├── config.py      # Configuration management
│   └── pipeline.py    # Main orchestration logic
├── main.py            # Entry point
├── .env               # Environment variables (API Keys)
├── requirements.txt   # Python dependencies
└── .gitignore         # Git ignore rules
```

## Getting Started 🛠️

### Prerequisites

- Python 3.8+
- Google Gemini API Key

### Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd "PPT Generation"
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   - Copy `.env.example` to `.env`.
   - Add your `GEMINI_API_KEY` to the `.env` file.

### Usage 🚀

Run the generator using the following command:

```bash
python main.py --input inputs/your_document.pdf --output my_presentation.pptx
```

If no arguments are provided, the script will prompt you for the input path.

## Dependencies 📦

- `aiohttp`: Async HTTP requests for Gemini API.
- `beautifulsoup4`: HTML parsing for slide content.
- `python-pptx`: Powerpoint file generation.
- `tenacity`: Retry logic for API calls.
- `PyMuPDF (fitz)`: PDF text extraction.
- `python-docx`: Word document extraction.
- `pydantic`: Data validation and settings.

## License 📄

[MIT License](LICENSE)
