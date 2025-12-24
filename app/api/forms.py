"""
Form autofill API endpoints
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, status, Depends, Body, Form
from app.models.doc import FormAutofillResult
from app.database.mongo import MongoDB, DOCUMENTS_COLLECTION
from app.services.form_filler import FormFillerService
from app.services.ocr_service import OCRService
from app.services.ai_service import ai_service
from utils.pdf_utils import is_pdf_file
from app.api.auth import get_current_user
from datetime import datetime
from typing import Optional, Dict, Any, List
import os
import uuid
import json

router = APIRouter(prefix="/forms", tags=["Forms"])
form_filler = FormFillerService()
ocr_service = OCRService()


@router.post("/autofill-form", response_model=dict)
async def autofill_form(
    form_file: UploadFile = File(...),
    user_profile: str = Form(...),
    current_user: dict = Depends(get_current_user)
):
    """
    Autofill form using user profile data
    
    Args:
        form_file: Form document (PDF or image)
        user_profile: User profile data for autofilling (JSON string)
        current_user: Current authenticated user
        
    Returns:
        Autofilled form data
    """
    try:
        # Parse user_profile JSON string
        try:
            user_profile_dict = json.loads(user_profile) if isinstance(user_profile, str) else user_profile
        except (json.JSONDecodeError, TypeError):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid user_profile format. Expected JSON string."
            )
        # Save uploaded file
        file_extension = os.path.splitext(form_file.filename)[1]
        filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join("backend/uploads", filename)
        
        with open(file_path, "wb") as f:
            content = await form_file.read()
            f.write(content)
        
        # Validate file type
        if not (is_pdf_file(form_file.filename) or ocr_service.is_image_file(form_file.filename)):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unsupported file type. Please upload PDF or image file."
            )
        
        # Extract form fields
        form_fields = await form_filler.extract_form_fields(file_path)
        
        if not form_fields:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No form fields could be detected in the document"
            )
        
        # Autofill form
        autofill_result = await form_filler.autofill_form(form_fields, user_profile_dict)
        
        # Store result in database
        doc_record = {
            "user_id": str(current_user["_id"]),
            "document_type": "form",
            "file_path": file_path,
            "form_fields": form_fields,
            "autofill_result": autofill_result,
            "created_at": datetime.utcnow()
        }
        
        docs_collection = MongoDB.get_collection(DOCUMENTS_COLLECTION)
        result = await docs_collection.insert_one(doc_record)
        
        return {
            "success": True,
            "result_id": str(result.inserted_id),
            "extracted_fields": autofill_result["extracted_fields"],
            "filled_data": autofill_result["filled_data"],
            "unfilled_fields": autofill_result["unfilled_fields"],
            "confidence_score": autofill_result["confidence_score"]
        }
    
    except Exception as e:
        print(f"Error autofilling form: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing form: {str(e)}"
        )


@router.post("/extract-form-fields", response_model=dict)
async def extract_form_fields(
    form_file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    """
    Extract form fields from document without filling
    
    Args:
        form_file: Form document (PDF or image)
        current_user: Current authenticated user
        
    Returns:
        Extracted form fields
    """
    try:
        # Save uploaded file
        file_extension = os.path.splitext(form_file.filename)[1]
        filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join("backend/uploads", filename)
        
        with open(file_path, "wb") as f:
            content = await form_file.read()
            f.write(content)
        
        # Validate file type
        if not (is_pdf_file(form_file.filename) or ocr_service.is_image_file(form_file.filename)):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unsupported file type. Please upload PDF or image file."
            )
        
        # Extract form fields
        form_fields = await form_filler.extract_form_fields(file_path)
        
        if not form_fields:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No form fields could be detected in the document"
            )
        
        return {
            "success": True,
            "fields": form_fields,
            "field_count": len(form_fields)
        }
    
    except Exception as e:
        print(f"Error extracting form fields: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error extracting fields: {str(e)}"
        )


@router.post("/simple-autofill", response_model=dict)
async def simple_autofill(
    field_names: list = Body(...),
    user_profile: Dict[str, Any] = Body(...),
    current_user: dict = Depends(get_current_user)
):
    """
    Simple autofill for a list of field names without document upload
    
    Args:
        field_names: List of form field names
        user_profile: User profile data
        current_user: Current authenticated user
        
    Returns:
        Filled field values
    """
    try:
        # Use form filler service to map profile to fields
        filled_data = form_filler.map_profile_to_fields(field_names, user_profile)
        
        # Identify unfilled fields
        unfilled_fields = [field for field in field_names if field not in filled_data]
        
        return {
            "success": True,
            "filled_data": filled_data,
            "unfilled_fields": unfilled_fields,
            "fill_rate": len(filled_data) / len(field_names) if field_names else 0
        }
    
    except Exception as e:
        print(f"Error in simple autofill: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing request: {str(e)}"
        )


@router.get("/form-history", response_model=dict)
async def get_form_history(current_user: dict = Depends(get_current_user), limit: int = 10):
    """
    Get user's form autofill history
    
    Args:
        current_user: Current authenticated user
        limit: Maximum number of results to return
        
    Returns:
        List of form autofill results
    """
    try:
        docs_collection = MongoDB.get_collection(DOCUMENTS_COLLECTION)
        
        cursor = docs_collection.find(
            {
                "user_id": str(current_user["_id"]),
                "document_type": "form"
            }
        ).sort("created_at", -1).limit(limit)
        
        results = []
        async for doc in cursor:
            results.append({
                "id": str(doc["_id"]),
                "field_count": len(doc.get("form_fields", [])),
                "confidence_score": doc.get("autofill_result", {}).get("confidence_score", 0),
                "created_at": doc["created_at"]
            })
        
        return {
            "results": results,
            "count": len(results)
        }
    
    except Exception as e:
        print(f"Error fetching form history: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching history: {str(e)}"
        )


@router.post("/advanced-autofill", response_model=dict)
async def advanced_autofill(
    form_fields: List[Dict[str, Any]] = Body(...),
    user_profile: Dict[str, Any] = Body(...),
    dry_run: bool = Body(True),
    current_user: dict = Depends(get_current_user),
):
    """
    Advanced AI-powered, context-aware form autofill.

    - Takes already extracted form fields (name, label, hints, etc.).
    - Uses user profile and ai_service.autofill_form_advanced for smarter filling.
    """
    try:
        # Call advanced AI autofill
        result = await ai_service.autofill_form_advanced(
            form_fields=form_fields,
            user_profile=user_profile,
            dry_run=dry_run,
        )

        return {
            "success": True,
            "filled_data": result.get("filled_data", {}),
            "unfilled_fields": result.get("unfilled_fields", []),
            "context_notes": result.get("context_notes", {}),
            "warnings": result.get("warnings", []),
            "confidence_scores": result.get("confidence_scores", {}),
            "skipped_fields": result.get("skipped_fields", {}),
            "overall_confidence": result.get("overall_confidence", 0.0),
        }
    except Exception as e:
        print(f"Error in advanced autofill: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing advanced autofill: {str(e)}"
        )


@router.post("/analyze-form-risks", response_model=dict)
async def analyze_form_risks(
    filled_form: Dict[str, Any] = Body(...),
    visa_rules: Dict[str, Any] = Body(...),
    current_user: dict = Depends(get_current_user),
):
    """
    AI Form Error & Risk Analyzer.

    - Simulates embassy review on a filled form.
    - Detects risky answers, weak explanations, missing evidence.
    """
    try:
        result = await ai_service.analyze_form_risks(filled_form, visa_rules)
        return {
            "success": True,
            "analysis": result,
        }
    except Exception as e:
        print(f"Error analyzing form risks: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error analyzing form risks: {str(e)}"
        )

