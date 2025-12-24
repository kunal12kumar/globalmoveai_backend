"""
Text cleaning and preprocessing utilities
"""
import re
from typing import Optional


def clean_extracted_text(text: str) -> str:
    """
    Clean extracted text from OCR or PDF
    
    Args:
        text: Raw text to clean
        
    Returns:
        Cleaned text
    """
    if not text:
        return ""
    
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove special characters but keep punctuation
    text = re.sub(r'[^\w\s\-.,;:!?()\[\]{}@#$%&*+=/<>\'\"\\]', '', text)
    
    # Remove multiple consecutive newlines
    text = re.sub(r'\n\s*\n', '\n\n', text)
    
    # Trim whitespace
    text = text.strip()
    
    return text


def extract_emails(text: str) -> list:
    """
    Extract email addresses from text
    
    Args:
        text: Text to extract emails from
        
    Returns:
        List of email addresses
    """
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    return re.findall(email_pattern, text)


def extract_phone_numbers(text: str) -> list:
    """
    Extract phone numbers from text
    
    Args:
        text: Text to extract phone numbers from
        
    Returns:
        List of phone numbers
    """
    phone_pattern = r'\+?[\d\s\-\(\)]{10,}'
    return re.findall(phone_pattern, text)


def extract_dates(text: str) -> list:
    """
    Extract dates from text
    
    Args:
        text: Text to extract dates from
        
    Returns:
        List of dates
    """
    # Common date patterns
    patterns = [
        r'\d{1,2}[-/]\d{1,2}[-/]\d{2,4}',  # DD-MM-YYYY or MM-DD-YYYY
        r'\d{4}[-/]\d{1,2}[-/]\d{1,2}',    # YYYY-MM-DD
        r'\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2},? \d{4}\b',  # Month DD, YYYY
    ]
    
    dates = []
    for pattern in patterns:
        dates.extend(re.findall(pattern, text, re.IGNORECASE))
    
    return dates


def truncate_text(text: str, max_length: int = 5000) -> str:
    """
    Truncate text to maximum length
    
    Args:
        text: Text to truncate
        max_length: Maximum length
        
    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text
    
    return text[:max_length] + "..."


def normalize_whitespace(text: str) -> str:
    """
    Normalize whitespace in text
    
    Args:
        text: Text to normalize
        
    Returns:
        Normalized text
    """
    # Replace multiple spaces with single space
    text = re.sub(r' +', ' ', text)
    
    # Replace multiple newlines with double newline
    text = re.sub(r'\n+', '\n\n', text)
    
    return text.strip()

