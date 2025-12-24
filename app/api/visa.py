"""
Visa requirement extraction API endpoints
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, status, Depends, Form, Body
from app.models.visa import VisaExtractionResult, VisaExtractionRequest, VisaResultInDB
from app.database.mongo import MongoDB, VISA_RESULTS_COLLECTION
from app.services.ocr_service import OCRService
from app.services.ai_service import ai_service
from utils.pdf_utils import extract_text_from_pdf, is_pdf_file
from utils.text_cleaner import clean_extracted_text
from app.api.auth import get_current_user
from datetime import datetime
from typing import Optional, Dict, Any
import os
import uuid
import httpx

router = APIRouter(prefix="/visa", tags=["Visa"])
ocr_service = OCRService()


@router.post("/extract-visa", response_model=dict)
async def extract_visa_requirements(
    file: Optional[UploadFile] = File(None),
    url: Optional[str] = Form(None),
    country: Optional[str] = Form(None),
    current_user: dict = Depends(get_current_user)
):
    """
    Extract visa requirements from document or URL
    
    Args:
        file: PDF or image file (optional)
        url: URL to extract from (optional)
        country: Target country (optional)
        current_user: Current authenticated user
        
    Returns:
        Extracted visa requirements
    """
    if not file and not url:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Either file or URL must be provided"
        )
    
    extracted_text = ""
    source_type = ""
    source_path = None
    source_url = None
    
    try:
        # Extract text from file
        if file:
            # Save uploaded file
            file_extension = os.path.splitext(file.filename)[1]
            filename = f"{uuid.uuid4()}{file_extension}"
            file_path = os.path.join("backend/uploads", filename)
            
            with open(file_path, "wb") as f:
                content = await file.read()
                f.write(content)
            
            source_path = file_path
            
            # Extract text based on file type
            if is_pdf_file(file.filename):
                extracted_text = await extract_text_from_pdf(file_path)
                source_type = "pdf"
            elif ocr_service.is_image_file(file.filename):
                extracted_text = await ocr_service.extract_text_from_image(file_path)
                source_type = "image"
            else:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Unsupported file type. Please upload PDF or image file."
                )
        
        # Extract text from URL
        elif url:
            async with httpx.AsyncClient() as client:
                response = await client.get(url, timeout=30.0)
                if response.status_code != 200:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Failed to fetch content from URL"
                    )
                
                # Simple HTML text extraction
                from html.parser import HTMLParser
                
                class TextExtractor(HTMLParser):
                    def __init__(self):
                        super().__init__()
                        self.text = []
                    
                    def handle_data(self, data):
                        self.text.append(data)
                
                parser = TextExtractor()
                parser.feed(response.text)
                extracted_text = ' '.join(parser.text)
                source_type = "url"
                source_url = url
        
        # Clean extracted text
        cleaned_text = clean_extracted_text(extracted_text)
        
        if not cleaned_text:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No text could be extracted from the provided source"
            )
        
        # Use AI to extract visa requirements
        visa_data = await ai_service.extract_visa_requirements(cleaned_text, country)
        
        # Store result in database
        visa_result = {
            "user_id": str(current_user["_id"]),
            "source_type": source_type,
            "source_path": source_path,
            "source_url": source_url,
            "extraction_result": visa_data,
            "raw_text": cleaned_text[:5000],  # Store first 5000 chars
            "created_at": datetime.utcnow()
        }
        
        visa_collection = MongoDB.get_collection(VISA_RESULTS_COLLECTION)
        result = await visa_collection.insert_one(visa_result)
        
        return {
            "success": True,
            "result_id": str(result.inserted_id),
            "visa_requirements": visa_data,
            "extracted_text_length": len(cleaned_text)
        }
    
    except Exception as e:
        print(f"Error extracting visa requirements: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing request: {str(e)}"
        )


@router.get("/visa-results/{result_id}", response_model=dict)
async def get_visa_result(result_id: str, current_user: dict = Depends(get_current_user)):
    """
    Get visa extraction result by ID
    
    Args:
        result_id: Result ID
        current_user: Current authenticated user
        
    Returns:
        Visa extraction result
    """
    from bson import ObjectId
    
    try:
        visa_collection = MongoDB.get_collection(VISA_RESULTS_COLLECTION)
        result = await visa_collection.find_one({"_id": ObjectId(result_id)})
        
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Result not found"
            )
        
        # Check if user owns this result
        if result["user_id"] != str(current_user["_id"]):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to access this result"
            )
        
        return {
            "id": str(result["_id"]),
            "visa_requirements": result["extraction_result"],
            "source_type": result["source_type"],
            "created_at": result["created_at"]
        }
    
    except Exception as e:
        print(f"Error fetching visa result: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching result: {str(e)}"
        )


@router.get("/visa-history", response_model=dict)
async def get_visa_history(current_user: dict = Depends(get_current_user), limit: int = 10):
    """
    Get user's visa extraction history
    
    Args:
        current_user: Current authenticated user
        limit: Maximum number of results to return
        
    Returns:
        List of visa extraction results
    """
    try:
        visa_collection = MongoDB.get_collection(VISA_RESULTS_COLLECTION)
        
        cursor = visa_collection.find(
            {"user_id": str(current_user["_id"])}
        ).sort("created_at", -1).limit(limit)
        
        results = []
        async for doc in cursor:
            results.append({
                "id": str(doc["_id"]),
                "country": doc["extraction_result"].get("country"),
                "visa_type": doc["extraction_result"].get("visa_type"),
                "source_type": doc["source_type"],
                "created_at": doc["created_at"]
            })
        
        return {
            "results": results,
            "count": len(results)
        }
    
    except Exception as e:
        print(f"Error fetching visa history: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching history: {str(e)}"
        )


@router.post("/approval-probability", response_model=dict)
async def visa_approval_probability(
    user_profile: Dict[str, Any] = Body(...),
    visa_rules: Dict[str, Any] = Body(...),
    current_user: dict = Depends(get_current_user)
):
    """
    🔮 Predict visa approval probability based on user profile and visa rules.
    """
    try:
        result = await ai_service.visa_approval_probability(user_profile, visa_rules)
        return {
            "success": True,
            "analysis": result,
        }
    except Exception as e:
        print(f"Error calculating approval probability: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error calculating approval probability: {str(e)}"
        )


@router.post("/rejection-reasons", response_model=dict)
async def visa_rejection_reasons(
    application_data: Dict[str, Any] = Body(...),
    visa_rules: Dict[str, Any] = Body(...),
    current_user: dict = Depends(get_current_user)
):
    """
    ⚠️ Simulate top rejection reasons before submission.
    """
    try:
        result = await ai_service.rejection_reason_simulator(application_data, visa_rules)
        return {
            "success": True,
            "analysis": result,
        }
    except Exception as e:
        print(f"Error simulating rejection reasons: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error simulating rejection reasons: {str(e)}"
        )


@router.post("/policy-change-alert", response_model=dict)
async def visa_policy_change_alert(
    old_rules: Dict[str, Any] = Body(...),
    new_rules: Dict[str, Any] = Body(...),
    current_user: dict = Depends(get_current_user)
):
    """
    🧠 Detect changes between old and new visa rules and their impact.
    """
    try:
        result = await ai_service.policy_change_alert(old_rules, new_rules)
        return {
            "success": True,
            "analysis": result,
        }
    except Exception as e:
        print(f"Error generating policy change alert: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating policy change alert: {str(e)}"
        )

