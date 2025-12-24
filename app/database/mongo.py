"""
MongoDB database connection and configuration using Motor async driver
"""
from motor.motor_asyncio import AsyncIOMotorClient
from typing import Optional
import os
from dotenv import load_dotenv

load_dotenv()

class MongoDB:
    """MongoDB connection manager"""
    
    client: Optional[AsyncIOMotorClient] = None
    database = None
    
    @classmethod
    async def connect_db(cls):
        """Establish database connection"""
        mongodb_uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017/globalmove")
        cls.client = AsyncIOMotorClient(mongodb_uri)
        
        # Extract database name from URI or use default
        db_name = mongodb_uri.split('/')[-1] if '/' in mongodb_uri else "globalmove"
        cls.database = cls.client[db_name]
        
        print(f"✅ Connected to MongoDB: {db_name}")
        
    @classmethod
    async def close_db(cls):
        """Close database connection"""
        if cls.client:
            cls.client.close()
            print("❌ MongoDB connection closed")
    
    @classmethod
    def get_database(cls):
        """Get database instance"""
        return cls.database
    
    @classmethod
    def get_collection(cls, collection_name: str):
        """Get specific collection"""
        return cls.database[collection_name]


# Collection names
USERS_COLLECTION = "users"
VISA_RESULTS_COLLECTION = "visa_results"
DOCUMENTS_COLLECTION = "documents"
CULTURAL_BRIEFS_COLLECTION = "cultural_briefs"
RESUMES_COLLECTION = "resumes"

