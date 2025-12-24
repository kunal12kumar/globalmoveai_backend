"""
Authentication API endpoints
"""
from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import RedirectResponse
from app.models.user import UserCreate, UserLogin, UserResponse, UserInDB, GoogleAuthRequest
from app.database.mongo import MongoDB, USERS_COLLECTION
from utils.auth import verify_password, get_password_hash, create_access_token, decode_access_token
from datetime import datetime
from typing import Optional
import os
import httpx
from bson import ObjectId
from dotenv import load_dotenv

load_dotenv()

router = APIRouter(prefix="/auth", tags=["Authentication"])
security = HTTPBearer()


async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    """
    Get current user from JWT token
    
    Args:
        credentials: HTTP bearer credentials
        
    Returns:
        User data
        
    Raises:
        HTTPException: If token is invalid
    """
    token = credentials.credentials
    payload = decode_access_token(token)
    
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )
    
    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )
    
    # Get user from database (convert string ID to ObjectId)
    users_collection = MongoDB.get_collection(USERS_COLLECTION)
    try:
        mongo_id = ObjectId(user_id)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user ID in token"
        )

    user = await users_collection.find_one({"_id": mongo_id})
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    return user


@router.post("/register", response_model=dict, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate):
    """
    Register a new user
    
    Args:
        user_data: User registration data
        
    Returns:
        Success message and user ID
    """
    users_collection = MongoDB.get_collection(USERS_COLLECTION)
    
    # Check if user already exists
    existing_user = await users_collection.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Hash password if provided
    hashed_password = None
    if user_data.password:
        hashed_password = get_password_hash(user_data.password)
    
    # Create user document
    user_dict = {
        "email": user_data.email,
        "full_name": user_data.full_name,
        "country": user_data.country,
        "phone": user_data.phone,
        "hashed_password": hashed_password,
        "auth_provider": "email",
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    # Insert user
    result = await users_collection.insert_one(user_dict)
    user_id = str(result.inserted_id)
    
    # Create access token
    access_token = create_access_token(data={"sub": user_id})
    
    return {
        "message": "User registered successfully",
        "user_id": user_id,
        "access_token": access_token,
        "token_type": "bearer"
    }


@router.post("/login", response_model=dict)
async def login(credentials: UserLogin):
    """
    Login user and return JWT token
    
    Args:
        credentials: User login credentials
        
    Returns:
        Access token and user info
    """
    users_collection = MongoDB.get_collection(USERS_COLLECTION)
    
    # Find user by email
    user = await users_collection.find_one({"email": credentials.email})
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    # Verify password
    if user.get("auth_provider") == "google":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This account uses Google sign-in. Please use Google to sign in."
        )
    
    if not user.get("hashed_password") or not verify_password(credentials.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    # Create access token
    user_id = str(user["_id"])
    access_token = create_access_token(data={"sub": user_id})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user_id,
            "email": user["email"],
            "full_name": user["full_name"]
        }
    }


@router.get("/me", response_model=dict)
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """
    Get current user information
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        User information
    """
    return {
        "id": str(current_user["_id"]),
        "email": current_user["email"],
        "full_name": current_user["full_name"],
        "country": current_user.get("country"),
        "phone": current_user.get("phone"),
        "created_at": current_user["created_at"]
    }


@router.get("/user/{user_id}/data")
async def get_user_data(user_id: str, current_user: dict = Depends(get_current_user)):
    """
    Get user data including profile information
    
    Args:
        user_id: User ID
        current_user: Current authenticated user
        
    Returns:
        User data
    """
    # Check if requesting own data
    if str(current_user["_id"]) != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this user's data"
        )
    
    users_collection = MongoDB.get_collection(USERS_COLLECTION)
    try:
        mongo_id = ObjectId(user_id)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user ID format"
        )

    user = await users_collection.find_one({"_id": mongo_id})
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return {
        "id": str(user["_id"]),
        "email": user["email"],
        "full_name": user["full_name"],
        "country": user.get("country"),
        "phone": user.get("phone"),
        "profile_data": user.get("profile_data", {}),
        "created_at": user["created_at"]
    }


@router.post("/google", response_model=dict)
async def google_auth(google_data: GoogleAuthRequest):
    """
    Authenticate user with Google OAuth token
    
    Args:
        google_data: Google OAuth token
        
    Returns:
        Access token and user info
    """
    try:
        # Verify Google token and get user info
        async with httpx.AsyncClient() as client:
            # Verify token with Google
            verify_url = f"https://oauth2.googleapis.com/tokeninfo?id_token={google_data.token}"
            response = await client.get(verify_url)
            
            if response.status_code != 200:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid Google token"
                )
            
            google_user_info = response.json()
            
            # Extract user information
            google_id = google_user_info.get("sub")
            email = google_user_info.get("email")
            full_name = google_user_info.get("name", "")
            picture = google_user_info.get("picture")
            
            if not email:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email not provided by Google"
                )
            
            users_collection = MongoDB.get_collection(USERS_COLLECTION)
            
            # Check if user exists by Google ID or email
            existing_user = await users_collection.find_one({
                "$or": [
                    {"google_id": google_id},
                    {"email": email}
                ]
            })
            
            if existing_user:
                # Update user if needed
                user_id = str(existing_user["_id"])
                update_data = {
                    "updated_at": datetime.utcnow(),
                    "google_id": google_id,
                    "auth_provider": "google"
                }
                
                # Update full name if not set or if Google provides it
                if not existing_user.get("full_name") or full_name:
                    update_data["full_name"] = full_name
                
                await users_collection.update_one(
                    {"_id": existing_user["_id"]},
                    {"$set": update_data}
                )
            else:
                # Create new user
                user_dict = {
                    "email": email,
                    "full_name": full_name,
                    "google_id": google_id,
                    "auth_provider": "google",
                    "hashed_password": None,
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                }
                
                result = await users_collection.insert_one(user_dict)
                user_id = str(result.inserted_id)
            
            # Create access token
            access_token = create_access_token(data={"sub": user_id})
            
            # Get updated user
            user = await users_collection.find_one({"_id": ObjectId(user_id)})
            
            return {
                "access_token": access_token,
                "token_type": "bearer",
                "user": {
                    "id": user_id,
                    "email": user["email"],
                    "full_name": user.get("full_name", full_name),
                    "picture": picture
                }
            }
            
    except httpx.HTTPError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Error verifying Google token: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Authentication error: {str(e)}"
        )

