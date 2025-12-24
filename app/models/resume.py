"""
Resume model and schema
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from bson import ObjectId


class ResumeSection(BaseModel):
    """Single resume section"""
    title: str
    content: str


class ResumeConversionResult(BaseModel):
    """Resume conversion result"""
    target_country: str
    format_type: str  # 'US', 'UK', 'EU', 'Asia', etc.
    converted_text: str
    sections: List[ResumeSection] = []
    recommendations: List[str] = []
    summary: Optional[str] = None


class ResumeConversionRequest(BaseModel):
    """Resume conversion request"""
    target_country: str
    user_id: Optional[str] = None
    additional_instructions: Optional[str] = None


class ResumeInDB(BaseModel):
    """Resume stored in database"""
    id: Optional[str] = Field(alias="_id", default=None)
    user_id: Optional[str] = None
    original_file_path: str
    original_text: str
    conversion_result: Optional[ResumeConversionResult] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}

