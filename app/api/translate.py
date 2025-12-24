"""
Voice translation API endpoints (Optional - requires ElevenLabs API)
"""
from fastapi import APIRouter, HTTPException, status, Depends, Body
from app.api.auth import get_current_user
from app.services.ai_service import ai_service
from typing import Optional
import os
from dotenv import load_dotenv

load_dotenv()

router = APIRouter(prefix="/translate", tags=["Translation"])


@router.post("/translate-text", response_model=dict)
async def translate_text(
    text: str = Body(..., embed=True),
    source_language: str = Body(..., embed=True),
    target_language: str = Body(..., embed=True),
    current_user: dict = Depends(get_current_user)
):
    """
    Translate text from source language to target language
    
    Args:
        text: Text to translate
        source_language: Source language
        target_language: Target language
        current_user: Current authenticated user
        
    Returns:
        Translated text
    """
    try:
        # Create translation prompt
        from langchain.prompts import PromptTemplate
        from langchain.chains import LLMChain
        
        prompt_template = """Translate the following text from {source_language} to {target_language}.
Provide ONLY the translation, without any explanations or additional text.

Text to translate: {text}

Translation:"""
        
        prompt = PromptTemplate(
            template=prompt_template,
            input_variables=["text", "source_language", "target_language"]
        )
        
        chain = LLMChain(llm=ai_service.llm, prompt=prompt)
        
        result = await chain.ainvoke({
            "text": text,
            "source_language": source_language,
            "target_language": target_language
        })
        
        translated_text = result['text'].strip()
        
        return {
            "success": True,
            "original_text": text,
            "translated_text": translated_text,
            "source_language": source_language,
            "target_language": target_language
        }
    
    except Exception as e:
        print(f"Error translating text: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error translating text: {str(e)}"
        )


@router.post("/translate-voice", response_model=dict)
async def translate_voice(
    text: str = Body(..., embed=True),
    source_language: str = Body(..., embed=True),
    target_language: str = Body(..., embed=True),
    voice_id: Optional[str] = Body(None, embed=True),
    current_user: dict = Depends(get_current_user)
):
    """
    Translate text and generate voice output using ElevenLabs
    
    Args:
        text: Text to translate
        source_language: Source language
        target_language: Target language
        voice_id: ElevenLabs voice ID (optional)
        current_user: Current authenticated user
        
    Returns:
        Translated text and audio URL
    """
    try:
        elevenlabs_api_key = os.getenv("ELEVENLABS_API_KEY")
        
        if not elevenlabs_api_key:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Voice translation service is not configured. Please add ELEVENLABS_API_KEY to environment."
            )
        
        # First, translate the text
        from langchain.prompts import PromptTemplate
        from langchain.chains import LLMChain
        
        prompt_template = """Translate the following text from {source_language} to {target_language}.
Provide ONLY the translation, without any explanations or additional text.

Text to translate: {text}

Translation:"""
        
        prompt = PromptTemplate(
            template=prompt_template,
            input_variables=["text", "source_language", "target_language"]
        )
        
        chain = LLMChain(llm=ai_service.llm, prompt=prompt)
        
        result = await chain.ainvoke({
            "text": text,
            "source_language": source_language,
            "target_language": target_language
        })
        
        translated_text = result['text'].strip()
        
        # Generate voice using ElevenLabs
        try:
            from elevenlabs import generate, set_api_key
            import uuid
            
            set_api_key(elevenlabs_api_key)
            
            # Use default voice if not specified
            if not voice_id:
                voice_id = "21m00Tcm4TlvDq8ikWAM"  # Default ElevenLabs voice
            
            # Generate audio
            audio = generate(
                text=translated_text,
                voice=voice_id
            )
            
            # Save audio file
            audio_filename = f"{uuid.uuid4()}.mp3"
            audio_path = os.path.join("backend/uploads", audio_filename)
            
            with open(audio_path, 'wb') as f:
                f.write(audio)
            
            return {
                "success": True,
                "original_text": text,
                "translated_text": translated_text,
                "source_language": source_language,
                "target_language": target_language,
                "audio_file": audio_filename,
                "audio_url": f"/uploads/{audio_filename}"
            }
        
        except Exception as voice_error:
            print(f"Error generating voice: {voice_error}")
            # Return text translation even if voice generation fails
            return {
                "success": True,
                "original_text": text,
                "translated_text": translated_text,
                "source_language": source_language,
                "target_language": target_language,
                "audio_error": "Voice generation failed, text translation successful"
            }
    
    except Exception as e:
        print(f"Error in voice translation: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error in voice translation: {str(e)}"
        )


@router.get("/supported-languages", response_model=dict)
async def get_supported_languages(current_user: dict = Depends(get_current_user)):
    """
    Get list of supported languages for translation
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        List of supported languages
    """
    # Common languages supported
    languages = [
        {"code": "en", "name": "English"},
        {"code": "es", "name": "Spanish"},
        {"code": "fr", "name": "French"},
        {"code": "de", "name": "German"},
        {"code": "it", "name": "Italian"},
        {"code": "pt", "name": "Portuguese"},
        {"code": "ru", "name": "Russian"},
        {"code": "zh", "name": "Chinese"},
        {"code": "ja", "name": "Japanese"},
        {"code": "ko", "name": "Korean"},
        {"code": "ar", "name": "Arabic"},
        {"code": "hi", "name": "Hindi"},
        {"code": "tr", "name": "Turkish"},
        {"code": "pl", "name": "Polish"},
        {"code": "nl", "name": "Dutch"},
        {"code": "sv", "name": "Swedish"},
        {"code": "no", "name": "Norwegian"},
        {"code": "da", "name": "Danish"},
        {"code": "fi", "name": "Finnish"},
        {"code": "el", "name": "Greek"}
    ]
    
    return {
        "success": True,
        "languages": languages,
        "count": len(languages)
    }


@router.get("/available-voices", response_model=dict)
async def get_available_voices(current_user: dict = Depends(get_current_user)):
    """
    Get list of available ElevenLabs voices
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        List of available voices
    """
    try:
        elevenlabs_api_key = os.getenv("ELEVENLABS_API_KEY")
        
        if not elevenlabs_api_key:
            return {
                "success": False,
                "message": "ElevenLabs API key not configured",
                "voices": []
            }
        
        # Default voices (can be extended with actual API call)
        voices = [
            {"id": "21m00Tcm4TlvDq8ikWAM", "name": "Rachel", "language": "English"},
            {"id": "AZnzlk1XvdvUeBnXmlld", "name": "Domi", "language": "English"},
            {"id": "EXAVITQu4vr4xnSDxMaL", "name": "Bella", "language": "English"},
            {"id": "ErXwobaYiN019PkySvjV", "name": "Antoni", "language": "English"},
            {"id": "MF3mGyEYCl7XYWbV9V6O", "name": "Elli", "language": "English"},
            {"id": "TxGEqnHWrfWFTfGW9XjX", "name": "Josh", "language": "English"}
        ]
        
        return {
            "success": True,
            "voices": voices,
            "count": len(voices)
        }
    
    except Exception as e:
        print(f"Error fetching voices: {e}")
        return {
            "success": False,
            "message": str(e),
            "voices": []
        }

