"""Routes package - blueprint registration"""
from routes.auth import auth_bp
from routes.books import books_bp
from routes.stores import stores_bp

__all__ = ['auth_bp', 'books_bp', 'stores_bp']