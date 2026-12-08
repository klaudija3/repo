"""Commerce models: reviews, carts, orders"""
import uuid
from datetime import datetime
from typing import Optional, List

from sqlalchemy import (
    String, Text, DateTime, Boolean, ForeignKey, Integer, SmallInteger,
    CheckConstraint, UniqueConstraint, Index, LargeBinary, Numeric, func
)
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models import Base


class Review(Base):
    """User reviews for books"""
    __tablename__ = 'reviews'

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey('users.id', ondelete='CASCADE'), nullable=False
    )
    book_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey('books.id', ondelete='CASCADE'), nullable=False
    )
    rating: Mapped[int] = mapped_column(
        SmallInteger, CheckConstraint('rating BETWEEN 1 AND 5'), nullable=False
    )
    title: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    comment: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    user: Mapped['User'] = relationship(back_populates='reviews')
    book: Mapped['Book'] = relationship(back_populates='reviews')

    __table_args__ = (
        UniqueConstraint('user_id', 'book_id', name='uq_user_book_review'),
        Index('idx_reviews_book_id', 'book_id'),
    )


class Cart(Base):
    """Shopping cart for registered users"""
    __tablename__ = 'carts'

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey('users.id', ondelete='CASCADE'),
        nullable=False, unique=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    user: Mapped['User'] = relationship(back_populates='cart')
    items: Mapped[List['CartItem']] = relationship(back_populates='cart', cascade='all, delete-orphan')


class CartItem(Base):
    """Items in a shopping cart"""
    __tablename__ = 'cart_items'

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    cart_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey('carts.id', ondelete='CASCADE'), nullable=False
    )
    book_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey('books.id', ondelete='CASCADE'), nullable=False
    )
    quantity: Mapped[int] = mapped_column(Integer, CheckConstraint('quantity > 0'), nullable=False)
    added_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relationships
    cart: Mapped['Cart'] = relationship(back_populates='items')
    book: Mapped['Book'] = relationship(back_populates='cart_items')

    __table_args__ = (
        UniqueConstraint('cart_id', 'book_id', name='uq_cart_book'),
        Index('idx_cart_items_cart_id', 'cart_id'),
    )


class Order(Base):
    """Customer orders"""
    __tablename__ = 'orders'

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    order_number: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey('users.id', ondelete='SET NULL'), nullable=True
    )
    status: Mapped[str] = mapped_column(
        String(30), nullable=False, default='pending',
        # CheckConstraint in DB will validate status values
    )
    delivery_method: Mapped[str] = mapped_column(String(50), nullable=False)
    payment_method: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default='EUR')

    subtotal_cents: Mapped[int] = mapped_column(Integer, CheckConstraint('subtotal_cents >= 0'), nullable=False)
    tax_cents: Mapped[int] = mapped_column(Integer, CheckConstraint('tax_cents >= 0'), nullable=False)
    shipping_cents: Mapped[int] = mapped_column(Integer, CheckConstraint('shipping_cents >= 0'), nullable=False)
    total_cents: Mapped[int] = mapped_column(Integer, CheckConstraint('total_cents >= 0'), nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    user: Mapped[Optional['User']] = relationship(back_populates='orders')
    items: Mapped[List['OrderItem']] = relationship(back_populates='order', cascade='all, delete-orphan')
    contact_data: Mapped[Optional['OrderContactData']] = relationship(
        back_populates='order', uselist=False, cascade='all, delete-orphan'
    )
    addresses: Mapped[List['OrderAddress']] = relationship(
        back_populates='order', cascade='all, delete-orphan'
    )

    __table_args__ = (
        Index('idx_orders_user_created', 'user_id', 'created_at'),
        # CHECK (total_cents = subtotal_cents + tax_cents + shipping_cents) in DB
    )


class OrderItem(Base):
    """Order line items with price snapshots"""
    __tablename__ = 'order_items'

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    order_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey('orders.id', ondelete='CASCADE'), nullable=False
    )
    book_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey('books.id', ondelete='SET NULL'), nullable=True
    )

    # Snapshots at purchase time
    isbn_snapshot: Mapped[str] = mapped_column(String(13), nullable=False)
    title_snapshot: Mapped[str] = mapped_column(String(500), nullable=False)
    author_snapshot: Mapped[str] = mapped_column(String(300), nullable=False)

    quantity: Mapped[int] = mapped_column(Integer, CheckConstraint('quantity > 0'), nullable=False)
    unit_price_cents: Mapped[int] = mapped_column(Integer, CheckConstraint('unit_price_cents >= 0'), nullable=False)
    tax_rate_bps: Mapped[int] = mapped_column(Integer, CheckConstraint('tax_rate_bps BETWEEN 0 AND 10000'), nullable=False)
    line_subtotal_cents: Mapped[int] = mapped_column(Integer, CheckConstraint('line_subtotal_cents >= 0'), nullable=False)
    line_tax_cents: Mapped[int] = mapped_column(Integer, CheckConstraint('line_tax_cents >= 0'), nullable=False)
    line_total_cents: Mapped[int] = mapped_column(Integer, CheckConstraint('line_total_cents >= 0'), nullable=False)

    # Relationships
    order: Mapped['Order'] = relationship(back_populates='items')
    book: Mapped[Optional['Book']] = relationship(back_populates='order_items')

    __table_args__ = (
        Index('idx_order_items_order_id', 'order_id'),
    )


class OrderContactData(Base):
    """Encrypted order contact snapshot"""
    __tablename__ = 'order_contact_data'

    order_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey('orders.id', ondelete='CASCADE'),
        primary_key=True
    )
    encrypted_payload: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    nonce: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    key_version: Mapped[int] = mapped_column(SmallInteger, nullable=False)

    # Relationship
    order: Mapped['Order'] = relationship(back_populates='contact_data')


class OrderAddress(Base):
    """Encrypted order address snapshots (shipping/billing)"""
    __tablename__ = 'order_addresses'

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    order_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey('orders.id', ondelete='CASCADE'), nullable=False
    )
    address_type: Mapped[str] = mapped_column(
        String(20), CheckConstraint("address_type IN ('shipping', 'billing')"), nullable=False
    )
    encrypted_payload: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    nonce: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    key_version: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relationship
    order: Mapped['Order'] = relationship(back_populates='addresses')

    __table_args__ = (
        UniqueConstraint('order_id', 'address_type', name='uq_order_address_type'),
    )