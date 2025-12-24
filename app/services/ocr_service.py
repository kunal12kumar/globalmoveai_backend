"""
OCR Service using Tesseract for text extraction from images and PDFs
"""
import pytesseract
from PIL import Image
import os
from typing import Optional, List
import io

# Configure Tesseract path for Windows if needed
# Uncomment and set the correct path if Tesseract is not in PATH
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'


class OCRService:
    """OCR service for extracting text from images and documents"""
    
    @staticmethod
    async def extract_text_from_image(image_path: str, lang: str = 'eng') -> str:
        """
        Extract text from image file using Tesseract OCR
        
        Args:
            image_path: Path to image file
            lang: Language code for OCR (default: 'eng')
            
        Returns:
            Extracted text
        """
        try:
            # Open image
            image = Image.open(image_path)
            
            # Perform OCR
            text = pytesseract.image_to_string(image, lang=lang)
            
            return text.strip()
        except Exception as e:
            print(f"Error extracting text from image: {e}")
            return ""
    
    @staticmethod
    async def extract_text_from_bytes(image_bytes: bytes, lang: str = 'eng') -> str:
        """
        Extract text from image bytes using Tesseract OCR
        
        Args:
            image_bytes: Image data as bytes
            lang: Language code for OCR (default: 'eng')
            
        Returns:
            Extracted text
        """
        try:
            # Open image from bytes
            image = Image.open(io.BytesIO(image_bytes))
            
            # Perform OCR
            text = pytesseract.image_to_string(image, lang=lang)
            
            return text.strip()
        except Exception as e:
            print(f"Error extracting text from bytes: {e}")
            return ""
    
    @staticmethod
    async def extract_data_from_image(image_path: str, lang: str = 'eng') -> dict:
        """
        Extract structured data from image using Tesseract
        
        Args:
            image_path: Path to image file
            lang: Language code for OCR (default: 'eng')
            
        Returns:
            Dictionary with extracted data including text, confidence, etc.
        """
        try:
            # Open image
            image = Image.open(image_path)
            
            # Get detailed data
            data = pytesseract.image_to_data(image, lang=lang, output_type=pytesseract.Output.DICT)
            
            # Get text
            text = pytesseract.image_to_string(image, lang=lang)
            
            return {
                'text': text.strip(),
                'data': data,
                'n_boxes': len(data['text'])
            }
        except Exception as e:
            print(f"Error extracting data from image: {e}")
            return {
                'text': '',
                'data': {},
                'n_boxes': 0
            }
    
    @staticmethod
    async def detect_text_boxes(image_path: str) -> List[dict]:
        """
        Detect text boxes and their positions in image
        
        Args:
            image_path: Path to image file
            
        Returns:
            List of text boxes with positions and content
        """
        try:
            image = Image.open(image_path)
            
            # Get bounding boxes
            data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
            
            boxes = []
            n_boxes = len(data['text'])
            
            for i in range(n_boxes):
                if int(data['conf'][i]) > 0:  # Filter out low confidence
                    box = {
                        'text': data['text'][i],
                        'left': data['left'][i],
                        'top': data['top'][i],
                        'width': data['width'][i],
                        'height': data['height'][i],
                        'confidence': data['conf'][i]
                    }
                    boxes.append(box)
            
            return boxes
        except Exception as e:
            print(f"Error detecting text boxes: {e}")
            return []
    
    @staticmethod
    def is_image_file(filename: str) -> bool:
        """
        Check if file is an image
        
        Args:
            filename: Filename to check
            
        Returns:
            True if image, False otherwise
        """
        image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.gif', '.webp']
        return any(filename.lower().endswith(ext) for ext in image_extensions)
    
    @staticmethod
    async def preprocess_image(image_path: str, output_path: str) -> bool:
        """
        Preprocess image for better OCR results
        
        Args:
            image_path: Path to input image
            output_path: Path to save preprocessed image
            
        Returns:
            True if successful, False otherwise
        """
        try:
            from PIL import ImageEnhance, ImageFilter
            
            # Open image
            image = Image.open(image_path)
            
            # Convert to grayscale
            image = image.convert('L')
            
            # Enhance contrast
            enhancer = ImageEnhance.Contrast(image)
            image = enhancer.enhance(2.0)
            
            # Sharpen
            image = image.filter(ImageFilter.SHARPEN)
            
            # Save preprocessed image
            image.save(output_path)
            
            return True
        except Exception as e:
            print(f"Error preprocessing image: {e}")
            return False

