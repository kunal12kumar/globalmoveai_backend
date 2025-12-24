"""
Visa model and schema
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from bson import ObjectId


class VisaRequirement(BaseModel):
    """Single visa requirement"""
    requirement: str
    description: Optional[str] = None


class VisaExtractionResult(BaseModel):
    """Visa extraction result schema"""
    country: Optional[str] = None
    visa_type: Optional[str] = None
    required_documents: List[str] = []
    eligibility_rules: List[str] = []
    processing_time: Optional[str] = None
    fees: Optional[str] = None
    restrictions: List[str] = []
    summary: Optional[str] = None
    additional_info: Optional[Dict[str, Any]] = {}


class VisaExtractionRequest(BaseModel):
    """Visa extraction request"""
    url: Optional[str] = None
    user_id: Optional[str] = None
    country: Optional[str] = None


class VisaResultInDB(BaseModel):
    """Visa result stored in database"""
    id: Optional[str] = Field(alias="_id", default=None)
    user_id: Optional[str] = None
    source_type: str  # 'pdf', 'image', 'url'
    source_path: Optional[str] = None
    source_url: Optional[str] = None
    extraction_result: VisaExtractionResult
    raw_text: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}

