# GlobalMove AI - Backend

FastAPI backend for GlobalMove AI with AI-powered document processing.

## Quick Start

### 1. Install Dependencies

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (macOS/Linux)
source venv/bin/activate

# Install packages
pip install -r requirements.txt
```

### 2. Install Tesseract OCR

- **Windows:** Download from https://github.com/UB-Mannheim/tesseract/wiki
- **macOS:** `brew install tesseract`
- **Linux:** `sudo apt-get install tesseract-ocr`

### 3. Setup MongoDB

- Local: Install and run MongoDB
- Cloud: Use MongoDB Atlas

### 4. Configure Environment

Copy `env_example.txt` to `.env` and add your keys:

```env
MONGODB_URI=mongodb://localhost:27017/globalmove
GROQ_API_KEY=your_groq_api_key
ELEVENLABS_API_KEY=your_elevenlabs_key (optional)
JWT_SECRET=your_secret_key
```

### 5. Run Server

```bash
python main.py
```

Server: http://localhost:8000
Docs: http://localhost:8000/docs

## Project Structure

- `main.py` - FastAPI app entry point
- `api/` - API route handlers
- `services/` - Business logic (OCR, AI, etc.)
- `database/` - MongoDB configuration
- `models/` - Pydantic data models
- `utils/` - Helper functions
- `uploads/` - File upload storage

## Key Technologies

- FastAPI - Web framework
- Motor - Async MongoDB driver
- LangChain - LLM orchestration
- Groq - LLM inference
- Tesseract - OCR engine
- PyPDF2 - PDF processing

