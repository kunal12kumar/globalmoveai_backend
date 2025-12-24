"""
Resume conversion API endpoints
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, status, Depends, Form
from app.models.resume import ResumeConversionResult, ResumeConversionRequest, ResumeInDB
from app.database.mongo import MongoDB, RESUMES_COLLECTION
from app.services.resume_formatter import ResumeFormatterService
from app.services.ocr_service import OCRService
from utils.pdf_utils import extract_text_from_pdf, is_pdf_file
from utils.text_cleaner import clean_extracted_text
from app.api.auth import get_current_user
from datetime import datetime
from typing import Optional
import os
import uuid

router = APIRouter(prefix="/resume", tags=["Resume Converter"])
resume_formatter = ResumeFormatterService()
ocr_service = OCRService()


@router.post("/convert-resume", response_model=dict)
async def convert_resume(
    resume_file: UploadFile = File(...),
    target_country: str = Form(...),
    additional_instructions: Optional[str] = Form(None),
    current_user: dict = Depends(get_current_user)
):
    """
    Convert resume to target country format
    
    Args:
        resume_file: Resume file (PDF, image, or text)
        target_country: Target country for resume format
        additional_instructions: Additional formatting instructions (optional)
        current_user: Current authenticated user
        
    Returns:
        Converted resume with recommendations
    """
    try:
        # Save uploaded file
        file_extension = os.path.splitext(resume_file.filename)[1]
        filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join("backend/uploads", filename)
        
        with open(file_path, "wb") as f:
            content = await resume_file.read()
            f.write(content)
        
        # Extract text based on file type
        extracted_text = ""
        if is_pdf_file(resume_file.filename):
            extracted_text = await extract_text_from_pdf(file_path)
        elif ocr_service.is_image_file(resume_file.filename):
            extracted_text = await ocr_service.extract_text_from_image(file_path)
        else:
            # Assume text file
            with open(file_path, 'r', encoding='utf-8') as f:
                extracted_text = f.read()
        
        # Clean extracted text
        cleaned_text = clean_extracted_text(extracted_text)
        
        if not cleaned_text:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No text could be extracted from the resume"
            )
        
        # Convert resume
        conversion_result = await resume_formatter.convert_resume(
            cleaned_text,
            target_country,
            additional_instructions
        )
        
        # Store in database
        resume_record = {
            "user_id": str(current_user["_id"]),
            "original_file_path": file_path,
            "original_text": cleaned_text[:5000],  # Store first 5000 chars
            "target_country": target_country,
            "conversion_result": conversion_result,
            "created_at": datetime.utcnow()
        }
        
        resumes_collection = MongoDB.get_collection(RESUMES_COLLECTION)
        result = await resumes_collection.insert_one(resume_record)
        
        return {
            "success": True,
            "result_id": str(result.inserted_id),
            "target_country": conversion_result.get("target_country"),
            "format_type": conversion_result.get("format_type"),
            "converted_text": conversion_result.get("converted_text"),
            "sections": conversion_result.get("sections", []),
            "recommendations": conversion_result.get("recommendations", []),
            "summary": conversion_result.get("summary"),
            "guidelines": conversion_result.get("guidelines", {})
        }
    
    except Exception as e:
        print(f"Error converting resume: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error converting resume: {str(e)}"
        )


@router.get("/country-guidelines/{country}", response_model=dict)
async def get_country_guidelines(
    country: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get resume guidelines for a specific country
    
    Args:
        country: Country name
        current_user: Current authenticated user
        
    Returns:
        Resume guidelines for the country
    """
    try:
        guidelines = resume_formatter.get_country_guidelines(country)
        
        return {
            "success": True,
            "country": country,
            "guidelines": guidelines
        }
    
    except Exception as e:
        print(f"Error fetching guidelines: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching guidelines: {str(e)}"
        )


@router.post("/validate-resume-length", response_model=dict)
async def validate_resume_length(
    resume_file: UploadFile = File(...),
    target_country: str = Form(...),
    current_user: dict = Depends(get_current_user)
):
    """
    Validate resume length for target country
    
    Args:
        resume_file: Resume file
        target_country: Target country
        current_user: Current authenticated user
        
    Returns:
        Length validation result
    """
    try:
        # Save and extract text
        file_extension = os.path.splitext(resume_file.filename)[1]
        filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join("backend/uploads", filename)
        
        with open(file_path, "wb") as f:
            content = await resume_file.read()
            f.write(content)
        
        # Extract text
        extracted_text = ""
        if is_pdf_file(resume_file.filename):
            extracted_text = await extract_text_from_pdf(file_path)
        elif ocr_service.is_image_file(resume_file.filename):
            extracted_text = await ocr_service.extract_text_from_image(file_path)
        else:
            with open(file_path, 'r', encoding='utf-8') as f:
                extracted_text = f.read()
        
        # Validate length
        validation = resume_formatter.validate_resume_length(extracted_text, target_country)
        
        return {
            "success": True,
            "validation": validation
        }
    
    except Exception as e:
        print(f"Error validating resume length: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error validating length: {str(e)}"
        )


@router.get("/resume-history", response_model=dict)
async def get_resume_history(
    current_user: dict = Depends(get_current_user),
    limit: int = 10
):
    """
    Get user's resume conversion history
    
    Args:
        current_user: Current authenticated user
        limit: Maximum number of results
        
    Returns:
        List of resume conversions
    """
    try:
        resumes_collection = MongoDB.get_collection(RESUMES_COLLECTION)
        
        cursor = resumes_collection.find(
            {"user_id": str(current_user["_id"])}
        ).sort("created_at", -1).limit(limit)
        
        results = []
        async for doc in cursor:
            conversion = doc.get("conversion_result", {})
            results.append({
                "id": str(doc["_id"]),
                "target_country": doc.get("target_country"),
                "format_type": conversion.get("format_type"),
                "created_at": doc["created_at"]
            })
        
        return {
            "success": True,
            "results": results,
            "count": len(results)
        }
    
    except Exception as e:
        print(f"Error fetching resume history: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching history: {str(e)}"
        )


@router.get("/resume-result/{result_id}", response_model=dict)
async def get_resume_result(
    result_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get resume conversion result by ID
    
    Args:
        result_id: Result ID
        current_user: Current authenticated user
        
    Returns:
        Resume conversion details
    """
    from bson import ObjectId
    
    try:
        resumes_collection = MongoDB.get_collection(RESUMES_COLLECTION)
        result = await resumes_collection.find_one({"_id": ObjectId(result_id)})
        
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
            "success": True,
            "id": str(result["_id"]),
            "target_country": result.get("target_country"),
            "original_text": result.get("original_text"),
            "conversion_result": result.get("conversion_result"),
            "created_at": result["created_at"]
        }
    
    except Exception as e:
        print(f"Error fetching resume result: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching result: {str(e)}"
        )


@router.get("/supported-countries", response_model=dict)
async def get_supported_countries(current_user: dict = Depends(get_current_user)):
    """
    Get list of supported countries for resume conversion
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        List of supported countries
    """
    countries = list(resume_formatter.COUNTRY_GUIDELINES.keys())
    
    return {
        "success": True,
        "countries": countries,
        "count": len(countries)
    }

