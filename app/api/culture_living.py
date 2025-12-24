"""
Comprehensive Culture, Living, Tourism & Lifestyle API endpoints
Full "Living + Tourism + Culture Intelligence System"
"""
from fastapi import APIRouter, HTTPException, status, Depends, Body, UploadFile, File
from app.services.ai_service import ai_service
from app.api.auth import get_current_user
from datetime import datetime
from typing import Optional, List, Dict, Any
import json

router = APIRouter(prefix="/culture-living", tags=["Culture & Living Intelligence"])


# ==================== 1️⃣ DEEP CULTURAL MINDSET ====================

@router.post("/cultural-mindset", response_model=dict)
async def analyze_cultural_mindset(
    country: str = Body(...),
    home_country: Optional[str] = Body(None),
    current_user: dict = Depends(get_current_user)
):
    """
    🧠 Deep cultural mindset analysis - explains WHY people behave this way
    
    Args:
        country: Destination country
        home_country: User's home country (optional, for comparison)
        current_user: Current authenticated user
        
    Returns:
        Deep cultural psychology analysis
    """
    try:
        result = await ai_service.analyze_cultural_mindset(country, home_country)
        return {
            "success": True,
            "analysis": result
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error analyzing cultural mindset: {str(e)}"
        )


# ==================== 2️⃣ LIVING HABITAT & LIFESTYLE ====================

@router.post("/lifestyle-guide", response_model=dict)
async def get_lifestyle_guide(
    country: str = Body(...),
    city: str = Body(...),
    user_profile: Dict[str, Any] = Body(...),
    current_user: dict = Depends(get_current_user)
):
    """
    🏠 Personalized daily life adaptation guide
    
    Args:
        country: Destination country
        city: Destination city
        user_profile: User profile with budget, duration, etc.
        current_user: Current authenticated user
        
    Returns:
        Comprehensive lifestyle guide (housing, transport, groceries, utilities, etc.)
    """
    try:
        result = await ai_service.generate_lifestyle_guide(country, city, user_profile)
        return {
            "success": True,
            "guide": result
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating lifestyle guide: {str(e)}"
        )


# ==================== 3️⃣ FOOD & DINING CULTURE ====================

@router.post("/food-culture", response_model=dict)
async def get_food_culture_guide(
    country: str = Body(...),
    cuisine_type: Optional[str] = Body(None),
    current_user: dict = Depends(get_current_user)
):
    """
    🍽️ Complete food etiquette and dining culture guide
    
    Args:
        country: Destination country
        cuisine_type: Specific cuisine type (optional)
        current_user: Current authenticated user
        
    Returns:
        Food culture guide (etiquette, tipping, ordering, dietary restrictions, etc.)
    """
    try:
        result = await ai_service.get_food_culture_guide(country, cuisine_type)
        return {
            "success": True,
            "guide": result
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting food culture guide: {str(e)}"
        )


# ==================== 4️⃣ TOURISM INTELLIGENCE ====================

@router.post("/tourism-intelligence", response_model=dict)
async def get_tourism_intelligence(
    country: str = Body(...),
    city: str = Body(...),
    interests: List[str] = Body(...),
    current_user: dict = Depends(get_current_user)
):
    """
    🧳 Smart tourism guide with hidden spots, scams, crowd prediction
    
    Args:
        country: Destination country
        city: Destination city
        interests: List of interests (e.g., ["history", "food", "nature"])
        current_user: Current authenticated user
        
    Returns:
        Tourism intelligence (attractions, hidden spots, festivals, scams, routes, etc.)
    """
    try:
        result = await ai_service.get_tourism_intelligence(country, city, interests)
        return {
            "success": True,
            "intelligence": result
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting tourism intelligence: {str(e)}"
        )


# ==================== 5️⃣ SOCIAL BEHAVIOR & INTERACTION ====================

@router.post("/social-interaction", response_model=dict)
async def get_social_interaction_guide(
    country: str = Body(...),
    context: Optional[str] = Body(None),
    current_user: dict = Depends(get_current_user)
):
    """
    🎭 Social behavior and interaction coaching for blending in
    
    Args:
        country: Destination country
        context: Specific context (e.g., "workplace", "social", "formal")
        current_user: Current authenticated user
        
    Returns:
        Social interaction guide (greetings, body language, small talk, etc.)
    """
    try:
        result = await ai_service.get_social_interaction_guide(country, context)
        return {
            "success": True,
            "guide": result
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting social interaction guide: {str(e)}"
        )


# ==================== 6️⃣ DRESS CODE & APPEARANCE ====================

@router.post("/dress-code", response_model=dict)
async def get_dress_code_guide(
    country: str = Body(...),
    city: str = Body(...),
    occasions: List[str] = Body(...),
    current_user: dict = Depends(get_current_user)
):
    """
    👔 Comprehensive dress code and appearance guidance
    
    Args:
        country: Destination country
        city: Destination city
        occasions: List of occasions (e.g., ["workplace", "restaurant", "temple"])
        current_user: Current authenticated user
        
    Returns:
        Dress code guide for different occasions
    """
    try:
        result = await ai_service.get_dress_code_guide(country, city, occasions)
        return {
            "success": True,
            "guide": result
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting dress code guide: {str(e)}"
        )


# ==================== 7️⃣ LAW & SAFETY (Enhanced) ====================

@router.get("/legal-safety/{country}", response_model=dict)
async def get_legal_safety_guide(
    country: str,
    current_user: dict = Depends(get_current_user)
):
    """
    🚨 Comprehensive legal and safety guide
    
    Args:
        country: Destination country
        current_user: Current authenticated user
        
    Returns:
        Legal and safety information (laws, fines, emergency contacts, etc.)
    """
    try:
        result = await ai_service.get_legal_safety_guide(country)
        return {
            "success": True,
            "guide": result
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting legal safety guide: {str(e)}"
        )


# ==================== 8️⃣ LANGUAGE & PHRASE COACH ====================

@router.post("/language-coach", response_model=dict)
async def get_language_coach(
    country: str = Body(...),
    native_language: str = Body(...),
    scenarios: List[str] = Body(...),
    current_user: dict = Depends(get_current_user)
):
    """
    🧭 Local language and phrase coach
    
    Args:
        country: Destination country
        native_language: User's native language
        scenarios: List of scenarios (e.g., ["greetings", "shopping", "emergency"])
        current_user: Current authenticated user
        
    Returns:
        Language coaching (phrases, pronunciation, context, etc.)
    """
    try:
        result = await ai_service.get_language_coach(country, native_language, scenarios)
        return {
            "success": True,
            "coach": result
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting language coach: {str(e)}"
        )


# ==================== 9️⃣ SCENARIO SIMULATOR ====================

@router.post("/simulate-scenario", response_model=dict)
async def simulate_scenario(
    scenario_type: str = Body(...),
    country: str = Body(...),
    context: Dict[str, Any] = Body(...),
    current_user: dict = Depends(get_current_user)
):
    """
    🧠 Scenario simulator - step-by-step behavior guidance
    
    Args:
        scenario_type: Type of scenario (e.g., "first_day_office", "hotel_checkin", "police_check")
        country: Destination country
        context: Additional context for the scenario
        current_user: Current authenticated user
        
    Returns:
        Step-by-step scenario guidance
    """
    try:
        result = await ai_service.simulate_scenario(scenario_type, country, context)
        return {
            "success": True,
            "scenario": result
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error simulating scenario: {str(e)}"
        )


# ==================== 🔟 CITY & NEIGHBORHOOD INTELLIGENCE ====================

@router.post("/city-neighborhood", response_model=dict)
async def get_city_neighborhood_guide(
    country: str = Body(...),
    city: str = Body(...),
    user_profile: Dict[str, Any] = Body(...),
    current_user: dict = Depends(get_current_user)
):
    """
    🗺️ City and neighborhood intelligence for long-term stays
    
    Args:
        country: Destination country
        city: Destination city
        user_profile: User profile (budget, lifestyle, family status, etc.)
        current_user: Current authenticated user
        
    Returns:
        City and neighborhood guide (best areas, safety, commute, cost of living, etc.)
    """
    try:
        result = await ai_service.get_city_neighborhood_guide(country, city, user_profile)
        return {
            "success": True,
            "guide": result
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting city neighborhood guide: {str(e)}"
        )


# ==================== 1️⃣1️⃣ SOCIAL INTEGRATION HELPER ====================

@router.post("/social-integration", response_model=dict)
async def get_social_integration_tips(
    country: str = Body(...),
    city: str = Body(...),
    user_profile: Dict[str, Any] = Body(...),
    current_user: dict = Depends(get_current_user)
):
    """
    🤝 Social integration helper to reduce loneliness
    
    Args:
        country: Destination country
        city: Destination city
        user_profile: User profile (interests, age, profession, etc.)
        current_user: Current authenticated user
        
    Returns:
        Social integration tips (events, groups, language exchange, etc.)
    """
    try:
        result = await ai_service.get_social_integration_tips(country, city, user_profile)
        return {
            "success": True,
            "tips": result
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting social integration tips: {str(e)}"
        )


# ==================== 1️⃣2️⃣ UNIFIED COUNTRY COPILOT ====================

@router.post("/copilot-ask", response_model=dict)
async def country_copilot_ask(
    query: str = Body(...),
    country: str = Body(...),
    context: Optional[Dict[str, Any]] = Body(None),
    current_user: dict = Depends(get_current_user)
):
    """
    🧠 Unified "Ask Anything" Country Copilot
    
    User can ask any question about the country and get comprehensive answers.
    Uses LangChain tools, country memory, and contextual reasoning.
    
    Args:
        query: User's question
        country: Destination country
        context: Additional context (optional)
        current_user: Current authenticated user
        
    Returns:
        Comprehensive answer with actionable steps
    """
    try:
        # Build context with user profile
        full_context = {
            "user_id": str(current_user["_id"]),
            "user_email": current_user.get("email"),
            "user_country": current_user.get("country"),
            **(context or {})
        }
        
        result = await ai_service.country_copilot_ask(query, country, full_context)
        return {
            "success": True,
            "answer": result
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing copilot query: {str(e)}"
        )

