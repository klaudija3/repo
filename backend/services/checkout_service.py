"""Checkout service for quote calculation and order submission."""
import logging
import uuid
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from typing import List, Optional, Dict, Any, Tuple
from sqlalchemy.orm import Session, joinedload

from models import (
    Book, Cart, CartItem, Order, OrderItem,
    OrderContactData, OrderAddress, User,
)
from database import get_db_session
from services.encryption import encrypt_dict

logger = logging.getLogger(__name__)

# Default VAT rate: 22%
DEFAULT_VAT_RATE = Decimal('0.22')


class CheckoutService:
    """Service for checkout quote calculation and order submission."""

    def __init__(
        self,
        session: Optional[Session] = None,
        vat_rate: Optional[Decimal] = None,
    ):
        self._session = session
        self._owns_session = session is None
        self.vat_rate = vat_rate or DEFAULT_VAT_RATE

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
    # Quote Calculation
    # ========================================================================

    def calculate_quote(
        self,
        cart_items: List[CartItem],
        delivery_method: str,
        shipping_address: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Calculate quote from cart items with server-side pricing.

        Never trusts client-provided prices. Re-reads authoritative prices
        from the database.
        """
        session = self._get_session()

        subtotal_cents = 0
        items_detail = []

        for cart_item in cart_items:
            # Re-read book from DB for authoritative price and stock
            book = session.query(Book).filter(Book.id == cart_item.book_id).first()
            if not book:
                raise ValueError(f"Book {cart_item.book_id} not found")

            if not book.is_active:
                raise ValueError(f"Book '{book.title}' is no longer available")

            if book.stock_quantity < cart_item.quantity:
                raise ValueError(
                    f"Insufficient stock for '{book.title}': "
                    f"requested {cart_item.quantity}, available {book.stock_quantity}"
                )

            line_subtotal = book.price_cents * cart_item.quantity
            subtotal_cents += line_subtotal

            items_detail.append({
                'book_id': str(book.id),
                'sku': book.sku,
                'title': book.title,
                'author': book.author,
                'quantity': cart_item.quantity,
                'unit_price_cents': book.price_cents,
                'line_subtotal_cents': line_subtotal,
            })

        # Calculate tax (VAT)
        tax_cents = int((Decimal(subtotal_cents) * self.vat_rate).quantize(
            Decimal('1'), rounding=ROUND_HALF_UP
        ))

        # Shipping cost based on delivery method
        shipping_cents = self._get_shipping_cost(delivery_method)

        total_cents = subtotal_cents + tax_cents + shipping_cents

        return {
            'subtotal_cents': subtotal_cents,
            'tax_cents': tax_cents,
            'shipping_cents': shipping_cents,
            'total_cents': total_cents,
            'currency': 'EUR',
            'delivery_method': delivery_method,
            'vat_rate': float(self.vat_rate),
            'items': items_detail,
        }

    def _get_shipping_cost(self, delivery_method: str) -> int:
        """Get shipping cost in cents for a delivery method."""
        shipping_rates = {
            'standard': 599,      # €5.99
            'express': 1299,      # €12.99
            'pickup': 0,          # Free pickup
        }
        return shipping_rates.get(delivery_method, 599)

    # ========================================================================
    # Order Submission
    # ========================================================================

    def create_order(
        self,
        user_id: Optional[uuid.UUID],
        cart_items: List[CartItem],
        quote: Dict[str, Any],
        contact_data: Dict[str, Any],
        addresses: Dict[str, Dict[str, Any]],
        delivery_method: str,
        payment_method: Optional[str] = None,
    ) -> Order:
        """Create an order atomically with all snapshots.

        Creates order, order items, encrypted contact data, and encrypted
        address snapshots in a single transaction. Decrements stock.
        Rolls back everything on any failure.
        """
        session = self._get_session()

        try:
            # Generate order number
            order_number = self._generate_order_number()

            # Create order
            order = Order(
                order_number=order_number,
                user_id=user_id,
                status='pending',
                delivery_method=delivery_method,
                payment_method=payment_method,
                currency=quote.get('currency', 'EUR'),
                subtotal_cents=quote['subtotal_cents'],
                tax_cents=quote['tax_cents'],
                shipping_cents=quote['shipping_cents'],
                total_cents=quote['total_cents'],
            )
            session.add(order)
            session.flush()

            # Create order items with snapshots and decrement stock
            for item_detail in quote['items']:
                book = session.query(Book).filter(
                    Book.id == uuid.UUID(item_detail['book_id'])
                ).first()

                # Decrement stock
                book.stock_quantity -= item_detail['quantity']

                # Calculate line tax
                line_tax_cents = int(
                    (Decimal(item_detail['line_subtotal_cents']) * self.vat_rate).quantize(
                        Decimal('1'), rounding=ROUND_HALF_UP
                    )
                )
                line_total_cents = item_detail['line_subtotal_cents'] + line_tax_cents

                order_item = OrderItem(
                    order_id=order.id,
                    book_id=book.id,
                    isbn_snapshot=book.isbn,
                    title_snapshot=item_detail['title'],
                    author_snapshot=item_detail['author'],
                    quantity=item_detail['quantity'],
                    unit_price_cents=item_detail['unit_price_cents'],
                    tax_rate_bps=int(self.vat_rate * 10000),
                    line_subtotal_cents=item_detail['line_subtotal_cents'],
                    line_tax_cents=line_tax_cents,
                    line_total_cents=line_total_cents,
                )
                session.add(order_item)

            # Create encrypted contact data snapshot
            contact_encrypted, contact_nonce = encrypt_dict(contact_data)
            contact = OrderContactData(
                order_id=order.id,
                encrypted_payload=contact_encrypted,
                nonce=contact_nonce,
                key_version=1,
            )
            session.add(contact)

            # Create encrypted address snapshots
            for address_type, address_data in addresses.items():
                addr_encrypted, addr_nonce = encrypt_dict(address_data)
                addr = OrderAddress(
                    order_id=order.id,
                    address_type=address_type,
                    encrypted_payload=addr_encrypted,
                    nonce=addr_nonce,
                    key_version=1,
                )
                session.add(addr)

            # Clear the cart after successful order creation
            if user_id:
                cart = session.query(Cart).filter(Cart.user_id == user_id).first()
                if cart:
                    session.query(CartItem).filter(
                        CartItem.cart_id == cart.id
                    ).delete()

            session.commit()
            session.refresh(order)

            logger.info(f"Order created: {order_number} (user_id={user_id})")
            return order

        except Exception:
            session.rollback()
            raise

    # ========================================================================
    # Helpers
    # ========================================================================

    def _generate_order_number(self) -> str:
        """Generate a unique order number."""
        now = datetime.now(timezone.utc)
        random_part = uuid.uuid4().hex[:8].upper()
        return f"WS-{now.strftime('%Y%m%d')}-{random_part}"

    def serialize_order(self, order: Order) -> Dict[str, Any]:
        """Serialize an order with its items, contact data, and addresses."""
        items_data = []
        for item in order.items:
            items_data.append({
                'id': str(item.id),
                'book_id': str(item.book_id) if item.book_id else None,
                'isbn_snapshot': item.isbn_snapshot,
                'title_snapshot': item.title_snapshot,
                'author_snapshot': item.author_snapshot,
                'quantity': item.quantity,
                'unit_price_cents': item.unit_price_cents,
                'unit_price': round(item.unit_price_cents / 100, 2),
                'tax_rate_bps': item.tax_rate_bps,
                'line_subtotal_cents': item.line_subtotal_cents,
                'line_tax_cents': item.line_tax_cents,
                'line_total_cents': item.line_total_cents,
            })

        addresses_data = {}
        for addr in order.addresses:
            addresses_data[addr.address_type] = {
                'id': str(addr.id),
                'address_type': addr.address_type,
                'created_at': addr.created_at.isoformat() if addr.created_at else None,
                # Note: encrypted_payload is NOT included - it's decrypted in the service layer
            }

        return {
            'id': str(order.id),
            'order_number': order.order_number,
            'user_id': str(order.user_id) if order.user_id else None,
            'status': order.status,
            'delivery_method': order.delivery_method,
            'payment_method': order.payment_method,
            'currency': order.currency,
            'subtotal_cents': order.subtotal_cents,
            'tax_cents': order.tax_cents,
            'shipping_cents': order.shipping_cents,
            'total_cents': order.total_cents,
            'items': items_data,
            'addresses': addresses_data,
            'created_at': order.created_at.isoformat() if order.created_at else None,
            'updated_at': order.updated_at.isoformat() if order.updated_at else None,
        }


# Singleton instance
_checkout_service = None


def get_checkout_service() -> CheckoutService:
    """Get or create singleton instance of CheckoutService."""
    global _checkout_service
    if _checkout_service is None:
        _checkout_service = CheckoutService()
    return _checkout_service
