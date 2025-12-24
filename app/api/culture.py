"""
Cultural intelligence API endpoints
"""
from fastapi import APIRouter, HTTPException, status, Depends, Body
from app.models.culture import CulturalBrief, CulturalBriefRequest, CulturalBriefInDB
from app.database.mongo import MongoDB, CULTURAL_BRIEFS_COLLECTION
from app.services.ai_service import ai_service
from app.api.auth import get_current_user
from datetime import datetime
from typing import Optional, List

router = APIRouter(prefix="/culture", tags=["Cultural Intelligence"])


@router.post("/cultural-brief", response_model=dict)
async def generate_cultural_brief(
    request: CulturalBriefRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Generate cultural brief for a country
    
    Args:
        request: Cultural brief request with country and optional topics
        current_user: Current authenticated user
        
    Returns:
        Cultural brief with etiquette, norms, laws, etc.
    """
    try:
        # Check if we have a recent brief for this country
        briefs_collection = MongoDB.get_collection(CULTURAL_BRIEFS_COLLECTION)
        
        # Look for existing brief (within last 30 days)
        from datetime import timedelta
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        
        existing_brief = await briefs_collection.find_one({
            "country": request.country,
            "created_at": {"$gte": thirty_days_ago}
        })
        
        if existing_brief:
            # Return cached brief
            return {
                "success": True,
                "cached": True,
                "brief_id": str(existing_brief["_id"]),
                "country": existing_brief["country"],
                "brief": existing_brief["brief"],
                "created_at": existing_brief["created_at"]
            }
        
        # Generate new cultural brief
        cultural_data = await ai_service.generate_cultural_brief(
            request.country, 
            request.specific_topics
        )
        
        # Store in database
        brief_record = {
            "user_id": str(current_user["_id"]),
            "country": request.country,
            "brief": cultural_data,
            "created_at": datetime.utcnow()
        }
        
        result = await briefs_collection.insert_one(brief_record)
        
        return {
            "success": True,
            "cached": False,
            "brief_id": str(result.inserted_id),
            "country": request.country,
            "brief": cultural_data,
            "created_at": brief_record["created_at"]
        }
    
    except Exception as e:
        print(f"Error generating cultural brief: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating cultural brief: {str(e)}"
        )


@router.get("/cultural-brief/{country}", response_model=dict)
async def get_cultural_brief_by_country(
    country: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get cultural brief for a specific country
    
    Args:
        country: Country name
        current_user: Current authenticated user
        
    Returns:
        Cultural brief if available
    """
    try:
        briefs_collection = MongoDB.get_collection(CULTURAL_BRIEFS_COLLECTION)
        
        # Find most recent brief for this country
        brief = await briefs_collection.find_one(
            {"country": country},
            sort=[("created_at", -1)]
        )
        
        if not brief:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No cultural brief found for {country}"
            )
        
        return {
            "success": True,
            "brief_id": str(brief["_id"]),
            "country": brief["country"],
            "brief": brief["brief"],
            "created_at": brief["created_at"]
        }
    
    except Exception as e:
        print(f"Error fetching cultural brief: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching brief: {str(e)}"
        )


@router.get("/cultural-briefs", response_model=dict)
async def list_cultural_briefs(
    current_user: dict = Depends(get_current_user),
    limit: int = 20
):
    """
    List all available cultural briefs
    
    Args:
        current_user: Current authenticated user
        limit: Maximum number of results
        
    Returns:
        List of available cultural briefs
    """
    try:
        briefs_collection = MongoDB.get_collection(CULTURAL_BRIEFS_COLLECTION)
        
        # Get unique countries with their most recent brief
        pipeline = [
            {"$sort": {"created_at": -1}},
            {"$group": {
                "_id": "$country",
                "brief_id": {"$first": "$_id"},
                "user_id": {"$first": "$user_id"},
                "created_at": {"$first": "$created_at"}
            }},
            {"$limit": limit},
            {"$sort": {"created_at": -1}}
        ]
        
        cursor = briefs_collection.aggregate(pipeline)
        
        results = []
        async for doc in cursor:
            results.append({
                "country": doc["_id"],
                "brief_id": str(doc["brief_id"]),
                "created_at": doc["created_at"]
            })
        
        return {
            "success": True,
            "briefs": results,
            "count": len(results)
        }
    
    except Exception as e:
        print(f"Error listing cultural briefs: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error listing briefs: {str(e)}"
        )


@router.get("/user-cultural-history", response_model=dict)
async def get_user_cultural_history(
    current_user: dict = Depends(get_current_user),
    limit: int = 10
):
    """
    Get user's cultural brief request history
    
    Args:
        current_user: Current authenticated user
        limit: Maximum number of results
        
    Returns:
        List of user's cultural brief requests
    """
    try:
        briefs_collection = MongoDB.get_collection(CULTURAL_BRIEFS_COLLECTION)
        
        cursor = briefs_collection.find(
            {"user_id": str(current_user["_id"])}
        ).sort("created_at", -1).limit(limit)
        
        results = []
        async for doc in cursor:
            results.append({
                "brief_id": str(doc["_id"]),
                "country": doc["country"],
                "created_at": doc["created_at"]
            })
        
        return {
            "success": True,
            "history": results,
            "count": len(results)
        }
    
    except Exception as e:
        print(f"Error fetching cultural history: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching history: {str(e)}"
        )


@router.get("/popular-countries", response_model=dict)
async def get_popular_countries(current_user: dict = Depends(get_current_user)):
    """
    Get most popular countries for cultural briefs
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        List of popular countries
    """
    try:
        briefs_collection = MongoDB.get_collection(CULTURAL_BRIEFS_COLLECTION)
        
        # Aggregate to count briefs per country
        pipeline = [
            {"$group": {
                "_id": "$country",
                "count": {"$sum": 1}
            }},
            {"$sort": {"count": -1}},
            {"$limit": 10}
        ]
        
        cursor = briefs_collection.aggregate(pipeline)
        
        results = []
        async for doc in cursor:
            results.append({
                "country": doc["_id"],
                "request_count": doc["count"]
            })
        
        return {
            "success": True,
            "popular_countries": results
        }
    
    except Exception as e:
        print(f"Error fetching popular countries: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching popular countries: {str(e)}"
        )

