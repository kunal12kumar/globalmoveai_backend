"""
AI Local Connector API endpoints - Smart People Matching
"""
from fastapi import APIRouter, HTTPException, status, Depends, Body
from app.services.ai_service import ai_service
from app.api.auth import get_current_user
from typing import Optional, List, Dict, Any

router = APIRouter(prefix="/local-connector", tags=["Local Connector - Smart Matching"])


@router.post("/create-matching-profile", response_model=dict)
async def create_matching_profile(
    user_profile: Dict[str, Any] = Body(...),
    current_user: dict = Depends(get_current_user)
):
    """
    Create comprehensive matching profile for connection discovery
    
    Args:
        user_profile: User profile data (purpose, interests, languages, etc.)
        current_user: Current authenticated user
        
    Returns:
        Matching profile with compatibility keywords and summary
    """
    try:
        user_id = str(current_user["_id"])
        result = await ai_service.create_matching_profile(user_id, user_profile)
        return {
            "success": True,
            "profile": result
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating matching profile: {str(e)}"
        )


@router.post("/find-connection-matches", response_model=dict)
async def find_connection_matches(
    target_country: str = Body(...),
    target_city: str = Body(...),
    connection_types: List[str] = Body(...),
    available_profiles: List[Dict[str, Any]] = Body(...),
    current_user: dict = Depends(get_current_user)
):
    """
    🎯 Context-aware people matching based on multiple criteria
    
    Args:
        target_country: Destination country
        target_city: Destination city
        connection_types: Types of connections to find (locals, expats, travelers, etc.)
        available_profiles: List of available user profiles to match against
        current_user: Current authenticated user
        
    Returns:
        Matched connections with scores, explanations, and suggestions
    """
    try:
        user_id = str(current_user["_id"])
        result = await ai_service.find_connection_matches(
            user_id,
            target_country,
            target_city,
            connection_types,
            available_profiles
        )
        return {
            "success": True,
            "matches": result
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error finding connection matches: {str(e)}"
        )


@router.post("/explain-match-connection", response_model=dict)
async def explain_match_connection(
    user_b_id: str = Body(...),
    user_b_profile: Dict[str, Any] = Body(...),
    current_user: dict = Depends(get_current_user)
):
    """
    🔍 Deep analysis of why two people should connect
    
    Args:
        user_b_id: ID of the other user
        user_b_profile: Profile of the other user
        current_user: Current authenticated user
        
    Returns:
        Detailed compatibility analysis and connection insights
    """
    try:
        user_a_id = str(current_user["_id"])
        user_a_profile = ai_service.get_user_memory(user_a_id, "matching_profile")
        
        if not user_a_profile:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Your matching profile not found. Create one first."
            )
        
        result = await ai_service.explain_match_connection(
            user_a_id,
            user_b_id,
            user_a_profile,
            user_b_profile
        )
        return {
            "success": True,
            "analysis": result
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error explaining match connection: {str(e)}"
        )


@router.post("/connection-recommendations", response_model=dict)
async def get_connection_recommendations(
    country: str = Body(...),
    city: str = Body(...),
    num_recommendations: int = Body(5),
    current_user: dict = Depends(get_current_user)
):
    """
    Get personalized recommendations for types of people to connect with
    
    Args:
        country: Destination country
        city: Destination city
        num_recommendations: Number of recommendations to return
        current_user: Current authenticated user
        
    Returns:
        Personalized connection recommendations and network building strategy
    """
    try:
        user_id = str(current_user["_id"])
        result = await ai_service.get_personalized_connection_recommendations(
            user_id,
            country,
            city,
            num_recommendations
        )
        return {
            "success": True,
            "recommendations": result
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting connection recommendations: {str(e)}"
        )


@router.post("/match-by-interest", response_model=dict)
async def match_by_interest(
    interest: str = Body(...),
    available_profiles: List[Dict[str, Any]] = Body(...),
    current_user: dict = Depends(get_current_user)
):
    """
    Match people based on specific shared interest
    
    Args:
        interest: The interest/hobby to match on
        available_profiles: List of available user profiles
        current_user: Current authenticated user
        
    Returns:
        Interest-based matches and community suggestions
    """
    try:
        user_id = str(current_user["_id"])
        result = await ai_service.match_based_on_interest(
            user_id,
            interest,
            available_profiles
        )
        return {
            "success": True,
            "matches": result
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error matching by interest: {str(e)}"
        )


@router.post("/introduction-tips", response_model=dict)
async def get_introduction_tips(
    matched_user_profile: Dict[str, Any] = Body(...),
    match_explanation: Dict[str, Any] = Body(...),
    current_user: dict = Depends(get_current_user)
):
    """
    Get tips on how to introduce yourself to a matched person
    
    Args:
        matched_user_profile: Profile of the matched person
        match_explanation: Explanation of why they match
        current_user: Current authenticated user
        
    Returns:
        Personalized introduction tips, message templates, and meeting suggestions
    """
    try:
        user_id = str(current_user["_id"])
        result = await ai_service.get_connection_introduction_tips(
            user_id,
            matched_user_profile,
            match_explanation
        )
        return {
            "success": True,
            "tips": result
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting introduction tips: {str(e)}"
        )

