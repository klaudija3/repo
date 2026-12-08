"""Catalogue models: books, publishers, suppliers, categories"""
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


class Language(Base):
    """Supported languages"""
    __tablename__ = 'languages'

    code: Mapped[str] = mapped_column(String(10), primary_key=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)


class Publisher(Base):
    """Book publishers"""
    __tablename__ = 'publishers'

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False, unique=True)
    website: Mapped[Optional[str]] = mapped_column(String(2048), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relationships
    books: Mapped[List['Book']] = relationship(back_populates='publisher')

    def __repr__(self):
        return f"<Publisher(id={self.id}, name={self.name})>"


class Supplier(Base):
    """Book suppliers/distributors"""
    __tablename__ = 'suppliers'

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    website: Mapped[Optional[str]] = mapped_column(String(2048), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relationships
    books: Mapped[List['Book']] = relationship(back_populates='supplier')

    def __repr__(self):
        return f"<Supplier(id={self.id}, name={self.name})>"


class Category(Base):
    """Book categories/genres (hierarchical)"""
    __tablename__ = 'categories'

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    parent_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey('categories.id', ondelete='SET NULL'), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relationships
    parent: Mapped[Optional['Category']] = relationship(remote_side='Category.id', back_populates='children')
    children: Mapped[List['Category']] = relationship(back_populates='parent')
    books: Mapped[List['Book']] = relationship(back_populates='category')

    def __repr__(self):
        return f"<Category(id={self.id}, name={self.name})>"


class Book(Base):
    """Main book record"""
    __tablename__ = 'books'

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    isbn: Mapped[str] = mapped_column(String(13), nullable=False, unique=True)
    sku: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    author: Mapped[str] = mapped_column(String(300), nullable=False)
    edition: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    publisher_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey('publishers.id', ondelete='SET NULL'), nullable=True
    )
    supplier_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey('suppliers.id', ondelete='SET NULL'), nullable=True
    )
    category_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey('categories.id', ondelete='SET NULL'), nullable=True
    )

    publication_year: Mapped[Optional[int]] = mapped_column(
        SmallInteger, CheckConstraint('publication_year BETWEEN 1000 AND 2100'), nullable=True
    )
    pages: Mapped[Optional[int]] = mapped_column(Integer, CheckConstraint('pages > 0'), nullable=True)
    format: Mapped[Optional[str]] = mapped_column(
        String(30), CheckConstraint("format IN ('hardcover', 'paperback', 'ebook', 'audiobook', 'other')"), nullable=True
    )
    language_code: Mapped[Optional[str]] = mapped_column(
        String(10), ForeignKey('languages.code', ondelete='SET NULL'), nullable=True
    )

    price_cents: Mapped[int] = mapped_column(Integer, CheckConstraint('price_cents >= 0'), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default='EUR')
    stock_quantity: Mapped[int] = mapped_column(Integer, CheckConstraint('stock_quantity >= 0'), nullable=False, default=0)

    weight_grams: Mapped[Optional[int]] = mapped_column(Integer, CheckConstraint('weight_grams > 0'), nullable=True)
    dimensions: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    warranty_months: Mapped[Optional[int]] = mapped_column(
        SmallInteger, CheckConstraint('warranty_months >= 0'), nullable=True
    )
    warranty_description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    publisher: Mapped[Optional['Publisher']] = relationship(back_populates='books')
    supplier: Mapped[Optional['Supplier']] = relationship(back_populates='books')
    category: Mapped[Optional['Category']] = relationship(back_populates='books')
    translations: Mapped[List['BookTranslation']] = relationship(back_populates='book', cascade='all, delete-orphan')
    images: Mapped[List['BookImage']] = relationship(back_populates='book', cascade='all, delete-orphan')
    reviews: Mapped[List['Review']] = relationship(back_populates='book')
    cart_items: Mapped[List['CartItem']] = relationship(back_populates='book')
    order_items: Mapped[List['OrderItem']] = relationship(back_populates='book')
    specifications: Mapped[List['BookSpecification']] = relationship(
        back_populates='book', cascade='all, delete-orphan'
    )

    __table_args__ = (
        Index('idx_books_is_active', 'is_active', postgresql_where='is_active = TRUE'),
    )

    def __repr__(self):
        return f"<Book(id={self.id}, isbn={self.isbn}, title={self.title[:50]})>"


class BookTranslation(Base):
    """Book translations for multi-language support"""
    __tablename__ = 'book_translations'

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    book_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey('books.id', ondelete='CASCADE'), nullable=False
    )
    language_code: Mapped[str] = mapped_column(
        String(10), ForeignKey('languages.code', ondelete='RESTRICT'), nullable=False
    )
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    book: Mapped['Book'] = relationship(back_populates='translations')

    __table_args__ = (
        UniqueConstraint('book_id', 'language_code', name='uq_book_translation'),
        Index('idx_book_translations_book_id', 'book_id'),
    )


class BookImage(Base):
    """Book images (covers, additional images)"""
    __tablename__ = 'book_images'

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    book_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey('books.id', ondelete='CASCADE'), nullable=False
    )
    image_path: Mapped[str] = mapped_column(String(2048), nullable=False)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    is_primary: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relationships
    book: Mapped['Book'] = relationship(back_populates='images')
    translations: Mapped[List['BookImageTranslation']] = relationship(
        back_populates='image', cascade='all, delete-orphan'
    )

    __table_args__ = (
        Index('uq_book_primary_image', 'book_id', unique=True,
              postgresql_where='is_primary = TRUE'),
        Index('idx_book_images_book_order', 'book_id', 'display_order'),
    )


class BookImageTranslation(Base):
    """Book image alt text translations"""
    __tablename__ = 'book_image_translations'

    image_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey('book_images.id', ondelete='CASCADE'), primary_key=True
    )
    language_code: Mapped[str] = mapped_column(
        String(10), ForeignKey('languages.code', ondelete='RESTRICT'), primary_key=True
    )
    alt_text: Mapped[str] = mapped_column(String(500), nullable=False)

    # Relationships
    image: Mapped['BookImage'] = relationship(back_populates='translations')


class BookSpecification(Base):
    """Book technical specifications (language-independent key, localized label/value)."""
    __tablename__ = 'book_specifications'

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    book_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey('books.id', ondelete='CASCADE'),
        nullable=False,
    )
    spec_key: Mapped[str] = mapped_column(String(100), nullable=False)
    label: Mapped[str] = mapped_column(String(150), nullable=False)
    value: Mapped[str] = mapped_column(Text, nullable=False)
    unit: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # Relationships
    book: Mapped['Book'] = relationship(back_populates='specifications')

    __table_args__ = (
        UniqueConstraint('book_id', 'spec_key', name='uq_book_spec'),
        Index('idx_book_specifications_book_id', 'book_id'),
    )