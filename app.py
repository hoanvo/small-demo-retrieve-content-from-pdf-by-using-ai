import os
import tempfile
from typing import List, Optional
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import aiofiles
import uvicorn

from services.pdf_processor import PDFProcessor
from services.bedrock_client import BedrockClient
from config import settings

app = FastAPI(
    title="PDF Content Retrieval Service",
    description="AI-powered PDF content retrieval using AWS Bedrock and Claude 3.5 Sonnet",
    version="1.0.0"
)

# Setup templates and static files
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

# Initialize services
pdf_processor = PDFProcessor()
bedrock_client = BedrockClient()

# Ensure uploads directory exists
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Serve the main upload page"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "pdf-content-retrieval"}


@app.post("/upload-and-query")
async def upload_and_query(
    file: UploadFile = File(...),
    prompt: str = Form(...),
):
    """
    Upload a PDF file and query its content using AI
    """
    # Validate file type
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    if not prompt.strip():
        raise HTTPException(status_code=400, detail="Prompt cannot be empty")
    
    try:
        # Save uploaded file temporarily
        temp_file_path = None
        async with aiofiles.tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as temp_file:
            content = await file.read()
            await temp_file.write(content)
            temp_file_path = temp_file.name
        
        # Extract text from PDF
        pdf_text = await pdf_processor.extract_text(temp_file_path)
        
        if not pdf_text.strip():
            raise HTTPException(status_code=400, detail="Could not extract text from PDF")
        
        # Query using Bedrock
        response = await bedrock_client.query_content(pdf_text, prompt)
        
        # Clean up temporary file
        if temp_file_path and os.path.exists(temp_file_path):
            os.unlink(temp_file_path)
        
        return {
            "filename": file.filename,
            "prompt": prompt,
            "response": response,
            "status": "success"
        }
    
    except Exception as e:
        # Clean up temporary file in case of error
        if temp_file_path and os.path.exists(temp_file_path):
            os.unlink(temp_file_path)
        
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")


@app.post("/query-content")
async def query_content(
    text_content: str = Form(...),
    prompt: str = Form(...)
):
    """
    Query provided text content directly using AI
    """
    if not text_content.strip():
        raise HTTPException(status_code=400, detail="Text content cannot be empty")
    
    if not prompt.strip():
        raise HTTPException(status_code=400, detail="Prompt cannot be empty")
    
    try:
        response = await bedrock_client.query_content(text_content, prompt)
        
        return {
            "prompt": prompt,
            "response": response,
            "status": "success"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")


@app.get("/api/docs")
async def get_api_docs():
    """Return API documentation"""
    return {
        "endpoints": {
            "/": "Main upload page (GET)",
            "/health": "Health check (GET)",
            "/upload-and-query": "Upload PDF and query content (POST)",
            "/query-content": "Query text content directly (POST)",
        },
        "parameters": {
            "upload-and-query": {
                "file": "PDF file to upload (multipart/form-data)",
                "prompt": "Query prompt for AI analysis"
            },
            "query-content": {
                "text_content": "Text content to analyze",
                "prompt": "Query prompt for AI analysis"
            }
        }
    }


if __name__ == "__main__":
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
