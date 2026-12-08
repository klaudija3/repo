"""Utilities and decorators for validation and error handling"""
import re
import logging
from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt

logger = logging.getLogger(__name__)

# Role definitions
ROLES = {'customer': 0, 'admin': 1}


def validate_password(password, config=None):
    """Validate password strength based on config"""
    errors = []

    if config is None:
        # Use defaults if config not provided
        min_length = 10
        require_uppercase = True
        require_numbers = True
        require_special = True
    else:
        min_length = config.MIN_PASSWORD_LENGTH
        require_uppercase = config.REQUIRE_UPPERCASE
        require_numbers = config.REQUIRE_NUMBERS
        require_special = config.REQUIRE_SPECIAL_CHARS

    if len(password) < min_length:
        errors.append(f'Password must be at least {min_length} characters')

    if require_uppercase and not re.search(r'[A-Z]', password):
        errors.append('Password must contain uppercase letters')

    if require_numbers and not re.search(r'[0-9]', password):
        errors.append('Password must contain numbers')

    if require_special and not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        errors.append('Password must contain special characters')

    return errors


def validate_email_format(email):
    """Validate email format"""
    try:
        from email_validator import validate_email, EmailNotValidError
        valid = validate_email(email, check_deliverability=False)
        return valid.email, None
    except EmailNotValidError as e:
        return None, f'Invalid email: {str(e)}'


def validate_username(username):
    """Validate username format"""
    if not re.match(r'^[a-zA-Z0-9_-]{3,20}$', username):
        return False, 'Username must be 3-20 characters, alphanumeric with underscore/hyphen'
    return True, None


def role_required(required_role):
    """Decorator to check user role"""
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            claims = get_jwt()
            user_role = claims.get('role', 'customer')

            if ROLES.get(user_role, -1) < ROLES.get(required_role, -1):
                logger.warning(f"Authorization failed: user role {user_role} < required {required_role}")
                return jsonify({'error': 'Insufficient permissions'}), 403

            return fn(*args, **kwargs)
        return wrapper
    return decorator