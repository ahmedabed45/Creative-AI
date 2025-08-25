#!/usr/bin/env python3
"""
Production Configuration for CreativeStudio AI Backend
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class ProductionConfig:
    """Production configuration settings"""
    
    # Server Configuration
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 8080))
    THREADS = int(os.getenv('THREADS', 4))
    
    # Flask Configuration
    DEBUG = False
    TESTING = False
    SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production')
    
    # File Upload Configuration
    MAX_CONTENT_LENGTH = 1024 * 1024 * 1024  # 1GB
    UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', 'uploads')
    OUTPUT_FOLDER = os.getenv('OUTPUT_FOLDER', 'outputs')
    
    # AI Model Configuration
    TRANSFORMERS_CACHE = os.getenv('TRANSFORMERS_CACHE', './models_cache')
    HF_HOME = os.getenv('HF_HOME', './models_cache')
    
    # API Keys (set these in .env file)
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    CANVA_API_KEY = os.getenv('CANVA_API_KEY')
    ABYSS_ASCENDING_API_KEY = os.getenv('ABYSS_ASCENDING_API_KEY')
    
    # Database Configuration
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///outputs/projects.db')
    
    # Logging Configuration
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', 'logs/app.log')
    
    # Security Configuration
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', '*').split(',')
    
    @classmethod
    def validate_config(cls):
        """Validate required configuration"""
        required_vars = []
        
        if not cls.OPENAI_API_KEY:
            required_vars.append('OPENAI_API_KEY')
        
        if required_vars:
            print("⚠️  Warning: Missing required environment variables:")
            for var in required_vars:
                print(f"   - {var}")
            print("   Set these in your .env file for full functionality")
        
        return len(required_vars) == 0

# Export configuration
config = ProductionConfig()
