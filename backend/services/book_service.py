"""Book catalogue service"""
import logging
import uuid
from typing import List, Optional, Dict, Any
from datetime import datetime
from sqlalchemy import select, func, or_, and_, desc
from sqlalchemy.orm import Session, joinedload

from models import (
    Book, BookTranslation, BookImage, BookImageTranslation,
    Publisher, Supplier, Category, Language,
    Review
)
from database import get_db_session

logger = logging.getLogger(__name__)


class BookService:
    """Service for managing book catalogue operations"""

    def __init__(self, session: Optional[Session] = None):
        self._session = session
        self._owns_session = session is None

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
    # Book CRUD
    # ========================================================================

    def get_book(self, book_id: uuid.UUID, language_code: str = 'en') -> Optional[Dict]:
        """Get book by ID with translations and images"""
        session = self._get_session()
        book = session.query(Book).options(
            joinedload(Book.translations),
            joinedload(Book.images).joinedload(BookImage.translations),
            joinedload(Book.specifications),
            joinedload(Book.publisher),
            joinedload(Book.supplier),
            joinedload(Book.category),
        ).filter(Book.id == book_id).first()

        if not book:
            return None

        return self._serialize_book(book, language_code)

    def get_book_by_isbn(self, isbn: str, language_code: str = 'en') -> Optional[Dict]:
        """Get book by ISBN"""
        session = self._get_session()
        book = session.query(Book).options(
            joinedload(Book.translations),
            joinedload(Book.images).joinedload(BookImage.translations),
            joinedload(Book.specifications),
            joinedload(Book.publisher),
            joinedload(Book.supplier),
            joinedload(Book.category),
        ).filter(Book.isbn == isbn).first()

        if not book:
            return None

        return self._serialize_book(book, language_code)

    def get_book_by_sku(self, sku: str, language_code: str = 'en') -> Optional[Dict]:
        """Get book by SKU"""
        session = self._get_session()
        book = session.query(Book).options(
            joinedload(Book.translations),
            joinedload(Book.images).joinedload(BookImage.translations),
            joinedload(Book.specifications),
            joinedload(Book.publisher),
            joinedload(Book.supplier),
            joinedload(Book.category),
        ).filter(Book.sku == sku).first()

        if not book:
            return None

        return self._serialize_book(book, language_code)

    def list_books(
        self,
        page: int = 1,
        page_size: int = 20,
        language_code: str = 'en',
        category_id: Optional[uuid.UUID] = None,
        publisher_id: Optional[uuid.UUID] = None,
        supplier_id: Optional[uuid.UUID] = None,
        format: Optional[str] = None,
        is_active: Optional[bool] = True,
        search: Optional[str] = None,
        min_price: Optional[int] = None,
        max_price: Optional[int] = None,
        availability: Optional[str] = None,
        sort_by: str = 'created_at',
        sort_order: str = 'desc',
    ) -> Dict[str, Any]:
        """List books with filtering, sorting, and pagination"""
        session = self._get_session()

        query = session.query(Book).options(
            joinedload(Book.translations),
            joinedload(Book.images).joinedload(BookImage.translations),
            joinedload(Book.specifications),
            joinedload(Book.publisher),
            joinedload(Book.category),
        )

        # Filters
        if is_active is not None:
            query = query.filter(Book.is_active == is_active)

        if category_id:
            query = query.filter(Book.category_id == category_id)

        if publisher_id:
            query = query.filter(Book.publisher_id == publisher_id)

        if supplier_id:
            query = query.filter(Book.supplier_id == supplier_id)

        if format:
            query = query.filter(Book.format == format)

        if min_price is not None:
            query = query.filter(Book.price_cents >= min_price)

        if max_price is not None:
            query = query.filter(Book.price_cents <= max_price)

        # Availability filter
        if availability:
            if availability == 'in_stock':
                query = query.filter(Book.stock_quantity > 0)
            elif availability == 'out_of_stock':
                query = query.filter(Book.stock_quantity == 0)
            # 'all' or invalid values - no additional filter

        if search:
            search_term = f"%{search}%"
            query = query.filter(
                or_(
                    Book.title.ilike(search_term),
                    Book.author.ilike(search_term),
                    Book.isbn.ilike(search_term),
                    Book.translations.any(or_(
                        BookTranslation.title.ilike(search_term),
                        BookTranslation.description.ilike(search_term),
                    )),
                )
            )

        # Sorting
        sort_column = getattr(Book, sort_by, Book.created_at)
        if sort_by == 'title':
            translated_title = (
                select(BookTranslation.title)
                .where(
                    BookTranslation.book_id == Book.id,
                    BookTranslation.language_code == language_code,
                )
                .correlate(Book)
                .scalar_subquery()
            )
            sort_column = func.coalesce(translated_title, Book.title)
        if sort_order == 'desc':
            query = query.order_by(desc(sort_column), Book.id)
        else:
            query = query.order_by(sort_column, Book.id)

        # Pagination
        total = query.count()
        books = query.offset((page - 1) * page_size).limit(page_size).all()

        return {
            'books': [self._serialize_book(b, language_code) for b in books],
            'pagination': {
                'page': page,
                'page_size': page_size,
                'total': total,
                'pages': (total + page_size - 1) // page_size,
            }
        }

    def create_book(self, data: Dict[str, Any]) -> Book:
        """Create a new book"""
        session = self._get_session()

        book = Book(
            isbn=data['isbn'],
            sku=data['sku'],
            title=data['title'],
            author=data['author'],
            edition=data.get('edition'),
            publisher_id=data.get('publisher_id'),
            supplier_id=data.get('supplier_id'),
            category_id=data.get('category_id'),
            publication_year=data.get('publication_year'),
            pages=data.get('pages'),
            format=data.get('format'),
            language_code=data.get('language_code', 'en'),
            price_cents=data['price_cents'],
            currency=data.get('currency', 'EUR'),
            stock_quantity=data.get('stock_quantity', 0),
            weight_grams=data.get('weight_grams'),
            dimensions=data.get('dimensions'),
            description=data.get('description'),
            is_active=data.get('is_active', True),
        )
        session.add(book)
        session.flush()

        # Add translations if provided
        if 'translations' in data:
            for trans in data['translations']:
                translation = BookTranslation(
                    book_id=book.id,
                    language_code=trans['language_code'],
                    title=trans['title'],
                    description=trans.get('description'),
                )
                session.add(translation)

        # Add images if provided
        if 'images' in data:
            for i, img in enumerate(data['images']):
                image = BookImage(
                    book_id=book.id,
                    image_path=img['image_path'],
                    display_order=img.get('display_order', i),
                    is_primary=img.get('is_primary', i == 0),
                )
                session.add(image)
                session.flush()

                if 'translations' in img:
                    for trans in img['translations']:
                        img_trans = BookImageTranslation(
                            image_id=image.id,
                            language_code=trans['language_code'],
                            alt_text=trans['alt_text'],
                        )
                        session.add(img_trans)

        session.commit()
        session.refresh(book)
        return book

    def update_book(self, book_id: uuid.UUID, data: Dict[str, Any]) -> Optional[Book]:
        """Update book"""
        session = self._get_session()
        book = session.query(Book).filter(Book.id == book_id).first()

        if not book:
            return None

        # Update fields
        for key, value in data.items():
            if hasattr(book, key) and key not in ('id', 'created_at', 'translations', 'images'):
                setattr(book, key, value)

        book.updated_at = datetime.utcnow()
        session.commit()
        session.refresh(book)
        return book

    def delete_book(self, book_id: uuid.UUID) -> bool:
        """Soft delete book (set is_active=False)"""
        session = self._get_session()
        book = session.query(Book).filter(Book.id == book_id).first()

        if not book:
            return False

        book.is_active = False
        book.updated_at = datetime.utcnow()
        session.commit()
        return True

    # ========================================================================
    # Categories
    # ========================================================================

    def list_categories(self) -> List[Dict]:
        """List all categories with hierarchy"""
        session = self._get_session()
        categories = session.query(Category).order_by(Category.name).all()
        return [self._serialize_category(c) for c in categories]

    def get_category(self, category_id: uuid.UUID) -> Optional[Category]:
        session = self._get_session()
        return session.query(Category).filter(Category.id == category_id).first()

    def create_category(self, name: str, parent_id: Optional[uuid.UUID] = None) -> Category:
        session = self._get_session()
        category = Category(name=name, parent_id=parent_id)
        session.add(category)
        session.commit()
        session.refresh(category)
        return category

    # ========================================================================
    # Publishers
    # ========================================================================

    def list_publishers(self) -> List[Dict]:
        session = self._get_session()
        publishers = session.query(Publisher).order_by(Publisher.name).all()
        return [{'id': str(p.id), 'name': p.name, 'website': p.website} for p in publishers]

    def get_publisher(self, publisher_id: uuid.UUID) -> Optional[Publisher]:
        session = self._get_session()
        return session.query(Publisher).filter(Publisher.id == publisher_id).first()

    def create_publisher(self, name: str, website: Optional[str] = None) -> Publisher:
        session = self._get_session()
        publisher = Publisher(name=name, website=website)
        session.add(publisher)
        session.commit()
        session.refresh(publisher)
        return publisher

    # ========================================================================
    # Suppliers
    # ========================================================================

    def list_suppliers(self) -> List[Dict]:
        session = self._get_session()
        suppliers = session.query(Supplier).order_by(Supplier.name).all()
        return [{'id': str(s.id), 'name': s.name, 'website': s.website} for s in suppliers]

    def get_supplier(self, supplier_id: uuid.UUID) -> Optional[Supplier]:
        session = self._get_session()
        return session.query(Supplier).filter(Supplier.id == supplier_id).first()

    def create_supplier(self, name: str, website: Optional[str] = None) -> Supplier:
        session = self._get_session()
        supplier = Supplier(name=name, website=website)
        session.add(supplier)
        session.commit()
        session.refresh(supplier)
        return supplier

    # ========================================================================
    # Reviews
    # ========================================================================

    def get_reviews(self, book_id: uuid.UUID, page: int = 1, page_size: int = 20) -> Dict:
        """Get reviews for a book"""
        session = self._get_session()
        query = session.query(Review).filter(Review.book_id == book_id).order_by(desc(Review.created_at))
        total = query.count()
        reviews = query.offset((page - 1) * page_size).limit(page_size).all()

        return {
            'reviews': [
                {
                    'id': str(r.id),
                    'user_id': str(r.user_id),
                    'rating': r.rating,
                    'title': r.title,
                    'comment': r.comment,
                    'created_at': r.created_at.isoformat() if r.created_at else None,
                }
                for r in reviews
            ],
            'pagination': {
                'page': page,
                'page_size': page_size,
                'total': total,
                'pages': (total + page_size - 1) // page_size,
            }
        }

    def get_user_review(self, user_id: uuid.UUID, book_id: uuid.UUID) -> Optional[Review]:
        """Check if user has reviewed a book"""
        session = self._get_session()
        return session.query(Review).filter(
            Review.user_id == user_id, Review.book_id == book_id
        ).first()

    def create_review(self, user_id: uuid.UUID, book_id: uuid.UUID, rating: int,
                      title: Optional[str] = None, comment: Optional[str] = None) -> Review:
        session = self._get_session()

        # Check if already reviewed
        existing = self.get_user_review(user_id, book_id)
        if existing:
            raise ValueError("User has already reviewed this book")

        review = Review(
            user_id=user_id,
            book_id=book_id,
            rating=rating,
            title=title,
            comment=comment,
        )
        session.add(review)
        session.commit()
        session.refresh(review)
        return review

    def update_review(self, review_id: uuid.UUID, user_id: uuid.UUID,
                      rating: Optional[int] = None, title: Optional[str] = None,
                      comment: Optional[str] = None) -> Optional[Review]:
        session = self._get_session()
        review = session.query(Review).filter(
            Review.id == review_id, Review.user_id == user_id
        ).first()

        if not review:
            return None

        if rating is not None:
            review.rating = rating
        if title is not None:
            review.title = title
        if comment is not None:
            review.comment = comment

        review.updated_at = datetime.utcnow()
        session.commit()
        session.refresh(review)
        return review

    def delete_review(self, review_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        session = self._get_session()
        review = session.query(Review).filter(
            Review.id == review_id, Review.user_id == user_id
        ).first()

        if not review:
            return False

        session.delete(review)
        session.commit()
        return True

    # ========================================================================
    # Serialization helpers
    # ========================================================================

    def _serialize_book(self, book: Book, language_code: str = 'en') -> Dict:
        # Get translation for requested language
        translation = next(
            (t for t in book.translations if t.language_code == language_code),
            None
        )

        # Get primary image
        primary_image = next((img for img in book.images if img.is_primary), None)
        if not primary_image and book.images:
            primary_image = book.images[0]

        image_data = None
        if primary_image:
            img_trans = next(
                (t for t in primary_image.translations if t.language_code == language_code),
                None
            )
            image_data = {
                'id': str(primary_image.id),
                'image_path': primary_image.image_path,
                'is_primary': primary_image.is_primary,
                'alt_text': img_trans.alt_text if img_trans else None,
            }

        # Base book data
        data = {
            'id': str(book.id),
            'isbn': book.isbn,
            'sku': book.sku,
            'title': translation.title if translation else book.title,
            'author': book.author,
            'edition': book.edition,
            'description': translation.description if translation else book.description,
            'publication_year': book.publication_year,
            'pages': book.pages,
            'format': book.format,
            'language_code': book.language_code,
            'price_cents': book.price_cents,
            'price': round(book.price_cents / 100, 2),
            'currency': book.currency,
            'stock_quantity': book.stock_quantity,
            'is_available': book.stock_quantity > 0,
            'weight_grams': book.weight_grams,
            'dimensions': book.dimensions,
            'warranty_months': book.warranty_months,
            'warranty_description': book.warranty_description,
            'is_active': book.is_active,
            'created_at': book.created_at.isoformat() if book.created_at else None,
            'updated_at': book.updated_at.isoformat() if book.updated_at else None,
            'image': image_data,
        }

        # Gallery images (all images ordered by display_order)
        gallery_images = []
        for img in sorted(book.images, key=lambda i: i.display_order):
            img_trans = next(
                (t for t in img.translations if t.language_code == language_code),
                None
            )
            gallery_images.append({
                'id': str(img.id),
                'image_path': img.image_path,
                'is_primary': img.is_primary,
                'alt_text': img_trans.alt_text if img_trans else None,
            })
        data['images'] = gallery_images

        # Warranty object
        if book.warranty_months:
            data['warranty'] = {
                'months': book.warranty_months,
                'description': book.warranty_description,
            }

        # Specifications (sorted by display_order)
        specifications = []
        for spec in sorted(book.specifications, key=lambda s: s.display_order):
            specifications.append({
                'spec_key': spec.spec_key,
                'label': spec.label,
                'value': spec.value,
                'unit': spec.unit,
                'display_order': spec.display_order,
            })
        data['specifications'] = specifications

        # Add related objects
        if book.publisher:
            data['publisher'] = {'id': str(book.publisher.id), 'name': book.publisher.name}
        if book.supplier:
            data['supplier'] = {'id': str(book.supplier.id), 'name': book.supplier.name}
        if book.category:
            data['category'] = {'id': str(book.category.id), 'name': book.category.name}

        # Add all translations
        data['translations'] = {
            t.language_code: {'title': t.title, 'description': t.description}
            for t in book.translations
        }

        return data

    def _serialize_category(self, category: Category) -> Dict:
        return {
            'id': str(category.id),
            'name': category.name,
            'parent_id': str(category.parent_id) if category.parent_id else None,
            'children': [self._serialize_category(c) for c in category.children] if category.children else [],
        }


# Singleton instance
_book_service = None


def get_book_service() -> BookService:
    """Get or create singleton instance of BookService."""
    global _book_service
    if _book_service is None:
        _book_service = BookService()
    return _book_service
