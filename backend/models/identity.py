"""Identity and authentication models"""
import uuid
from datetime import datetime
from typing import Optional, List

from sqlalchemy import (
    String, DateTime, Boolean, ForeignKey, Index, Text, LargeBinary,
    SmallInteger, CheckConstraint, UniqueConstraint, func
)
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models import Base, TimestampMixin


class User(Base):
    """Main user account record"""
    __tablename__ = 'users'

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    email: Mapped[str] = mapped_column(String(320), nullable=False, unique=True)
    role: Mapped[str] = mapped_column(String(20), nullable=False, default='customer')
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    email_verified_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(),
        onupdate=func.now(), nullable=False
    )

    # Relationships
    credentials: Mapped[Optional['UserCredentials']] = relationship(
        back_populates='user', uselist=False, cascade='all, delete-orphan'
    )
    private_data: Mapped[Optional['UserPrivateData']] = relationship(
        back_populates='user', uselist=False, cascade='all, delete-orphan'
    )
    addresses: Mapped[List['UserAddress']] = relationship(
        back_populates='user', cascade='all, delete-orphan'
    )
    password_reset_tokens: Mapped[List['PasswordResetToken']] = relationship(
        back_populates='user', cascade='all, delete-orphan'
    )
    reviews: Mapped[List['Review']] = relationship(back_populates='user')
    cart: Mapped[Optional['Cart']] = relationship(back_populates='user', uselist=False)
    orders: Mapped[List['Order']] = relationship(back_populates='user')

    __table_args__ = (
        Index('uq_users_email_lower', func.lower('email'), unique=True),
    )

    def __repr__(self):
        return f"<User(id={self.id}, email={self.email}, role={self.role})>"


class UserCredentials(Base):
    """Password credentials - separate from main account"""
    __tablename__ = 'user_credentials'

    user_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey('users.id', ondelete='CASCADE'),
        primary_key=True
    )
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    password_changed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relationship
    user: Mapped['User'] = relationship(back_populates='credentials')


class UserPrivateData(Base):
    """Encrypted private profile data (name, phone, etc.)"""
    __tablename__ = 'user_private_data'

    user_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey('users.id', ondelete='CASCADE'),
        primary_key=True
    )
    encrypted_payload: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    nonce: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    key_version: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationship
    user: Mapped['User'] = relationship(back_populates='private_data')


class UserAddress(Base):
    """Encrypted saved addresses"""
    __tablename__ = 'user_addresses'

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey('users.id', ondelete='CASCADE'), nullable=False
    )
    label: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    encrypted_payload: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    nonce: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    key_version: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    is_default_shipping: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_default_billing: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationship
    user: Mapped['User'] = relationship(back_populates='addresses')

    __table_args__ = (
        Index('uq_user_default_shipping', 'user_id', unique=True,
              postgresql_where='is_default_shipping = TRUE'),
        Index('uq_user_default_billing', 'user_id', unique=True,
              postgresql_where='is_default_billing = TRUE'),
        Index('idx_user_addresses_user_id', 'user_id'),
    )


class PasswordResetToken(Base):
    """Password reset tokens (hashed, single-use)"""
    __tablename__ = 'password_reset_tokens'

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey('users.id', ondelete='CASCADE'), nullable=False
    )
    token_hash: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    used_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relationship
    user: Mapped['User'] = relationship(back_populates='password_reset_tokens')

    __table_args__ = (
        Index('idx_password_reset_tokens_user_expires', 'user_id', 'expires_at'),
    )