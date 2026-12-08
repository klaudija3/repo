"""Authentication service with encryption support"""
import logging
import uuid
from datetime import datetime, timedelta
from typing import Optional, Tuple, Dict, Any

from sqlalchemy import select, and_
from sqlalchemy.orm import Session, joinedload

from models import (
    User, UserCredentials, UserPrivateData, UserAddress,
    PasswordResetToken
)
from database import get_db_session
from services.encryption import encrypt_dict, decrypt_dict
from config import config_dict
from werkzeug.security import generate_password_hash, check_password_hash

logger = logging.getLogger(__name__)


class AuthService:
    """Service for authentication operations"""

    def __init__(self, session: Optional[Session] = None):
        self._session = session
        self._owns_session = session is None
        self.config = config_dict['default']

    def _get_session(self) -> Session:
        if self._session is None:
            self._session = get_db_session()
        return self._session

    def close(self):
        if self._owns_session and self._session:
            self._session.close()
            self._session = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            self._get_session().rollback()
        else:
            self._get_session().commit()
        self.close()

    # ========================================================================
    # User registration and authentication
    # ========================================================================

    def register_user(
        self,
        email: str,
        password: str,
        private_data: Optional[Dict] = None,
    ) -> Tuple[User, str, str]:
        """Register a new user with credentials and optional private data"""
        session = self._get_session()

        # Check if user exists
        existing = session.query(User).filter(User.email == email.lower()).first()
        if existing:
            raise ValueError("Email already registered")

        # Hash password
        password_hash = generate_password_hash(password, method='pbkdf2:sha256', salt_length=16)

        # Create user
        user = User(
            email=email.lower(),
            role='customer',
            is_active=True,
        )
        session.add(user)
        session.flush()

        # Create credentials
        credentials = UserCredentials(
            user_id=user.id,
            password_hash=password_hash,
        )
        session.add(credentials)

        # Create private data if provided
        if private_data:
            encrypted_payload, nonce = encrypt_dict(private_data)
            private = UserPrivateData(
                user_id=user.id,
                encrypted_payload=encrypted_payload,
                nonce=nonce,
                key_version=1,  # get_key_version() if available
            )
            session.add(private)

        session.commit()
        session.refresh(user)

        # Generate tokens
        from flask_jwt_extended import create_access_token, create_refresh_token
        access_token = create_access_token(
            identity=str(user.id),
            additional_claims={'role': user.role, 'email': user.email}
        )
        refresh_token = create_refresh_token(
            identity=str(user.id),
            additional_claims={'role': user.role}
        )

        logger.info(f"New user registered: {user.id} ({email})")
        return user, access_token, refresh_token

    def authenticate_user(self, email: str, password: str) -> Tuple[User, str, str]:
        """Authenticate user and return tokens"""
        session = self._get_session()

        user = session.query(User).options(
            joinedload(User.credentials)
        ).filter(User.email == email.lower()).first()

        if not user:
            logger.warning(f"Login attempt for non-existent user: {email}")
            raise ValueError("Invalid credentials")

        if not user.is_active:
            raise ValueError("Account is disabled")

        credentials = user.credentials
        if not credentials:
            raise ValueError("Invalid credentials")

        if not check_password_hash(credentials.password_hash, password):
            raise ValueError("Invalid credentials")

        # Generate tokens
        from flask_jwt_extended import create_access_token, create_refresh_token
        access_token = create_access_token(
            identity=str(user.id),
            additional_claims={'role': user.role, 'email': user.email}
        )
        refresh_token = create_refresh_token(
            identity=str(user.id),
            additional_claims={'role': user.role}
        )

        logger.info(f"Successful login: {user.id}")
        return user, access_token, refresh_token

    def get_user_profile(self, user_id: uuid.UUID) -> Optional[Dict]:
        """Get user profile with decrypted private data"""
        session = self._get_session()
        user = session.query(User).options(
            joinedload(User.private_data),
            joinedload(User.addresses)
        ).filter(User.id == user_id).first()

        if not user:
            return None

        # Decrypt private data
        private_data = None
        if user.private_data:
            try:
                private_data = decrypt_dict(
                    user.private_data.encrypted_payload,
                    user.private_data.nonce
                )
            except Exception as e:
                logger.warning(f"Failed to decrypt private data for user {user_id}: {e}")

        # Decrypt addresses
        addresses = []
        for addr in user.addresses:
            try:
                addr_data = decrypt_dict(addr.encrypted_payload, addr.nonce)
                addresses.append({
                    'id': str(addr.id),
                    'label': addr.label,
                    'is_default_shipping': addr.is_default_shipping,
                    'is_default_billing': addr.is_default_billing,
                    **addr_data,
                })
            except Exception as e:
                logger.warning(f"Failed to decrypt address {addr.id}: {e}")

        return {
            'id': str(user.id),
            'email': user.email,
            'role': user.role,
            'is_active': user.is_active,
            'email_verified_at': user.email_verified_at.isoformat() if user.email_verified_at else None,
            'private_data': private_data,
            'addresses': addresses,
            'created_at': user.created_at.isoformat() if user.created_at else None,
        }

    def update_private_data(self, user_id: uuid.UUID, private_data: Dict) -> UserPrivateData:
        """Update user's private data"""
        session = self._get_session()

        private = session.query(UserPrivateData).filter(
            UserPrivateData.user_id == user_id
        ).first()

        encrypted_payload, nonce = encrypt_dict(private_data)

        if private:
            private.encrypted_payload = encrypted_payload
            private.nonce = nonce
            private.updated_at = datetime.utcnow()
        else:
            private = UserPrivateData(
                user_id=user_id,
                encrypted_payload=encrypted_payload,
                nonce=nonce,
                key_version=1,
            )
            session.add(private)

        session.commit()
        return private

    # ========================================================================
    # Address management
    # ========================================================================

    def add_address(
        self,
        user_id: uuid.UUID,
        address_data: Dict,
        is_default_shipping: bool = False,
        is_default_billing: bool = False,
    ) -> UserAddress:
        """Add a new address for user"""
        session = self._get_session()

        # If setting as default, unset existing defaults
        if is_default_shipping:
            session.query(UserAddress).filter(
                UserAddress.user_id == user_id,
                UserAddress.is_default_shipping == True
            ).update({'is_default_shipping': False})

        if is_default_billing:
            session.query(UserAddress).filter(
                UserAddress.user_id == user_id,
                UserAddress.is_default_billing == True
            ).update({'is_default_billing': False})

        encrypted_payload, nonce = encrypt_dict(address_data)

        address = UserAddress(
            user_id=user_id,
            label=address_data.get('label'),
            encrypted_payload=encrypted_payload,
            nonce=nonce,
            key_version=1,
            is_default_shipping=is_default_shipping,
            is_default_billing=is_default_billing,
        )
        session.add(address)
        session.commit()
        session.refresh(address)
        return address

    def update_address(
        self,
        user_id: uuid.UUID,
        address_id: uuid.UUID,
        address_data: Optional[Dict] = None,
        is_default_shipping: Optional[bool] = None,
        is_default_billing: Optional[bool] = None,
    ) -> Optional[UserAddress]:
        """Update user address"""
        session = self._get_session()

        address = session.query(UserAddress).filter(
            UserAddress.id == address_id,
            UserAddress.user_id == user_id
        ).first()

        if not address:
            return None

        if address_data is not None:
            encrypted_payload, nonce = encrypt_dict(address_data)
            address.encrypted_payload = encrypted_payload
            address.nonce = nonce

        if is_default_shipping is not None:
            if is_default_shipping:
                session.query(UserAddress).filter(
                    UserAddress.user_id == user_id,
                    UserAddress.is_default_shipping == True
                ).update({'is_default_shipping': False})
            address.is_default_shipping = is_default_shipping

        if is_default_billing is not None:
            if is_default_billing:
                session.query(UserAddress).filter(
                    UserAddress.user_id == user_id,
                    UserAddress.is_default_billing == True
                ).update({'is_default_billing': False})
            address.is_default_billing = is_default_billing

        address.updated_at = datetime.utcnow()
        session.commit()
        session.refresh(address)
        return address

    def delete_address(self, user_id: uuid.UUID, address_id: uuid.UUID) -> bool:
        """Delete user address"""
        session = self._get_session()

        address = session.query(UserAddress).filter(
            UserAddress.id == address_id,
            UserAddress.user_id == user_id
        ).first()

        if not address:
            return False

        session.delete(address)
        session.commit()
        return True

    # ========================================================================
    # Password reset tokens
    # ========================================================================

    def create_password_reset_token(self, user_id: uuid.UUID, token_hash: str,
                                     expires_in_seconds: int = 3600) -> PasswordResetToken:
        """Create a password reset token"""
        session = self._get_session()

        token = PasswordResetToken(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=datetime.utcnow() + timedelta(seconds=expires_in_seconds),
        )
        session.add(token)
        session.commit()
        return token

    def validate_password_reset_token(self, token_hash: str) -> Optional[PasswordResetToken]:
        """Validate and consume password reset token"""
        session = self._get_session()

        token = session.query(PasswordResetToken).filter(
            PasswordResetToken.token_hash == token_hash,
            PasswordResetToken.used_at.is_(None),
            PasswordResetToken.expires_at > datetime.utcnow()
        ).first()

        if not token:
            return None

        token.used_at = datetime.utcnow()
        session.commit()
        return token

    def update_password(self, user_id: uuid.UUID, new_password: str) -> bool:
        """Update user password and clear reset tokens"""
        session = self._get_session()

        credentials = session.query(UserCredentials).filter(
            UserCredentials.user_id == user_id
        ).first()

        if not credentials:
            return False

        credentials.password_hash = generate_password_hash(
            new_password, method='pbkdf2:sha256', salt_length=16
        )
        credentials.password_changed_at = datetime.utcnow()

        # Invalidate all unused reset tokens
        session.query(PasswordResetToken).filter(
            PasswordResetToken.user_id == user_id,
            PasswordResetToken.used_at.is_(None)
        ).update({'used_at': datetime.utcnow()})

        session.commit()
        return True

    def check_login_attempts(self, email: str) -> Tuple[int, Optional[datetime]]:
        """Check failed login attempts (placeholder - implement with Redis for production)"""
        return 0, None

    def increment_login_attempts(self, email: str) -> None:
        """Increment failed login attempts (placeholder)"""
        pass

    def reset_login_attempts(self, email: str) -> None:
        """Reset failed login attempts (placeholder)"""
        pass


# Singleton instance
_auth_service = None


def get_auth_service() -> AuthService:
    """Get or create singleton instance of AuthService."""
    global _auth_service
    if _auth_service is None:
        _auth_service = AuthService()
    return _auth_service