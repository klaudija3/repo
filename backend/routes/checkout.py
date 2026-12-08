"""Checkout routes blueprint."""
import logging
import uuid
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity

from services.checkout_service import get_checkout_service
from database import get_db_session
from models import Book

logger = logging.getLogger(__name__)

checkout_bp = Blueprint('checkout', __name__, url_prefix='/api/checkout')


@checkout_bp.route('/quote', methods=['POST'])
@jwt_required(optional=True)
def get_quote():
    """Calculate checkout quote from cart items.

    Accepts cart items, delivery method, and shipping address.
    Returns subtotal, tax, shipping, and total calculated server-side.
    """
    data = request.get_json() or {}

    cart_items_data = data.get('cart_items', [])
    delivery_method = data.get('delivery_method', 'standard')
    shipping_address = data.get('shipping_address')

    if not cart_items_data:
        return jsonify({'error': 'cart_items is required'}), 400

    try:
        checkout_service = get_checkout_service()
        session = get_db_session()

        # Build CartItem-like stubs from request data (for quote calculation only)
        # Books are re-read from DB for authoritative pricing inside calculate_quote
        class CartItemStub:
            def __init__(self, book_id, quantity):
                self.book_id = book_id
                self.quantity = quantity

        cart_items = []
        for item_data in cart_items_data:
            book_id = item_data.get('book_id')
            quantity = item_data.get('quantity', 1)

            if not book_id:
                return jsonify({'error': 'book_id is required in cart_items'}), 400

            book = session.query(Book).filter(Book.id == uuid.UUID(book_id)).first()
            if not book:
                session.close()
                return jsonify({'error': f'Book {book_id} not found'}), 404

            cart_items.append(CartItemStub(uuid.UUID(book_id), int(quantity)))

        quote = checkout_service.calculate_quote(
            cart_items, delivery_method, shipping_address
        )
        session.close()

        return jsonify(quote), 200

    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Quote calculation error: {str(e)}")
        return jsonify({'error': 'Failed to calculate quote'}), 500


@checkout_bp.route('/orders', methods=['POST'])
@jwt_required(optional=True)
def submit_order():
    """Submit an order (guest or authenticated).

    Creates order, order items, encrypted contact data, and encrypted
    address snapshots atomically. Decrements stock.
    """
    data = request.get_json() or {}

    user_id_str = get_jwt_identity()
    user_id = uuid.UUID(user_id_str) if user_id_str else None

    cart_items_data = data.get('cart_items', [])
    delivery_method = data.get('delivery_method')
    payment_method = data.get('payment_method')
    contact_data = data.get('contact_data', {})
    addresses = data.get('addresses', {})

    # Validate required fields
    if not cart_items_data:
        return jsonify({'error': 'At least one cart item is required'}), 400
    if not delivery_method:
        return jsonify({'error': 'delivery_method is required'}), 400
    if not contact_data:
        return jsonify({'error': 'contact_data is required'}), 400
    if 'shipping' not in addresses:
        return jsonify({'error': 'Shipping address is required'}), 400

    try:
        checkout_service = get_checkout_service()
        session = get_db_session()

        # Build CartItem-like stubs from request data
        class CartItemStub:
            def __init__(self, book_id, quantity):
                self.book_id = book_id
                self.quantity = quantity

        cart_items = []
        for item_data in cart_items_data:
            book_id = item_data.get('book_id')
            quantity = item_data.get('quantity', 1)

            book = session.query(Book).filter(Book.id == uuid.UUID(book_id)).first()
            if not book:
                session.close()
                return jsonify({'error': f'Book {book_id} not found'}), 404

            cart_items.append(CartItemStub(uuid.UUID(book_id), int(quantity)))

        # Calculate quote server-side (never trust client prices)
        quote = checkout_service.calculate_quote(
            cart_items, delivery_method, addresses.get('shipping')
        )

        # Create order atomically (order + items + encrypted snapshots + stock decrement)
        order = checkout_service.create_order(
            user_id=user_id,
            cart_items=cart_items,
            quote=quote,
            contact_data=contact_data,
            addresses=addresses,
            delivery_method=delivery_method,
            payment_method=payment_method,
        )

        session.close()

        return jsonify({
            'message': 'Order created successfully',
            'order': checkout_service.serialize_order(order),
        }), 201

    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Order submission error: {str(e)}")
        return jsonify({'error': 'Failed to submit order'}), 500
