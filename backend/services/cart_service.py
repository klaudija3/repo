"""Cart service for managing shopping carts and cart items."""
import logging
import uuid
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session, joinedload

from models import Book, Cart, CartItem
from database import get_db_session

logger = logging.getLogger(__name__)


class CartService:
    """Service for managing shopping cart operations."""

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
    # Cart CRUD
    # ========================================================================

    def get_or_create_cart(self, user_id: uuid.UUID) -> Cart:
        """Get the user's cart, creating it if it doesn't exist."""
        session = self._get_session()
        cart = session.query(Cart).filter(Cart.user_id == user_id).first()
        if not cart:
            cart = Cart(user_id=user_id)
            session.add(cart)
            session.flush()
        return cart

    def get_cart(self, user_id: uuid.UUID) -> Optional[Dict[str, Any]]:
        """Get the user's cart with all items and book details."""
        session = self._get_session()
        cart = (
            session.query(Cart)
            .options(
                joinedload(Cart.items).joinedload(CartItem.book).joinedload(Book.translations),
                joinedload(Cart.items).joinedload(CartItem.book).joinedload(Book.images),
            )
            .filter(Cart.user_id == user_id)
            .first()
        )

        if not cart:
            return None

        return self._serialize_cart(cart)

    # ========================================================================
    # Cart Item Operations
    # ========================================================================

    def add_item(
        self,
        user_id: uuid.UUID,
        book_id: uuid.UUID,
        quantity: int = 1,
    ) -> CartItem:
        """Add a book to the user's cart, or update quantity if already present."""
        session = self._get_session()

        # Validate book exists and is active
        book = session.query(Book).filter(Book.id == book_id, Book.is_active == True).first()  # noqa: E712
        if not book:
            raise ValueError("Book not found or not available")

        # Validate stock
        if quantity > book.stock_quantity:
            raise ValueError(
                f"Requested quantity ({quantity}) exceeds available stock ({book.stock_quantity})"
            )

        # Get or create cart
        cart = self.get_or_create_cart(user_id)

        # Check if item already exists in cart
        existing_item = (
            session.query(CartItem)
            .filter(CartItem.cart_id == cart.id, CartItem.book_id == book_id)
            .first()
        )

        if existing_item:
            new_quantity = existing_item.quantity + quantity
            if new_quantity > book.stock_quantity:
                raise ValueError(
                    f"Total quantity ({new_quantity}) exceeds available stock ({book.stock_quantity})"
                )
            existing_item.quantity = new_quantity
            session.flush()
            session.refresh(existing_item)
            return existing_item
        else:
            item = CartItem(
                cart_id=cart.id,
                book_id=book_id,
                quantity=quantity,
            )
            session.add(item)
            session.flush()
            session.refresh(item)
            return item

    def update_item(
        self,
        user_id: uuid.UUID,
        item_id: uuid.UUID,
        quantity: int,
    ) -> Optional[CartItem]:
        """Update the quantity of a cart item."""
        session = self._get_session()

        cart = session.query(Cart).filter(Cart.user_id == user_id).first()
        if not cart:
            return None

        item = (
            session.query(CartItem)
            .filter(CartItem.id == item_id, CartItem.cart_id == cart.id)
            .first()
        )
        if not item:
            return None

        # Validate stock
        book = session.query(Book).filter(Book.id == item.book_id).first()
        if book and quantity > book.stock_quantity:
            raise ValueError(
                f"Requested quantity ({quantity}) exceeds available stock ({book.stock_quantity})"
            )

        if quantity <= 0:
            session.delete(item)
            session.flush()
            return None

        item.quantity = quantity
        session.flush()
        session.refresh(item)
        return item

    def remove_item(self, user_id: uuid.UUID, item_id: uuid.UUID) -> bool:
        """Remove a cart item."""
        session = self._get_session()

        cart = session.query(Cart).filter(Cart.user_id == user_id).first()
        if not cart:
            return False

        item = (
            session.query(CartItem)
            .filter(CartItem.id == item_id, CartItem.cart_id == cart.id)
            .first()
        )
        if not item:
            return False

        session.delete(item)
        session.commit()
        return True

    def clear_cart(self, user_id: uuid.UUID) -> bool:
        """Remove all items from the user's cart."""
        session = self._get_session()

        cart = session.query(Cart).filter(Cart.user_id == user_id).first()
        if not cart:
            return False

        session.query(CartItem).filter(CartItem.cart_id == cart.id).delete()
        session.commit()
        return True

    # ========================================================================
    # Serialization
    # ========================================================================

    def _serialize_cart(self, cart: Cart) -> Dict[str, Any]:
        """Serialize a cart with its items."""
        items_data = []
        subtotal_cents = 0
        item_count = 0

        for item in cart.items:
            book = item.book
            # Get translation for default language (or first available)
            translation = (
                book.translations[0] if book.translations else None
            )
            # Get primary image
            primary_image = next((img for img in book.images if img.is_primary), None)
            if not primary_image and book.images:
                primary_image = book.images[0]

            image_data = None
            if primary_image:
                image_data = {
                    'id': str(primary_image.id),
                    'image_path': primary_image.image_path,
                    'is_primary': primary_image.is_primary,
                }

            line_subtotal = book.price_cents * item.quantity
            subtotal_cents += line_subtotal
            item_count += item.quantity

            items_data.append({
                'id': str(item.id),
                'book_id': str(book.id),
                'isbn': book.isbn,
                'sku': book.sku,
                'title': translation.title if translation else book.title,
                'author': book.author,
                'price_cents': book.price_cents,
                'price': round(book.price_cents / 100, 2),
                'currency': book.currency,
                'quantity': item.quantity,
                'line_subtotal_cents': line_subtotal,
                'line_subtotal': round(line_subtotal / 100, 2),
                'stock_quantity': book.stock_quantity,
                'is_available': book.stock_quantity > 0,
                'image': image_data,
                'added_at': item.added_at.isoformat() if item.added_at else None,
            })

        return {
            'id': str(cart.id),
            'user_id': str(cart.user_id),
            'items': items_data,
            'item_count': item_count,
            'subtotal_cents': subtotal_cents,
            'subtotal': round(subtotal_cents / 100, 2),
            'currency': 'EUR',
            'created_at': cart.created_at.isoformat() if cart.created_at else None,
            'updated_at': cart.updated_at.isoformat() if cart.updated_at else None,
        }


# Singleton instance
_cart_service = None


def get_cart_service() -> CartService:
    """Get or create singleton instance of CartService."""
    global _cart_service
    if _cart_service is None:
        _cart_service = CartService()
    return _cart_service
