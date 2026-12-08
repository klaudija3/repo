"""Cart routes blueprint."""
import logging
import uuid
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity

from services.cart_service import get_cart_service

logger = logging.getLogger(__name__)

cart_bp = Blueprint('cart', __name__, url_prefix='/api/cart')


@cart_bp.route('', methods=['GET'])
@jwt_required()
def get_cart():
    """Get the current user's shopping cart with all items."""
    try:
        user_id = uuid.UUID(get_jwt_identity())
        cart_service = get_cart_service()
        cart = cart_service.get_cart(user_id)

        if not cart:
            # Return empty cart structure
            return jsonify({
                'id': None,
                'user_id': str(user_id),
                'items': [],
                'item_count': 0,
                'subtotal_cents': 0,
                'subtotal': 0.0,
                'currency': 'EUR',
            }), 200

        return jsonify(cart), 200

    except Exception as e:
        logger.error(f"Get cart error: {str(e)}")
        return jsonify({'error': 'Failed to fetch cart'}), 500


@cart_bp.route('/items', methods=['POST'])
@jwt_required()
def add_cart_item():
    """Add a book to the cart or update its quantity."""
    user_id = uuid.UUID(get_jwt_identity())
    data = request.get_json() or {}

    book_id = data.get('book_id')
    quantity = data.get('quantity', 1)

    if not book_id:
        return jsonify({'error': 'book_id is required'}), 400

    try:
        quantity = int(quantity)
        if quantity <= 0:
            return jsonify({'error': 'Quantity must be greater than 0'}), 400
    except (ValueError, TypeError):
        return jsonify({'error': 'Invalid quantity'}), 400

    try:
        cart_service = get_cart_service()
        item = cart_service.add_item(user_id, uuid.UUID(book_id), quantity)
        return jsonify({
            'message': 'Item added to cart',
            'item': {
                'id': str(item.id),
                'book_id': str(item.book_id),
                'quantity': item.quantity,
            },
        }), 201

    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Add cart item error: {str(e)}")
        return jsonify({'error': 'Failed to add item to cart'}), 500


@cart_bp.route('/items/<item_id>', methods=['PUT'])
@jwt_required()
def update_cart_item(item_id):
    """Update the quantity of a cart item."""
    user_id = uuid.UUID(get_jwt_identity())
    data = request.get_json() or {}

    quantity = data.get('quantity')
    if quantity is None:
        return jsonify({'error': 'quantity is required'}), 400

    try:
        quantity = int(quantity)
    except (ValueError, TypeError):
        return jsonify({'error': 'Invalid quantity'}), 400

    try:
        cart_service = get_cart_service()
        item = cart_service.update_item(user_id, uuid.UUID(item_id), quantity)

        if item is None:
            return jsonify({'error': 'Cart item not found'}), 404

        return jsonify({
            'message': 'Cart item updated',
            'item': {
                'id': str(item.id),
                'quantity': item.quantity,
            },
        }), 200

    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Update cart item error: {str(e)}")
        return jsonify({'error': 'Failed to update cart item'}), 500


@cart_bp.route('/items/<item_id>', methods=['DELETE'])
@jwt_required()
def remove_cart_item(item_id):
    """Remove a cart item."""
    user_id = uuid.UUID(get_jwt_identity())

    try:
        cart_service = get_cart_service()
        deleted = cart_service.remove_item(user_id, uuid.UUID(item_id))

        if not deleted:
            return jsonify({'error': 'Cart item not found'}), 404

        return jsonify({'message': 'Item removed from cart'}), 200

    except Exception as e:
        logger.error(f"Remove cart item error: {str(e)}")
        return jsonify({'error': 'Failed to remove cart item'}), 500


@cart_bp.route('', methods=['DELETE'])
@jwt_required()
def clear_cart():
    """Remove all items from the cart."""
    user_id = uuid.UUID(get_jwt_identity())

    try:
        cart_service = get_cart_service()
        cleared = cart_service.clear_cart(user_id)

        if not cleared:
            return jsonify({'error': 'Cart not found'}), 404

        return jsonify({'message': 'Cart cleared'}), 200

    except Exception as e:
        logger.error(f"Clear cart error: {str(e)}")
        return jsonify({'error': 'Failed to clear cart'}), 500
