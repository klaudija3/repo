"""Store models: locations, hours, notices, images"""
import uuid
from datetime import datetime
from typing import Optional, List

from sqlalchemy import (
    String, Text, DateTime, Boolean, ForeignKey, Integer, SmallInteger,
    CheckConstraint, UniqueConstraint, Index, LargeBinary, Numeric, Time, func
)
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models import Base


class Store(Base):
    """Physical store locations"""
    __tablename__ = 'stores'

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    code: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    phone: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)
    latitude: Mapped[float] = mapped_column(
        Numeric(9, 6), CheckConstraint('latitude BETWEEN -90 AND 90'), nullable=False
    )
    longitude: Mapped[float] = mapped_column(
        Numeric(9, 6), CheckConstraint('longitude BETWEEN -180 AND 180'), nullable=False
    )
    timezone: Mapped[str] = mapped_column(String(64), nullable=False, default='Europe/Ljubljana')
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relationships
    translations: Mapped[List['StoreTranslation']] = relationship(
        back_populates='store', cascade='all, delete-orphan'
    )
    opening_hours: Mapped[List['StoreOpeningHours']] = relationship(
        back_populates='store', cascade='all, delete-orphan'
    )
    notices: Mapped[List['StoreNotice']] = relationship(
        back_populates='store', cascade='all, delete-orphan'
    )
    images: Mapped[List['StoreImage']] = relationship(
        back_populates='store', cascade='all, delete-orphan'
    )


class StoreTranslation(Base):
    """Store translations"""
    __tablename__ = 'store_translations'

    store_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey('stores.id', ondelete='CASCADE'),
        primary_key=True
    )
    language_code: Mapped[str] = mapped_column(
        String(10), ForeignKey('languages.code', ondelete='RESTRICT'),
        primary_key=True
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    address: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationship
    store: Mapped['Store'] = relationship(back_populates='translations')


class StoreOpeningHours(Base):
    """Weekly store opening hours"""
    __tablename__ = 'store_opening_hours'

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    store_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey('stores.id', ondelete='CASCADE'), nullable=False
    )
    weekday: Mapped[int] = mapped_column(
        SmallInteger, CheckConstraint('weekday BETWEEN 0 AND 6'), nullable=False
    )
    opens_at: Mapped[datetime] = mapped_column(Time, nullable=False)
    closes_at: Mapped[datetime] = mapped_column(Time, nullable=False)
    display_order: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=0)

    # Relationship
    store: Mapped['Store'] = relationship(back_populates='opening_hours')

    __table_args__ = (
        CheckConstraint('closes_at > opens_at'),
        Index('idx_store_opening_hours_store_weekday', 'store_id', 'weekday'),
    )


class StoreNotice(Base):
    """Store notices/announcements"""
    __tablename__ = 'store_notices'

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    store_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey('stores.id', ondelete='CASCADE'), nullable=False
    )
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ends_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relationships
    store: Mapped['Store'] = relationship(back_populates='notices')
    translations: Mapped[List['StoreNoticeTranslation']] = relationship(
        back_populates='notice', cascade='all, delete-orphan'
    )

    __table_args__ = (
        CheckConstraint('ends_at IS NULL OR ends_at > starts_at'),
        Index('idx_store_notices_store_active', 'store_id', 'is_active', 'starts_at', 'ends_at'),
    )


class StoreNoticeTranslation(Base):
    """Store notice translations"""
    __tablename__ = 'store_notice_translations'

    notice_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey('store_notices.id', ondelete='CASCADE'),
        primary_key=True
    )
    language_code: Mapped[str] = mapped_column(
        String(10), ForeignKey('languages.code', ondelete='RESTRICT'),
        primary_key=True
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)

    # Relationship
    notice: Mapped['StoreNotice'] = relationship(back_populates='translations')


class StoreImage(Base):
    """Store images"""
    __tablename__ = 'store_images'

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    store_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey('stores.id', ondelete='CASCADE'), nullable=False
    )
    image_path: Mapped[str] = mapped_column(String(2048), nullable=False)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    is_primary: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relationships
    store: Mapped['Store'] = relationship(back_populates='images')
    translations: Mapped[List['StoreImageTranslation']] = relationship(
        back_populates='image', cascade='all, delete-orphan'
    )

    __table_args__ = (
        Index('uq_store_primary_image', 'store_id', unique=True,
              postgresql_where='is_primary = TRUE'),
        Index('idx_store_images_store_order', 'store_id', 'display_order'),
    )


class StoreImageTranslation(Base):
    """Store image alt text translations"""
    __tablename__ = 'store_image_translations'

    image_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey('store_images.id', ondelete='CASCADE'),
        primary_key=True
    )
    language_code: Mapped[str] = mapped_column(
        String(10), ForeignKey('languages.code', ondelete='RESTRICT'),
        primary_key=True
    )
    alt_text: Mapped[str] = mapped_column(String(500), nullable=False)

    # Relationship
    image: Mapped['StoreImage'] = relationship(back_populates='translations')