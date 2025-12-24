"""
Cultural intelligence model and schema
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from bson import ObjectId


class CulturalBrief(BaseModel):
    """Cultural brief for a country"""
    country: str
    greeting_etiquette: List[str] = []
    social_norms: List[str] = []
    safety_laws: List[str] = []
    workplace_behavior: List[str] = []
    dos: List[str] = []
    donts: List[str] = []
    language_tips: Optional[List[str]] = []
    business_culture: Optional[List[str]] = []
    dining_etiquette: Optional[List[str]] = []
    gift_giving: Optional[List[str]] = []
    dress_code: Optional[List[str]] = []
    summary: Optional[str] = None


class CulturalBriefRequest(BaseModel):
    """Cultural brief request"""
    country: str
    user_id: Optional[str] = None
    specific_topics: Optional[List[str]] = []


class CulturalBriefInDB(BaseModel):
    """Cultural brief stored in database"""
    id: Optional[str] = Field(alias="_id", default=None)
    user_id: Optional[str] = None
    country: str
    brief: CulturalBrief
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}

