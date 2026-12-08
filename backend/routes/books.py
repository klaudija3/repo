"""Books routes blueprint"""
import logging
import uuid
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt

from services.book_service import get_book_service

logger = logging.getLogger(__name__)

books_bp = Blueprint('books', __name__, url_prefix='/api/books')


@books_bp.route('', methods=['GET'])
def list_books():
    """List books with filtering, sorting, and pagination"""
    try:
        # Parse query parameters
        page = int(request.args.get('page', 1))
        page_size = min(int(request.args.get('page_size', 20)), 100)
        language_code = request.args.get('lang', 'en')
        category_id = request.args.get('category_id')
        publisher_id = request.args.get('publisher_id')
        supplier_id = request.args.get('supplier_id')
        format = request.args.get('format')
        is_active = request.args.get('is_active')
        search = request.args.get('search')
        min_price = request.args.get('min_price')
        max_price = request.args.get('max_price')
        availability = request.args.get('availability')
        sort_by = request.args.get('sort_by', 'created_at')
        sort_order = request.args.get('sort_order', 'desc')

        # Validate sort_by
        allowed_sort = ['created_at', 'updated_at', 'title', 'author', 'price_cents', 'publication_year']
        if sort_by not in allowed_sort:
            if sort_by == 'price':
                sort_by = 'price_cents'
            else:
                sort_by = 'created_at'

        if sort_order not in ('asc', 'desc'):
            sort_order = 'desc'

        # Validate price range
        min_price_val = int(min_price) if min_price else None
        max_price_val = int(max_price) if max_price else None
        if min_price_val is not None and max_price_val is not None and min_price_val > max_price_val:
            return jsonify({'error': 'min_price cannot exceed max_price'}), 400

        # Validate availability
        allowed_availability = ['in_stock', 'out_of_stock', 'all']
        if availability and availability not in allowed_availability:
            return jsonify({'error': 'Invalid availability value. Must be one of: in_stock, out_of_stock, all'}), 400

        book_service = get_book_service()

        result = book_service.list_books(
            page=page,
            page_size=page_size,
            language_code=language_code,
            category_id=uuid.UUID(category_id) if category_id else None,
            publisher_id=uuid.UUID(publisher_id) if publisher_id else None,
            supplier_id=uuid.UUID(supplier_id) if supplier_id else None,
            format=format,
            is_active=is_active.lower() == 'true' if is_active else True,
            search=search,
            min_price=min_price_val,
            max_price=max_price_val,
            availability=availability,
            sort_by=sort_by,
            sort_order=sort_order,
        )

        # Add filter metadata to response
        result['filters'] = {
            'category_id': category_id,
            'publisher_id': publisher_id,
            'supplier_id': supplier_id,
            'format': format,
            'is_active': is_active,
            'search': search,
            'min_price': min_price,
            'max_price': max_price,
            'availability': availability,
            'sort_by': sort_by,
            'sort_order': sort_order,
        }

        return jsonify(result), 200

    except ValueError as e:
        return jsonify({'error': 'Invalid parameter', 'details': str(e)}), 400
    except Exception as e:
        logger.error(f"List books error: {str(e)}")
        return jsonify({'error': 'Failed to list books'}), 500


@books_bp.route('/<book_id>', methods=['GET'])
def get_book(book_id):
    """Get book by ID"""
    try:
        book_service = get_book_service()
        language_code = request.args.get('lang', 'en')

        book = book_service.get_book(uuid.UUID(book_id), language_code)
        if not book:
            return jsonify({'error': 'Book not found'}), 404

        return jsonify(book), 200

    except ValueError:
        return jsonify({'error': 'Invalid book ID'}), 400
    except Exception as e:
        logger.error(f"Get book error: {str(e)}")
        return jsonify({'error': 'Failed to fetch book'}), 500


@books_bp.route('/isbn/<isbn>', methods=['GET'])
def get_book_by_isbn(isbn):
    """Get book by ISBN"""
    try:
        book_service = get_book_service()
        language_code = request.args.get('lang', 'en')

        book = book_service.get_book_by_isbn(isbn, language_code)
        if not book:
            return jsonify({'error': 'Book not found'}), 404

        return jsonify(book), 200

    except Exception as e:
        logger.error(f"Get book by ISBN error: {str(e)}")
        return jsonify({'error': 'Failed to fetch book'}), 500


@books_bp.route('/sku/<sku>', methods=['GET'])
def get_book_by_sku(sku):
    """Get book by SKU"""
    try:
        book_service = get_book_service()
        language_code = request.args.get('lang', 'en')

        book = book_service.get_book_by_sku(sku, language_code)
        if not book:
            return jsonify({'error': 'Book not found'}), 404

        return jsonify(book), 200

    except Exception as e:
        logger.error(f"Get book by SKU error: {str(e)}")
        return jsonify({'error': 'Failed to fetch book'}), 500


@books_bp.route('', methods=['POST'])
@jwt_required()
def create_book():
    """Create a new book (admin only)"""
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    data = request.get_json() or {}

    required_fields = ['isbn', 'sku', 'title', 'author', 'price_cents']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'{field} is required'}), 400

    try:
        book_service = get_book_service()
        book = book_service.create_book(data)

        return jsonify({
            'message': 'Book created successfully',
            'book': book_service._serialize_book(book),
        }), 201

    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Create book error: {str(e)}")
        return jsonify({'error': 'Failed to create book'}), 500


@books_bp.route('/<book_id>', methods=['PUT'])
@jwt_required()
def update_book(book_id):
    """Update a book (admin only)"""
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    data = request.get_json() or {}

    try:
        book_service = get_book_service()
        book = book_service.update_book(uuid.UUID(book_id), data)

        if not book:
            return jsonify({'error': 'Book not found'}), 404

        return jsonify({
            'message': 'Book updated successfully',
            'book': book_service._serialize_book(book),
        }), 200

    except ValueError:
        return jsonify({'error': 'Invalid book ID'}), 400
    except Exception as e:
        logger.error(f"Update book error: {str(e)}")
        return jsonify({'error': 'Failed to update book'}), 500


@books_bp.route('/<book_id>', methods=['DELETE'])
@jwt_required()
def delete_book(book_id):
    """Soft delete a book (admin only)"""
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    try:
        book_service = get_book_service()
        deleted = book_service.delete_book(uuid.UUID(book_id))

        if not deleted:
            return jsonify({'error': 'Book not found'}), 404

        return jsonify({'message': 'Book deleted successfully'}), 200

    except ValueError:
        return jsonify({'error': 'Invalid book ID'}), 400
    except Exception as e:
        logger.error(f"Delete book error: {str(e)}")
        return jsonify({'error': 'Failed to delete book'}), 500


@books_bp.route('/categories', methods=['GET'])
def list_categories():
    """List all categories"""
    try:
        book_service = get_book_service()
        categories = book_service.list_categories()
        return jsonify({'categories': categories}), 200
    except Exception as e:
        logger.error(f"List categories error: {str(e)}")
        return jsonify({'error': 'Failed to list categories'}), 500


@books_bp.route('/categories', methods=['POST'])
@jwt_required()
def create_category():
    """Create a new category (admin only)"""
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    data = request.get_json() or {}
    name = data.get('name')
    parent_id = data.get('parent_id')

    if not name:
        return jsonify({'error': 'Category name required'}), 400

    try:
        book_service = get_book_service()
        category = book_service.create_category(name, uuid.UUID(parent_id) if parent_id else None)

        return jsonify({
            'message': 'Category created successfully',
            'category': {'id': str(category.id), 'name': category.name, 'parent_id': str(category.parent_id) if category.parent_id else None},
        }), 201

    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Create category error: {str(e)}")
        return jsonify({'error': 'Failed to create category'}), 500


@books_bp.route('/publishers', methods=['GET'])
def list_publishers():
    """List all publishers"""
    try:
        book_service = get_book_service()
        publishers = book_service.list_publishers()
        return jsonify({'publishers': publishers}), 200
    except Exception as e:
        logger.error(f"List publishers error: {str(e)}")
        return jsonify({'error': 'Failed to list publishers'}), 500


@books_bp.route('/publishers', methods=['POST'])
@jwt_required()
def create_publisher():
    """Create a new publisher (admin only)"""
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    data = request.get_json() or {}
    name = data.get('name')
    website = data.get('website')

    if not name:
        return jsonify({'error': 'Publisher name required'}), 400

    try:
        book_service = get_book_service()
        publisher = book_service.create_publisher(name, website)

        return jsonify({
            'message': 'Publisher created successfully',
            'publisher': {'id': str(publisher.id), 'name': publisher.name, 'website': publisher.website},
        }), 201

    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Create publisher error: {str(e)}")
        return jsonify({'error': 'Failed to create publisher'}), 500


@books_bp.route('/suppliers', methods=['GET'])
def list_suppliers():
    """List all suppliers"""
    try:
        book_service = get_book_service()
        suppliers = book_service.list_suppliers()
        return jsonify({'suppliers': suppliers}), 200
    except Exception as e:
        logger.error(f"List suppliers error: {str(e)}")
        return jsonify({'error': 'Failed to list suppliers'}), 500


@books_bp.route('/suppliers', methods=['POST'])
@jwt_required()
def create_supplier():
    """Create a new supplier (admin only)"""
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    data = request.get_json() or {}
    name = data.get('name')
    website = data.get('website')

    if not name:
        return jsonify({'error': 'Supplier name required'}), 400

    try:
        book_service = get_book_service()
        supplier = book_service.create_supplier(name, website)

        return jsonify({
            'message': 'Supplier created successfully',
            'supplier': {'id': str(supplier.id), 'name': supplier.name, 'website': supplier.website},
        }), 201

    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Create supplier error: {str(e)}")
        return jsonify({'error': 'Failed to create supplier'}), 500


# ========================================================================
# Reviews
# ========================================================================

@books_bp.route('/<book_id>/reviews', methods=['GET'])
def get_reviews(book_id):
    """Get reviews for a book"""
    try:
        page = int(request.args.get('page', 1))
        page_size = min(int(request.args.get('page_size', 20)), 100)

        book_service = get_book_service()
        result = book_service.get_reviews(uuid.UUID(book_id), page, page_size)

        return jsonify(result), 200

    except ValueError:
        return jsonify({'error': 'Invalid book ID'}), 400
    except Exception as e:
        logger.error(f"Get reviews error: {str(e)}")
        return jsonify({'error': 'Failed to fetch reviews'}), 500


@books_bp.route('/<book_id>/reviews', methods=['POST'])
@jwt_required()
def create_review(book_id):
    """Create a review for a book"""
    user_id = uuid.UUID(get_jwt_identity())
    data = request.get_json() or {}

    rating = data.get('rating')
    title = data.get('title')
    comment = data.get('comment')

    if rating is None or not isinstance(rating, int) or not (1 <= rating <= 5):
        return jsonify({'error': 'Rating must be an integer between 1 and 5'}), 400

    try:
        book_service = get_book_service()
        review = book_service.create_review(user_id, uuid.UUID(book_id), rating, title, comment)

        return jsonify({
            'message': 'Review created successfully',
            'review': {
                'id': str(review.id),
                'rating': review.rating,
                'title': review.title,
                'comment': review.comment,
                'created_at': review.created_at.isoformat() if review.created_at else None,
            }
        }), 201

    except ValueError as e:
        return jsonify({'error': str(e)}), 409
    except Exception as e:
        logger.error(f"Create review error: {str(e)}")
        return jsonify({'error': 'Failed to create review'}), 500


@books_bp.route('/<book_id>/reviews/<review_id>', methods=['PUT'])
@jwt_required()
def update_review(book_id, review_id):
    """Update a review"""
    user_id = uuid.UUID(get_jwt_identity())
    data = request.get_json() or {}

    rating = data.get('rating')
    title = data.get('title')
    comment = data.get('comment')

    if rating is not None and (not isinstance(rating, int) or not (1 <= rating <= 5)):
        return jsonify({'error': 'Rating must be an integer between 1 and 5'}), 400

    try:
        book_service = get_book_service()
        review = book_service.update_review(
            uuid.UUID(review_id), user_id, rating, title, comment
        )

        if not review:
            return jsonify({'error': 'Review not found'}), 404

        return jsonify({
            'message': 'Review updated successfully',
            'review': {
                'id': str(review.id),
                'rating': review.rating,
                'title': review.title,
                'comment': review.comment,
                'updated_at': review.updated_at.isoformat() if review.updated_at else None,
            }
        }), 200

    except ValueError:
        return jsonify({'error': 'Invalid review ID'}), 400
    except Exception as e:
        logger.error(f"Update review error: {str(e)}")
        return jsonify({'error': 'Failed to update review'}), 500


@books_bp.route('/<book_id>/reviews/<review_id>', methods=['DELETE'])
@jwt_required()
def delete_review(book_id, review_id):
    """Delete a review"""
    user_id = uuid.UUID(get_jwt_identity())

    try:
        book_service = get_book_service()
        deleted = book_service.delete_review(uuid.UUID(review_id), user_id)

        if not deleted:
            return jsonify({'error': 'Review not found'}), 404

        return jsonify({'message': 'Review deleted successfully'}), 200

    except ValueError:
        return jsonify({'error': 'Invalid review ID'}), 400
    except Exception as e:
        logger.error(f"Delete review error: {str(e)}")
        return jsonify({'error': 'Failed to delete review'}), 500