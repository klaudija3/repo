"""Database module for SQLAlchemy connection and session management"""
import logging
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from sqlalchemy.pool import NullPool

logger = logging.getLogger(__name__)

class DatabaseManager:
    """Manages SQLAlchemy engine and sessions"""
    _engine = None
    _session_factory = None

    @classmethod
    def init_db(cls, config):
        """Initialize the database engine and session factory"""
        if cls._engine is not None:
            return

        # Build database URI - allow override via DATABASE_URL env var
        database_url = os.getenv('DATABASE_URL')
        if database_url:
            db_uri = database_url
            engine_options = {}
        elif getattr(config, 'TESTING', False):
            db_uri = 'sqlite:////tmp/test_webshop.db'
            engine_options = {}
        else:
            db_uri = (
                f"postgresql+psycopg://{config.DB_USER}:{config.DB_PASSWORD}"
                f"@{config.DB_HOST}:{config.DB_PORT}/{config.DB_NAME}"
            )
            engine_options = {
                'pool_pre_ping': True,
                'pool_recycle': 300,
                'pool_size': config.DB_POOL_SIZE,
                'max_overflow': config.DB_MAX_OVERFLOW,
            }

        try:
            cls._engine = create_engine(db_uri, **engine_options)
            cls._session_factory = sessionmaker(bind=cls._engine)
            logger.info(f"Database engine initialized: {db_uri}")
        except Exception as e:
            logger.error(f"Failed to initialize database: {str(e)}")
            raise

    @classmethod
    def get_session(cls):
        """Get a new database session"""
        if cls._session_factory is None:
            raise RuntimeError("Database not initialized. Call init_db first.")
        return cls._session_factory()

    @classmethod
    def get_scoped_session(cls):
        """Get a scoped session for request lifecycle"""
        if cls._session_factory is None:
            raise RuntimeError("Database not initialized. Call init_db first.")
        return scoped_session(cls._session_factory)

    @classmethod
    def close_all(cls):
        """Close all connections"""
        if cls._engine:
            cls._engine.dispose()
            logger.info("Database engine disposed")

    @classmethod
    def get_engine(cls):
        """Get the SQLAlchemy engine"""
        if cls._engine is None:
            raise RuntimeError("Database not initialized. Call init_db first.")
        return cls._engine


# For compatibility with existing code
DatabasePool = DatabaseManager
get_db_session = DatabaseManager.get_session
