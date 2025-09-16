# Configuration file for the Agricultural AI System

import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Base configuration class"""
    
    # API Keys (set these in environment variables or .env file)
    OPENWEATHER_API_KEY = os.environ.get('OPENWEATHER_API_KEY', 'your_openweather_api_key')
    SOILGRIDS_API_KEY = os.environ.get('SOILGRIDS_API_KEY', 'your_soilgrids_api_key')
    GOOGLE_TRANSLATE_API_KEY = os.environ.get('GOOGLE_TRANSLATE_API_KEY', 'your_google_translate_api_key')
    
    # Database Configuration
    DATABASE_PATH = os.environ.get('DATABASE_PATH', 'agricultural_data.db')
    
    # File Upload Configuration
    UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
    
    # Model Configuration
    MODEL_PATH = os.environ.get('MODEL_PATH', 'models')
    
    # Language Configuration
    DEFAULT_LANGUAGE = os.environ.get('DEFAULT_LANGUAGE', 'en')
    SUPPORTED_LANGUAGES = {
        'en': 'English',
        'hi': 'Hindi',
        'mr': 'Marathi',
        'ta': 'Tamil',
        'te': 'Telugu',
        'kn': 'Kannada',
        'gu': 'Gujarati',
        'bn': 'Bengali'
    }
    
    # Cache Configuration
    CACHE_TIMEOUT = int(os.environ.get('CACHE_TIMEOUT', 3600))  # 1 hour
    MAX_CACHE_SIZE = int(os.environ.get('MAX_CACHE_SIZE', 1000))  # Max cached items
    
    # Offline Mode Configuration
    OFFLINE_DATA_RETENTION_DAYS = int(os.environ.get('OFFLINE_DATA_RETENTION_DAYS', 30))
    
    # API Rate Limiting
    API_RATE_LIMIT = int(os.environ.get('API_RATE_LIMIT', 100))  # requests per minute
    
    # Logging Configuration
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    LOG_FILE = os.environ.get('LOG_FILE', 'agricultural_ai.log')

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    FLASK_ENV = 'development'

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    FLASK_ENV = 'production'

class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    DATABASE_PATH = ':memory:'  # In-memory database for testing

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}

