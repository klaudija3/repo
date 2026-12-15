"""Configuration module for the Flask Bookstore application"""
import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Base configuration"""
    # Flask
    DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
    TESTING = False  # Default for all configs; overridden by TestingConfig
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-change-in-production')

    # JWT
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(seconds=int(os.getenv('ACCESS_TOKEN_EXPIRES', 1800)))
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(seconds=int(os.getenv('REFRESH_TOKEN_EXPIRES', 604800)))

    # Database (PostgreSQL)
    DB_HOST = os.getenv('DB_HOST')
    DB_PORT = int(os.getenv('DB_PORT', 5432))
    DB_NAME = os.getenv('DB_NAME')
    DB_USER = os.getenv('DB_USER')
    DB_PASSWORD = os.getenv('DB_PASSWORD')
    DB_POOL_SIZE = int(os.getenv('DB_POOL_SIZE', 20))
    DB_MAX_OVERFLOW = int(os.getenv('DB_MAX_OVERFLOW', 40))

    # SQLAlchemy
    SQLALCHEMY_DATABASE_URI = None  # Built dynamically
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_pre_ping': True,
        'pool_recycle': 300,
        'pool_size': DB_POOL_SIZE,
        'max_overflow': DB_MAX_OVERFLOW,
    }

    # Encryption (for private data)
    ENCRYPTION_KEY = os.getenv('ENCRYPTION_KEY')  # base64-encoded 32-byte key
    ENCRYPTION_KEY_VERSION = int(os.getenv('ENCRYPTION_KEY_VERSION', 1))

    # Table names (matching schema.sql)
    USERS_TABLE = 'users'
    USER_CREDENTIALS_TABLE = 'user_credentials'
    USER_PRIVATE_DATA_TABLE = 'user_private_data'
    USER_ADDRESSES_TABLE = 'user_addresses'
    PASSWORD_RESET_TOKENS_TABLE = 'password_reset_tokens'

    BOOKS_TABLE = 'books'
    BOOK_TRANSLATIONS_TABLE = 'book_translations'
    BOOK_IMAGES_TABLE = 'book_images'
    BOOK_IMAGE_TRANSLATIONS_TABLE = 'book_image_translations'

    PUBLISHERS_TABLE = 'publishers'
    SUPPLIERS_TABLE = 'suppliers'
    CATEGORIES_TABLE = 'categories'

    REVIEWS_TABLE = 'reviews'
    CARTS_TABLE = 'carts'
    CART_ITEMS_TABLE = 'cart_items'

    ORDERS_TABLE = 'orders'
    ORDER_ITEMS_TABLE = 'order_items'
    ORDER_CONTACT_DATA_TABLE = 'order_contact_data'
    ORDER_ADDRESSES_TABLE = 'order_addresses'

    STORES_TABLE = 'stores'
    STORE_TRANSLATIONS_TABLE = 'store_translations'
    STORE_OPENING_HOURS_TABLE = 'store_opening_hours'
    STORE_NOTICES_TABLE = 'store_notices'
    STORE_NOTICE_TRANSLATIONS_TABLE = 'store_notice_translations'
    STORE_IMAGES_TABLE = 'store_images'
    STORE_IMAGE_TRANSLATIONS_TABLE = 'store_image_translations'

    LANGUAGES_TABLE = 'languages'

    # Security
    CORS_ORIGINS = os.getenv('ALLOWED_ORIGINS', 'http://localhost:3000').split(',')

    # Rate Limiting
    RATE_LIMIT_LOGIN = os.getenv('RATE_LIMIT_LOGIN', '5 per minute')
    RATE_LIMIT_REGISTER = os.getenv('RATE_LIMIT_REGISTER', '3 per hour')
    RATE_LIMIT_API = os.getenv('RATE_LIMIT_API', '100 per hour')

    # Account Lockout
    MAX_LOGIN_ATTEMPTS = int(os.getenv('MAX_LOGIN_ATTEMPTS', 5))
    LOCKOUT_DURATION = int(os.getenv('LOCKOUT_DURATION', 900))

    # Password Requirements
    MIN_PASSWORD_LENGTH = int(os.getenv('MIN_PASSWORD_LENGTH', 10))
    REQUIRE_UPPERCASE = os.getenv('REQUIRE_UPPERCASE', 'True').lower() == 'true'
    REQUIRE_NUMBERS = os.getenv('REQUIRE_NUMBERS', 'True').lower() == 'true'
    REQUIRE_SPECIAL_CHARS = os.getenv('REQUIRE_SPECIAL_CHARS', 'True').lower() == 'true'

    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

    # Email Configuration
    MAIL_SERVER = os.getenv('MAIL_SERVER', 'localhost')
    MAIL_PORT = int(os.getenv('MAIL_PORT', 587))
    MAIL_USE_TLS = os.getenv('MAIL_USE_TLS', 'True').lower() == 'true'
    MAIL_USERNAME = os.getenv('MAIL_USERNAME', '')
    MAIL_PASSWORD = os.getenv('MAIL_PASSWORD', '')
    MAIL_DEFAULT_SENDER = os.getenv('MAIL_DEFAULT_SENDER', 'noreply@bookstore.com')

    # Email Token Expiration (in seconds)
    EMAIL_VERIFICATION_EXPIRES = int(os.getenv('EMAIL_VERIFICATION_EXPIRES', 86400))  # 24 hours
    PASSWORD_RESET_EXPIRES = int(os.getenv('PASSWORD_RESET_EXPIRES', 3600))  # 1 hour

    # Frontend URLs (for email links)
    FRONTEND_URL = os.getenv('FRONTEND_URL', 'http://localhost:3000')

    # Pagination
    DEFAULT_PAGE_SIZE = int(os.getenv('DEFAULT_PAGE_SIZE', 20))
    MAX_PAGE_SIZE = int(os.getenv('MAX_PAGE_SIZE', 100))

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False

class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    JWT_SECRET_KEY = 'test-secret-key'
    ENCRYPTION_KEY = 'dGVzdC1rZXktMTIzNDU2Nzg5MDEyMzQ1Njc4OTAxMjM='  # base64 of 32-byte test key

# Config dictionary
config_dict = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}


def get_sqlalchemy_uri(config):
    """Build SQLAlchemy database URI from config."""
    # Allow override via DATABASE_URL env var
    database_url = os.getenv('DATABASE_URL')
    if database_url:
        return database_url

    # Use file-based SQLite for testing
    if getattr(config, 'TESTING', False):
        return 'sqlite:////tmp/test_webshop.db'
    return (
        f"postgresql+psycopg://{config.DB_USER}:{config.DB_PASSWORD}"
        f"@{config.DB_HOST}:{config.DB_PORT}/{config.DB_NAME}"
    )