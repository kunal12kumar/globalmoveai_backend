"""
Document model and schema
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from bson import ObjectId


class DocumentValidationIssue(BaseModel):
    """Single validation issue"""
    field: str
    issue_type: str  # 'missing', 'mismatch', 'format_error', 'quality'
    description: str
    suggestion: Optional[str] = None


class DocumentValidationResult(BaseModel):
    """Document validation result"""
    is_valid: bool
    confidence_score: float = 0.0
    issues: List[DocumentValidationIssue] = []
    extracted_fields: Dict[str, Any] = {}
    summary: Optional[str] = None


class DocumentValidationRequest(BaseModel):
    """Document validation request"""
    document_type: str  # 'passport', 'id', 'visa', 'other'
    user_id: Optional[str] = None


class FormField(BaseModel):
    """Form field extracted from document"""
    field_name: str
    field_type: str  # 'text', 'date', 'number', 'checkbox'
    field_value: Optional[str] = None
    coordinates: Optional[Dict[str, float]] = None


class FormAutofillResult(BaseModel):
    """Form autofill result"""
    extracted_fields: List[FormField] = []
    filled_data: Dict[str, Any] = {}
    confidence_score: float = 0.0
    unfilled_fields: List[str] = []


class DocumentInDB(BaseModel):
    """Document stored in database"""
    id: Optional[str] = Field(alias="_id", default=None)
    user_id: Optional[str] = None
    document_type: str
    file_path: str
    validation_result: Optional[DocumentValidationResult] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}

