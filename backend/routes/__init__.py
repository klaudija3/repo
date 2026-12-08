"""Routes package - blueprint registration"""
from routes.auth import auth_bp
from routes.books import books_bp
from routes.cart import cart_bp
from routes.checkout import checkout_bp
from routes.stores import stores_bp

__all__ = ['auth_bp', 'books_bp', 'cart_bp', 'checkout_bp', 'stores_bp']