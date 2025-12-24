"""
Resume formatting service for converting resumes to different country formats
"""
from typing import Dict, Any, Optional
from app.services.ai_service import ai_service
from utils.text_cleaner import clean_extracted_text
import re


class ResumeFormatterService:
    """Service for formatting and converting resumes for different countries"""
    
    # Country-specific resume guidelines
    COUNTRY_GUIDELINES = {
        'United States': {
            'typical_length': '1-2 pages',
            'photo': False,
            'personal_info': 'Minimal (no age, marital status)',
            'sections_order': ['Contact Info', 'Summary', 'Experience', 'Education', 'Skills'],
            'date_format': 'MM/YYYY',
            'focus': 'Achievement-oriented, quantifiable results'
        },
        'United Kingdom': {
            'typical_length': '2 pages',
            'photo': False,
            'personal_info': 'Basic contact information only',
            'sections_order': ['Personal Details', 'Profile', 'Work Experience', 'Education', 'Skills'],
            'date_format': 'MM/YYYY',
            'focus': 'Chronological, detailed experience'
        },
        'Germany': {
            'typical_length': '2-3 pages',
            'photo': True,
            'personal_info': 'Detailed (can include date of birth, marital status)',
            'sections_order': ['Personal Data', 'Education', 'Work Experience', 'Skills', 'References'],
            'date_format': 'DD.MM.YYYY',
            'focus': 'Thorough and detailed, chronological'
        },
        'France': {
            'typical_length': '1-2 pages',
            'photo': True,
            'personal_info': 'Detailed (age, marital status common)',
            'sections_order': ['État Civil', 'Formation', 'Expérience Professionnelle', 'Compétences'],
            'date_format': 'DD/MM/YYYY',
            'focus': 'Formal, well-structured'
        },
        'Japan': {
            'typical_length': 'Rirekisho format (standardized)',
            'photo': True,
            'personal_info': 'Very detailed (age, gender, family)',
            'sections_order': ['Personal Information', 'Education', 'Work History', 'Licenses'],
            'date_format': 'Japanese era or YYYY/MM/DD',
            'focus': 'Modest, chronological, hand-written preferred'
        },
        'Australia': {
            'typical_length': '2-3 pages',
            'photo': False,
            'personal_info': 'Minimal',
            'sections_order': ['Personal Details', 'Career Summary', 'Key Skills', 'Employment History', 'Education'],
            'date_format': 'MM/YYYY',
            'focus': 'Achievement-based, conversational tone'
        },
        'Canada': {
            'typical_length': '1-2 pages',
            'photo': False,
            'personal_info': 'Minimal (no age, gender, marital status)',
            'sections_order': ['Contact Info', 'Summary', 'Skills', 'Experience', 'Education'],
            'date_format': 'MM/YYYY',
            'focus': 'Accomplishment-driven, clear structure'
        }
    }
    
    async def convert_resume(self, resume_text: str, target_country: str, 
                            instructions: Optional[str] = None) -> Dict[str, Any]:
        """
        Convert resume to target country format
        
        Args:
            resume_text: Original resume text
            target_country: Target country
            instructions: Additional instructions (optional)
            
        Returns:
            Converted resume with metadata
        """
        # Clean the text
        clean_text = clean_extracted_text(resume_text)
        
        # Get country guidelines
        guidelines = self.COUNTRY_GUIDELINES.get(target_country, {})
        
        # Use AI service to convert
        result = await ai_service.convert_resume_for_country(
            clean_text, 
            target_country, 
            instructions
        )
        
        # Add guidelines to result
        result['guidelines'] = guidelines
        
        return result
    
    def extract_resume_sections(self, resume_text: str) -> Dict[str, str]:
        """
        Extract sections from resume text
        
        Args:
            resume_text: Resume text
            
        Returns:
            Dictionary of section titles and content
        """
        sections = {}
        
        # Common section headers
        section_patterns = [
            r'(?i)(summary|profile|objective)[\s:]*\n(.*?)(?=\n[A-Z\s]{3,}:|\Z)',
            r'(?i)(experience|employment|work\s+history)[\s:]*\n(.*?)(?=\n[A-Z\s]{3,}:|\Z)',
            r'(?i)(education|academic)[\s:]*\n(.*?)(?=\n[A-Z\s]{3,}:|\Z)',
            r'(?i)(skills|competencies)[\s:]*\n(.*?)(?=\n[A-Z\s]{3,}:|\Z)',
            r'(?i)(certifications?|licenses?)[\s:]*\n(.*?)(?=\n[A-Z\s]{3,}:|\Z)',
            r'(?i)(references?)[\s:]*\n(.*?)(?=\n[A-Z\s]{3,}:|\Z)',
        ]
        
        for pattern in section_patterns:
            matches = re.finditer(pattern, resume_text, re.DOTALL)
            for match in matches:
                section_title = match.group(1).strip()
                section_content = match.group(2).strip()
                sections[section_title] = section_content
        
        return sections
    
    def format_resume_text(self, sections: Dict[str, str], target_country: str) -> str:
        """
        Format resume text according to country guidelines
        
        Args:
            sections: Dictionary of section titles and content
            target_country: Target country
            
        Returns:
            Formatted resume text
        """
        guidelines = self.COUNTRY_GUIDELINES.get(target_country, {})
        sections_order = guidelines.get('sections_order', list(sections.keys()))
        
        formatted_text = ""
        
        # Reorder sections
        for section_title in sections_order:
            # Find matching section (case-insensitive)
            for key, value in sections.items():
                if key.lower() in section_title.lower() or section_title.lower() in key.lower():
                    formatted_text += f"{section_title.upper()}\n"
                    formatted_text += f"{value}\n\n"
                    break
        
        return formatted_text.strip()
    
    def get_country_guidelines(self, country: str) -> Dict[str, Any]:
        """
        Get resume guidelines for a country
        
        Args:
            country: Country name
            
        Returns:
            Guidelines dictionary
        """
        return self.COUNTRY_GUIDELINES.get(country, {
            'typical_length': '1-2 pages',
            'photo': False,
            'personal_info': 'Minimal',
            'sections_order': ['Contact', 'Experience', 'Education', 'Skills'],
            'date_format': 'MM/YYYY',
            'focus': 'Clear and concise'
        })
    
    def validate_resume_length(self, resume_text: str, target_country: str) -> Dict[str, Any]:
        """
        Validate resume length for target country
        
        Args:
            resume_text: Resume text
            target_country: Target country
            
        Returns:
            Validation result
        """
        word_count = len(resume_text.split())
        page_count = word_count / 250  # Approximate words per page
        
        guidelines = self.COUNTRY_GUIDELINES.get(target_country, {})
        typical_length = guidelines.get('typical_length', '1-2 pages')
        
        # Parse typical length
        if '-' in typical_length:
            min_pages, max_pages = typical_length.split('-')
            min_pages = int(min_pages.split()[0])
            max_pages = int(max_pages.split()[0])
        else:
            min_pages = 1
            max_pages = int(typical_length.split()[0]) if typical_length else 2
        
        is_appropriate = min_pages <= page_count <= max_pages
        
        return {
            'word_count': word_count,
            'estimated_pages': round(page_count, 1),
            'target_range': typical_length,
            'is_appropriate_length': is_appropriate,
            'recommendation': f"Resume should be {typical_length}" if not is_appropriate else "Length is appropriate"
        }

