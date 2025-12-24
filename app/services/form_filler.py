"""
Form filling service for autofilling visa and immigration forms
"""
from typing import Dict, Any, List, Optional
from app.services.ocr_service import OCRService
from app.services.ai_service import ai_service
from utils.text_cleaner import clean_extracted_text
import re


class FormFillerService:
    """Service for extracting form fields and autofilling them"""
    
    def __init__(self):
        self.ocr_service = OCRService()
    
    async def extract_form_fields(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Extract form fields from document (PDF or image)
        
        Args:
            file_path: Path to form document
            
        Returns:
            List of form fields with positions and metadata
        """
        if self.ocr_service.is_image_file(file_path):
            # Extract using OCR for images
            text_boxes = await self.ocr_service.detect_text_boxes(file_path)
            fields = self._identify_form_fields(text_boxes)
            return fields
        else:
            # For PDFs, extract text and identify fields
            from utils.pdf_utils import extract_text_from_pdf
            text = await extract_text_from_pdf(file_path)
            fields = self._extract_fields_from_text(text)
            return fields
    
    def _identify_form_fields(self, text_boxes: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Identify form fields from OCR text boxes
        
        Args:
            text_boxes: List of text boxes from OCR
            
        Returns:
            List of identified form fields
        """
        fields = []
        
        # Common form field patterns
        field_patterns = [
            r'name[:\s]*$',
            r'first\s+name[:\s]*$',
            r'last\s+name[:\s]*$',
            r'date\s+of\s+birth[:\s]*$',
            r'passport\s+number[:\s]*$',
            r'nationality[:\s]*$',
            r'address[:\s]*$',
            r'phone[:\s]*$',
            r'email[:\s]*$',
            r'occupation[:\s]*$',
        ]
        
        for box in text_boxes:
            text = box.get('text', '').lower().strip()
            
            # Check if text matches a field pattern
            for pattern in field_patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    fields.append({
                        'field_name': text.replace(':', '').strip(),
                        'field_type': self._infer_field_type(text),
                        'coordinates': {
                            'left': box.get('left'),
                            'top': box.get('top'),
                            'width': box.get('width'),
                            'height': box.get('height')
                        },
                        'confidence': box.get('confidence', 0)
                    })
                    break
        
        return fields
    
    def _extract_fields_from_text(self, text: str) -> List[Dict[str, Any]]:
        """
        Extract form fields from plain text
        
        Args:
            text: Extracted text from document
            
        Returns:
            List of form fields
        """
        fields = []
        
        # Common field indicators
        field_indicators = [
            'name', 'first name', 'last name', 'middle name',
            'date of birth', 'dob', 'birth date',
            'passport number', 'passport no',
            'nationality', 'country of birth',
            'address', 'street address', 'city', 'state', 'postal code', 'zip code',
            'phone', 'telephone', 'mobile',
            'email', 'e-mail',
            'occupation', 'profession', 'job title',
            'employer', 'company',
            'purpose of visit', 'reason for travel',
            'duration of stay',
            'date of arrival', 'date of departure'
        ]
        
        lines = text.split('\n')
        for line in lines:
            line_lower = line.lower().strip()
            for indicator in field_indicators:
                if indicator in line_lower:
                    fields.append({
                        'field_name': indicator,
                        'field_type': self._infer_field_type(indicator),
                        'field_value': None
                    })
                    break
        
        return fields
    
    def _infer_field_type(self, field_name: str) -> str:
        """
        Infer field type from field name
        
        Args:
            field_name: Name of the field
            
        Returns:
            Field type (text, date, number, etc.)
        """
        field_name_lower = field_name.lower()
        
        if 'date' in field_name_lower or 'dob' in field_name_lower:
            return 'date'
        elif 'number' in field_name_lower or 'no' in field_name_lower:
            return 'number'
        elif 'phone' in field_name_lower or 'mobile' in field_name_lower:
            return 'phone'
        elif 'email' in field_name_lower:
            return 'email'
        elif 'checkbox' in field_name_lower or 'check' in field_name_lower:
            return 'checkbox'
        else:
            return 'text'
    
    async def autofill_form(self, form_fields: List[Dict[str, Any]], 
                           user_profile: Dict[str, Any]) -> Dict[str, Any]:
        """
        Autofill form fields using user profile data
        
        Args:
            form_fields: List of form fields
            user_profile: User profile data
            
        Returns:
            Autofilled form data
        """
        # Extract field names
        field_names = [field.get('field_name', '') for field in form_fields]
        
        # Use AI service to fill fields
        result = await ai_service.autofill_form_fields(field_names, user_profile)
        
        # Map results back to form fields
        filled_fields = []
        for field in form_fields:
            field_name = field.get('field_name', '')
            field_copy = field.copy()
            
            if field_name in result.get('filled_data', {}):
                field_copy['field_value'] = result['filled_data'][field_name]
            
            filled_fields.append(field_copy)
        
        return {
            'extracted_fields': filled_fields,
            'filled_data': result.get('filled_data', {}),
            'unfilled_fields': result.get('unfilled_fields', []),
            'confidence_score': result.get('confidence_score', 0.0)
        }
    
    def map_profile_to_fields(self, fields: List[str], profile: Dict[str, Any]) -> Dict[str, Any]:
        """
        Simple mapping of profile data to form fields
        
        Args:
            fields: List of field names
            profile: User profile data
            
        Returns:
            Mapped field values
        """
        mapping = {}
        
        field_mappings = {
            'full name': 'full_name',
            'name': 'full_name',
            'first name': 'full_name',
            'date of birth': 'date_of_birth',
            'dob': 'date_of_birth',
            'nationality': 'nationality',
            'passport number': 'passport_number',
            'passport no': 'passport_number',
            'passport expiry': 'passport_expiry',
            'phone': 'phone',
            'telephone': 'phone',
            'email': 'email',
            'address': 'address',
            'occupation': 'occupation',
            'employer': 'employer'
        }
        
        for field in fields:
            field_lower = field.lower().strip()
            
            for pattern, profile_key in field_mappings.items():
                if pattern in field_lower and profile_key in profile:
                    mapping[field] = profile[profile_key]
                    break
        
        return mapping

