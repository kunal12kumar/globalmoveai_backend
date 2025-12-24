"""
User model and schema
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Dict, Any
from datetime import datetime
from bson import ObjectId


class UserBase(BaseModel):
    """Base user schema"""
    email: EmailStr
    full_name: str
    country: Optional[str] = None
    phone: Optional[str] = None


class UserCreate(UserBase):
    """User creation schema"""
    password: Optional[str] = None


class UserLogin(BaseModel):
    """User login schema"""
    email: EmailStr
    password: str


class UserResponse(UserBase):
    """User response schema"""
    id: str
    created_at: datetime


class UserProfileData(BaseModel):
    """User profile data for form autofill"""
    full_name: str
    date_of_birth: Optional[str] = None
    nationality: Optional[str] = None
    passport_number: Optional[str] = None
    passport_expiry: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    address: Optional[str] = None
    occupation: Optional[str] = None
    employer: Optional[str] = None
    additional_data: Optional[Dict[str, Any]] = {}


class GoogleAuthRequest(BaseModel):
    """Google OAuth token request"""
    token: str


class UserInDB(UserBase):
    """User database model"""
    # Store MongoDB ObjectId as string for Pydantic v2 compatibility
    id: Optional[str] = Field(alias="_id", default=None)
    hashed_password: Optional[str] = None
    google_id: Optional[str] = None
    auth_provider: Optional[str] = "email"  # "email" or "google"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    profile_data: Optional[UserProfileData] = None

