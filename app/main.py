"""
GlobalMove AI - Main FastAPI Application
Advanced global mobility assistant with visa extraction, form autofill, 
document validation, cultural intelligence, and resume conversion.
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv

# Import database
from app.database.mongo import MongoDB

# Import API routers
from app.api.auth import router as auth_router
from app.api.visa import router as visa_router
from app.api.forms import router as forms_router
from app.api.validator import router as validator_router
from app.api.culture import router as culture_router
from app.api.culture_living import router as culture_living_router
from app.api.resume import router as resume_router
from app.api.translate import router as translate_router
from app.api.local_connector import router as local_connector_router

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager for startup and shutdown events
    """
    # Startup
    print("🚀 Starting GlobalMove AI...")
    await MongoDB.connect_db()
    print("✅ Application started successfully!")
    
    yield
    
    # Shutdown
    print("🛑 Shutting down GlobalMove AI...")
    await MongoDB.close_db()
    print("✅ Application shut down successfully!")


# Initialize FastAPI app
app = FastAPI(
    title="GlobalMove AI",
    description="Advanced global mobility assistant with AI-powered visa extraction, form autofill, document validation, cultural intelligence, and resume conversion.",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Mount static files (uploads)
if not os.path.exists("backend/uploads"):
    os.makedirs("backend/uploads")

app.mount("/uploads", StaticFiles(directory="backend/uploads"), name="uploads")


# Include API routers
app.include_router(auth_router)
app.include_router(visa_router)
app.include_router(forms_router)
app.include_router(validator_router)
app.include_router(culture_router)
app.include_router(culture_living_router)
app.include_router(resume_router)
app.include_router(translate_router)
app.include_router(local_connector_router)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Welcome to GlobalMove AI",
        "version": "1.0.0",
        "description": "Advanced global mobility assistant",
        "endpoints": {
            "docs": "/docs",
            "health": "/health",
            "auth": "/auth",
            "visa": "/visa",
            "forms": "/forms",
            "validator": "/validator",
            "culture": "/culture",
            "culture_living": "/culture-living",
            "resume": "/resume",
            "translate": "/translate",
            "local_connector": "/local-connector"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        # Check database connection
        db = MongoDB.get_database()
        if db is None:
            return JSONResponse(
                status_code=503,
                content={
                    "status": "unhealthy",
                    "database": "disconnected"
                }
            )
        
        return {
            "status": "healthy",
            "database": "connected",
            "version": "1.0.0"
        }
    except Exception as e:
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "error": str(e)
            }
        )


@app.get("/api-test")
async def api_test():
    """API test endpoint"""
    return {
        "status": "success",
        "message": "API is working correctly",
        "modules": {
            "visa_extraction": "available",
            "form_autofill": "available",
            "document_validator": "available",
            "cultural_intelligence": "available",
            "resume_converter": "available",
            "voice_translation": "available"
        }
    }


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler"""
    print(f"Global exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": str(exc)
        }
    )


if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("PORT", "8000"))
    
    print(f"""
    ╔══════════════════════════════════════════════════════════╗
    ║             🌍 GlobalMove AI Server 🌍                  ║
    ║                                                          ║
    ║  Advanced Global Mobility Assistant                      ║
    ║  • Visa Requirement Extraction                           ║
    ║  • AI Form Autofill                                      ║
    ║  • Document Validation                                   ║
    ║  • Cultural Intelligence                                 ║
    ║  • Resume Converter                                      ║
    ║  • Voice Translation                                     ║
    ║                                                          ║
    ║  Server starting on: http://localhost:{port}            ║
    ║  API Documentation: http://localhost:{port}/docs        ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=port,
        reload=True
    )

