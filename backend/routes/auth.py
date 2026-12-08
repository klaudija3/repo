"""Authentication routes blueprint"""
import logging
import uuid
from datetime import datetime
from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    jwt_required, create_access_token, create_refresh_token,
    get_jwt_identity, get_jwt
)
from werkzeug.security import generate_password_hash, check_password_hash

from config import config_dict
from services.auth_service import get_auth_service
from utils import validate_email_format, validate_password, validate_username

logger = logging.getLogger(__name__)

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


def get_config():
    """Get config for validation"""
    return config_dict['default']


@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new user"""
    data = request.get_json()

    if not data:
        return jsonify({'error': 'Request body required'}), 400

    email = data.get('email', '').strip()
    password = data.get('password', '')
    private_data = data.get('private_data')  # Optional: first_name, last_name, phone, etc.

    if not email or not password:
        return jsonify({'error': 'Email and password required'}), 400

    # Validate email
    email, email_error = validate_email_format(email)
    if email_error:
        return jsonify({'error': email_error}), 400

    # Validate password
    password_errors = validate_password(password, get_config())
    if password_errors:
        return jsonify({'error': 'Password requirements not met', 'details': password_errors}), 400

    try:
        auth_service = get_auth_service()
        user, access_token, refresh_token = auth_service.register_user(
            email=email,
            password=password,
            private_data=private_data,
        )

        return jsonify({
            'message': 'User registered successfully',
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user_id': str(user.id),
        }), 201

    except ValueError as e:
        return jsonify({'error': str(e)}), 409
    except Exception as e:
        logger.error(f"Registration error: {str(e)}")
        return jsonify({'error': 'Registration failed. Please try again later'}), 500


@auth_bp.route('/login', methods=['POST'])
def login():
    """Login user and return JWT tokens"""
    data = request.get_json()

    if not data:
        return jsonify({'error': 'Request body required'}), 400

    email = data.get('email', '').strip()
    password = data.get('password', '')

    if not email or not password:
        return jsonify({'error': 'Email and password required'}), 400

    try:
        auth_service = get_auth_service()
        user, access_token, refresh_token = auth_service.authenticate_user(email, password)

        return jsonify({
            'message': 'Login successful',
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user_id': str(user.id),
            'role': user.role,
        }), 200

    except ValueError as e:
        return jsonify({'error': str(e)}), 401
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        return jsonify({'error': 'Login failed. Please try again later'}), 500


@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    """Refresh access token using refresh token"""
    user_id = get_jwt_identity()
    claims = get_jwt()

    role = claims.get('role', 'customer')
    email = claims.get('email', '')

    access_token = create_access_token(
        identity=user_id,
        additional_claims={'role': role, 'email': email}
    )
    return jsonify({'access_token': access_token}), 200


@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    """Logout user (token blacklist handled client-side)"""
    logger.info(f"User logged out: {get_jwt_identity()}")
    return jsonify({'message': 'Logged out successfully'}), 200


@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    """Get current user profile"""
    user_id = uuid.UUID(get_jwt_identity())

    try:
        auth_service = get_auth_service()
        profile = auth_service.get_user_profile(user_id)

        if not profile:
            return jsonify({'error': 'User not found'}), 404

        return jsonify(profile), 200

    except Exception as e:
        logger.error(f"Profile fetch error: {str(e)}")
        return jsonify({'error': 'Failed to fetch profile'}), 500


@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_me():
    """Get current user profile (alias for /auth/profile)"""
    return get_profile()


@auth_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    """Update user's private profile data"""
    user_id = uuid.UUID(get_jwt_identity())
    data = request.get_json() or {}

    # Allowed fields for private data
    allowed_fields = ['first_name', 'last_name', 'phone', 'date_of_birth', 'gender']
    private_data = {k: v for k, v in data.items() if k in allowed_fields}

    if not private_data:
        return jsonify({'error': 'No valid fields to update'}), 400

    try:
        auth_service = get_auth_service()
        auth_service.update_private_data(user_id, private_data)

        return jsonify({'message': 'Profile updated successfully'}), 200

    except Exception as e:
        logger.error(f"Profile update error: {str(e)}")
        return jsonify({'error': 'Failed to update profile'}), 500


@auth_bp.route('/addresses', methods=['GET'])
@jwt_required()
def list_addresses():
    """List user's saved addresses"""
    user_id = uuid.UUID(get_jwt_identity())

    try:
        auth_service = get_auth_service()
        profile = auth_service.get_user_profile(user_id)

        if not profile:
            return jsonify({'error': 'User not found'}), 404

        return jsonify({'addresses': profile.get('addresses', [])}), 200

    except Exception as e:
        logger.error(f"List addresses error: {str(e)}")
        return jsonify({'error': 'Failed to fetch addresses'}), 500


@auth_bp.route('/addresses', methods=['POST'])
@jwt_required()
def add_address():
    """Add a new saved address"""
    user_id = uuid.UUID(get_jwt_identity())
    data = request.get_json() or {}

    required_fields = ['street', 'city', 'postal_code', 'country']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400

    is_default_shipping = data.get('is_default_shipping', False)
    is_default_billing = data.get('is_default_billing', False)

    try:
        auth_service = get_auth_service()
        address = auth_service.add_address(
            user_id=user_id,
            address_data=data,
            is_default_shipping=is_default_shipping,
            is_default_billing=is_default_billing,
        )

        return jsonify({
            'message': 'Address added successfully',
            'address_id': str(address.id),
        }), 201

    except Exception as e:
        logger.error(f"Add address error: {str(e)}")
        return jsonify({'error': 'Failed to add address'}), 500


@auth_bp.route('/addresses/<address_id>', methods=['PUT'])
@jwt_required()
def update_address(address_id):
    """Update a saved address"""
    user_id = uuid.UUID(get_jwt_identity())
    data = request.get_json() or {}

    try:
        auth_service = get_auth_service()
        address = auth_service.update_address(
            user_id=user_id,
            address_id=uuid.UUID(address_id),
            address_data=data.get('address_data'),
            is_default_shipping=data.get('is_default_shipping'),
            is_default_billing=data.get('is_default_billing'),
        )

        if not address:
            return jsonify({'error': 'Address not found'}), 404

        return jsonify({'message': 'Address updated successfully'}), 200

    except ValueError:
        return jsonify({'error': 'Invalid address ID'}), 400
    except Exception as e:
        logger.error(f"Update address error: {str(e)}")
        return jsonify({'error': 'Failed to update address'}), 500


@auth_bp.route('/addresses/<address_id>', methods=['DELETE'])
@jwt_required()
def delete_address(address_id):
    """Delete a saved address"""
    user_id = uuid.UUID(get_jwt_identity())

    try:
        auth_service = get_auth_service()
        deleted = auth_service.delete_address(user_id, uuid.UUID(address_id))

        if not deleted:
            return jsonify({'error': 'Address not found'}), 404

        return jsonify({'message': 'Address deleted successfully'}), 200

    except ValueError:
        return jsonify({'error': 'Invalid address ID'}), 400
    except Exception as e:
        logger.error(f"Delete address error: {str(e)}")
        return jsonify({'error': 'Failed to delete address'}), 500


@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    """Request password reset email"""
    data = request.get_json() or {}
    email = data.get('email', '').strip().lower()

    if not email:
        return jsonify({'error': 'Email required'}), 400

    email, email_error = validate_email_format(email)
    if email_error:
        return jsonify({'error': email_error}), 400

    # Always return same message for security
    return jsonify({'message': 'If email exists in our system, password reset link sent'}), 200


@auth_bp.route('/reset-password', methods=['POST'])
def reset_password():
    """Reset password using token (placeholder - requires email service)"""
    data = request.get_json() or {}
    token = data.get('token')
    new_password = data.get('password')

    if not token or not new_password:
        return jsonify({'error': 'Token and new password required'}), 400

    password_errors = validate_password(new_password, get_config())
    if password_errors:
        return jsonify({'error': 'Password requirements not met', 'details': password_errors}), 400

    # In a full implementation, this would validate the token from email
    # For now, return a placeholder
    return jsonify({'message': 'Password reset functionality requires email service configuration'}), 501


@auth_bp.route('/change-password', methods=['POST'])
@jwt_required()
def change_password():
    """Change password for authenticated user"""
    user_id = uuid.UUID(get_jwt_identity())
    data = request.get_json() or {}
    current_password = data.get('current_password')
    new_password = data.get('new_password')

    if not current_password or not new_password:
        return jsonify({'error': 'Current and new password required'}), 400

    password_errors = validate_password(new_password, get_config())
    if password_errors:
        return jsonify({'error': 'Password requirements not met', 'details': password_errors}), 400

    try:
        auth_service = get_auth_service()
        session = auth_service._get_session()

        # Get user credentials
        from models import UserCredentials
        credentials = session.query(UserCredentials).filter(
            UserCredentials.user_id == user_id
        ).first()

        if not credentials or not check_password_hash(credentials.password_hash, current_password):
            return jsonify({'error': 'Current password is incorrect'}), 401

        # Update password
        credentials.password_hash = generate_password_hash(
            new_password, method='pbkdf2:sha256', salt_length=16
        )
        credentials.password_changed_at = datetime.utcnow()
        session.commit()

        return jsonify({'message': 'Password changed successfully'}), 200

    except Exception as e:
        logger.error(f"Change password error: {str(e)}")
        return jsonify({'error': 'Failed to change password'}), 500