"""
Document validation API endpoints
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, status, Depends, Form, Body
from app.models.doc import DocumentValidationResult, DocumentValidationRequest
from app.database.mongo import MongoDB, DOCUMENTS_COLLECTION
from app.services.ocr_service import OCRService
from app.services.ai_service import ai_service
from utils.pdf_utils import extract_text_from_pdf, is_pdf_file
from utils.text_cleaner import clean_extracted_text
from app.api.auth import get_current_user
from datetime import datetime
from typing import Optional, Dict, Any
import os
import uuid

router = APIRouter(prefix="/validator", tags=["Document Validator"])
ocr_service = OCRService()


@router.post("/validate-document", response_model=dict)
async def validate_document(
    document_file: UploadFile = File(...),
    document_type: str = Form(...),
    current_user: dict = Depends(get_current_user)
):
    """
    Validate document and check for issues
    
    Args:
        document_file: Document to validate (PDF or image)
        document_type: Type of document (passport, id, visa, other)
        current_user: Current authenticated user
        
    Returns:
        Validation result with issues and suggestions
    """
    try:
        # Save uploaded file
        file_extension = os.path.splitext(document_file.filename)[1]
        filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join("backend/uploads", filename)
        
        with open(file_path, "wb") as f:
            content = await document_file.read()
            f.write(content)
        
        # Extract text based on file type
        extracted_text = ""
        if is_pdf_file(document_file.filename):
            extracted_text = await extract_text_from_pdf(file_path)
        elif ocr_service.is_image_file(document_file.filename):
            extracted_text = await ocr_service.extract_text_from_image(file_path)
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unsupported file type. Please upload PDF or image file."
            )
        
        # Clean extracted text
        cleaned_text = clean_extracted_text(extracted_text)
        
        if not cleaned_text:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No text could be extracted from the document"
            )
        
        # Use AI to validate document
        validation_result = await ai_service.validate_document_fields(cleaned_text, document_type)
        
        # Store result in database
        doc_record = {
            "user_id": str(current_user["_id"]),
            "document_type": document_type,
            "file_path": file_path,
            "validation_result": validation_result,
            "extracted_text": cleaned_text[:2000],  # Store first 2000 chars
            "created_at": datetime.utcnow()
        }
        
        docs_collection = MongoDB.get_collection(DOCUMENTS_COLLECTION)
        result = await docs_collection.insert_one(doc_record)
        
        return {
            "success": True,
            "result_id": str(result.inserted_id),
            "is_valid": validation_result.get("is_valid", False),
            "confidence_score": validation_result.get("confidence_score", 0.0),
            "issues": validation_result.get("issues", []),
            "extracted_fields": validation_result.get("extracted_fields", {}),
            "summary": validation_result.get("summary", "")
        }
    
    except Exception as e:
        print(f"Error validating document: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error validating document: {str(e)}"
        )


@router.post("/check-document-quality", response_model=dict)
async def check_document_quality(
    document_file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    """
    Check document image quality for OCR
    
    Args:
        document_file: Document image to check
        current_user: Current authenticated user
        
    Returns:
        Quality assessment
    """
    try:
        # Save uploaded file
        file_extension = os.path.splitext(document_file.filename)[1]
        filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join("backend/uploads", filename)
        
        with open(file_path, "wb") as f:
            content = await document_file.read()
            f.write(content)
        
        # Check if it's an image
        if not ocr_service.is_image_file(document_file.filename):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only image files are supported for quality check"
            )
        
        # Extract text with OCR to get quality metrics
        ocr_data = await ocr_service.extract_data_from_image(file_path)
        
        # Calculate average confidence
        confidences = [int(conf) for conf in ocr_data.get('data', {}).get('conf', []) if int(conf) > 0]
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0
        
        # Determine quality
        if avg_confidence >= 80:
            quality = "excellent"
            recommendation = "Image quality is excellent for OCR"
        elif avg_confidence >= 60:
            quality = "good"
            recommendation = "Image quality is good, but could be improved"
        elif avg_confidence >= 40:
            quality = "fair"
            recommendation = "Image quality is fair. Consider taking a clearer photo"
        else:
            quality = "poor"
            recommendation = "Image quality is poor. Please retake the photo with better lighting and focus"
        
        return {
            "success": True,
            "quality": quality,
            "confidence_score": avg_confidence,
            "text_boxes_detected": ocr_data.get('n_boxes', 0),
            "recommendation": recommendation
        }
    
    except Exception as e:
        print(f"Error checking document quality: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error checking quality: {str(e)}"
        )


@router.get("/validation-history", response_model=dict)
async def get_validation_history(current_user: dict = Depends(get_current_user), limit: int = 10):
    """
    Get user's document validation history
    
    Args:
        current_user: Current authenticated user
        limit: Maximum number of results to return
        
    Returns:
        List of validation results
    """
    try:
        docs_collection = MongoDB.get_collection(DOCUMENTS_COLLECTION)
        
        cursor = docs_collection.find(
            {
                "user_id": str(current_user["_id"]),
                "validation_result": {"$exists": True}
            }
        ).sort("created_at", -1).limit(limit)
        
        results = []
        async for doc in cursor:
            validation = doc.get("validation_result", {})
            results.append({
                "id": str(doc["_id"]),
                "document_type": doc.get("document_type"),
                "is_valid": validation.get("is_valid", False),
                "confidence_score": validation.get("confidence_score", 0),
                "issues_count": len(validation.get("issues", [])),
                "created_at": doc["created_at"]
            })
        
        return {
            "results": results,
            "count": len(results)
        }
    
    except Exception as e:
        print(f"Error fetching validation history: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching history: {str(e)}"
        )


@router.get("/validation-result/{result_id}", response_model=dict)
async def get_validation_result(result_id: str, current_user: dict = Depends(get_current_user)):
    """
    Get validation result by ID
    
    Args:
        result_id: Result ID
        current_user: Current authenticated user
        
    Returns:
        Validation result details
    """
    from bson import ObjectId
    
    try:
        docs_collection = MongoDB.get_collection(DOCUMENTS_COLLECTION)
        result = await docs_collection.find_one({"_id": ObjectId(result_id)})
        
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
            "document_type": result.get("document_type"),
            "validation_result": result.get("validation_result", {}),
            "created_at": result["created_at"]
        }
    
    except Exception as e:
        print(f"Error fetching validation result: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching result: {str(e)}"
        )


@router.post("/normalize-documents", response_model=dict)
async def normalize_documents(
    documents: Dict[str, str] = Body(...),
    current_user: dict = Depends(get_current_user)
):
    """
    Normalize multiple documents (passport, ID, resume, etc.) into a unified profile.

    Body should be a mapping of document_type -> extracted_text.
    """
    try:
        # Map string keys to DocumentType enum where possible
        from app.services.ai_service import DocumentType as DocType

        typed_docs = {}
        for key, text in documents.items():
            try:
                doc_type = DocType(key)
            except ValueError:
                # Fallback: treat unknown keys as generic text under 'visa' type
                doc_type = DocType.VISA
            typed_docs[doc_type] = text

        result = await ai_service.normalize_documents(typed_docs)
        return {
            "success": True,
            "profile": result,
        }
    except Exception as e:
        print(f"Error normalizing documents: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error normalizing documents: {str(e)}"
        )


@router.post("/detect-inconsistencies", response_model=dict)
async def detect_document_inconsistencies(
    documents: Dict[str, str] = Body(...),
    current_user: dict = Depends(get_current_user)
):
    """
    🧩 Detect inconsistencies across multiple documents (name, DOB, numbers, etc.).
    """
    try:
        from app.services.ai_service import DocumentType as DocType

        typed_docs = {}
        for key, text in documents.items():
            try:
                doc_type = DocType(key)
            except ValueError:
                doc_type = DocType.VISA
            typed_docs[doc_type] = text

        result = await ai_service.detect_document_inconsistencies(typed_docs)
        return {
            "success": True,
            "analysis": result,
        }
    except Exception as e:
        print(f"Error detecting document inconsistencies: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error detecting inconsistencies: {str(e)}"
        )


@router.post("/check-compliance", response_model=dict)
async def check_compliance(
    user_profile: Dict[str, Any] = Body(...),
    country_requirements: Dict[str, Any] = Body(...),
    current_user: dict = Depends(get_current_user)
):
    """
    📏 Check compliance of a user profile with country-specific requirements.
    """
    try:
        result = await ai_service.check_compliance(user_profile, country_requirements)
        return {
            "success": True,
            "analysis": result,
        }
    except Exception as e:
        print(f"Error checking compliance: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error checking compliance: {str(e)}"
        )

