import asyncio
import logging
from pathlib import Path
from typing import Optional

import PyPDF2
import pdfplumber
from concurrent.futures import ThreadPoolExecutor

logger = logging.getLogger(__name__)


class PDFProcessor:
    """Service for processing PDF files and extracting text content"""
    
    def __init__(self):
        self.executor = ThreadPoolExecutor(max_workers=4)
    
    async def extract_text(self, file_path: str) -> str:
        """
        Extract text from a PDF file using multiple methods for best results
        """
        try:
            # Try with pdfplumber first (better for complex layouts)
            text = await self._extract_with_pdfplumber(file_path)
            
            # If pdfplumber didn't get much text, try PyPDF2
            if len(text.strip()) < 100:
                logger.info("pdfplumber extracted minimal text, trying PyPDF2")
                text = await self._extract_with_pypdf2(file_path)
            
            return self._clean_text(text)
            
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {str(e)}")
            raise Exception(f"Failed to extract text from PDF: {str(e)}")
    
    async def _extract_with_pdfplumber(self, file_path: str) -> str:
        """Extract text using pdfplumber (better for tables and complex layouts)"""
        def _extract():
            text_content = []
            try:
                with pdfplumber.open(file_path) as pdf:
                    for page_num, page in enumerate(pdf.pages, 1):
                        try:
                            # Extract text
                            page_text = page.extract_text() or ""
                            
                            # Extract tables if present
                            tables = page.extract_tables()
                            if tables:
                                for table in tables:
                                    table_text = self._format_table(table)
                                    page_text += f"\n\nTable on page {page_num}:\n{table_text}\n"
                            
                            if page_text.strip():
                                text_content.append(f"--- Page {page_num} ---\n{page_text}\n")
                                
                        except Exception as e:
                            logger.warning(f"Error extracting from page {page_num}: {str(e)}")
                            continue
                            
            except Exception as e:
                logger.error(f"Error with pdfplumber: {str(e)}")
                raise
                
            return "\n".join(text_content)
        
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(self.executor, _extract)
    
    async def _extract_with_pypdf2(self, file_path: str) -> str:
        """Extract text using PyPDF2 (fallback method)"""
        def _extract():
            text_content = []
            try:
                with open(file_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    
                    for page_num, page in enumerate(pdf_reader.pages, 1):
                        try:
                            page_text = page.extract_text()
                            if page_text.strip():
                                text_content.append(f"--- Page {page_num} ---\n{page_text}\n")
                        except Exception as e:
                            logger.warning(f"Error extracting from page {page_num} with PyPDF2: {str(e)}")
                            continue
                            
            except Exception as e:
                logger.error(f"Error with PyPDF2: {str(e)}")
                raise
                
            return "\n".join(text_content)
        
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(self.executor, _extract)
    
    def _format_table(self, table) -> str:
        """Format extracted table data into readable text"""
        if not table:
            return ""
        
        formatted_rows = []
        for row in table:
            if row:
                # Filter out None values and join with tabs
                clean_row = [str(cell).strip() if cell is not None else "" for cell in row]
                formatted_rows.append("\t".join(clean_row))
        
        return "\n".join(formatted_rows)
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize extracted text"""
        if not text:
            return ""
        
        # Remove excessive whitespace
        lines = []
        for line in text.split('\n'):
            cleaned_line = ' '.join(line.split())
            if cleaned_line:
                lines.append(cleaned_line)
        
        # Join lines and remove excessive line breaks
        cleaned_text = '\n'.join(lines)
        
        # Remove multiple consecutive line breaks
        while '\n\n\n' in cleaned_text:
            cleaned_text = cleaned_text.replace('\n\n\n', '\n\n')
        
        return cleaned_text.strip()
    
    async def get_document_info(self, file_path: str) -> dict:
        """Get basic information about the PDF document"""
        def _get_info():
            try:
                with open(file_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    
                    info = {
                        "page_count": len(pdf_reader.pages),
                        "metadata": pdf_reader.metadata or {},
                        "encrypted": pdf_reader.is_encrypted,
                        "file_size_mb": round(Path(file_path).stat().st_size / (1024 * 1024), 2)
                    }
                    
                    return info
                    
            except Exception as e:
                logger.error(f"Error getting document info: {str(e)}")
                return {"error": str(e)}
        
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(self.executor, _get_info)
