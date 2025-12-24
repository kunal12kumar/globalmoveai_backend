"""
PDF utility functions for reading and processing PDF files
"""
import io
from typing import Optional, List
from PyPDF2 import PdfReader, PdfWriter
from pypdf import PdfReader as PyPdfReader
import os


async def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract text from PDF file
    
    Args:
        file_path: Path to PDF file
        
    Returns:
        Extracted text content
    """
    try:
        reader = PdfReader(file_path)
        text = ""
        
        for page in reader.pages:
            text += page.extract_text() + "\n"
        
        return text.strip()
    except Exception as e:
        print(f"Error extracting text from PDF: {e}")
        # Try alternative library
        try:
            reader = PyPdfReader(file_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text.strip()
        except Exception as e2:
            print(f"Alternative PDF extraction also failed: {e2}")
            return ""


async def pdf_page_count(file_path: str) -> int:
    """
    Get number of pages in PDF
    
    Args:
        file_path: Path to PDF file
        
    Returns:
        Number of pages
    """
    try:
        reader = PdfReader(file_path)
        return len(reader.pages)
    except Exception as e:
        print(f"Error counting PDF pages: {e}")
        return 0


async def save_pdf(content: bytes, output_path: str) -> bool:
    """
    Save PDF content to file
    
    Args:
        content: PDF content as bytes
        output_path: Path to save PDF
        
    Returns:
        True if successful, False otherwise
    """
    try:
        with open(output_path, 'wb') as f:
            f.write(content)
        return True
    except Exception as e:
        print(f"Error saving PDF: {e}")
        return False


def is_pdf_file(filename: str) -> bool:
    """
    Check if file is a PDF
    
    Args:
        filename: Filename to check
        
    Returns:
        True if PDF, False otherwise
    """
    return filename.lower().endswith('.pdf')

