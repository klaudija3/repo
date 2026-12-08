"""Stores routes blueprint"""
import logging
import uuid
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt

from services.store_service import get_store_service

logger = logging.getLogger(__name__)

stores_bp = Blueprint('stores', __name__, url_prefix='/api/stores')


@stores_bp.route('', methods=['GET'])
def list_stores():
    """List stores with filtering and pagination"""
    try:
        page = int(request.args.get('page', 1))
        page_size = min(int(request.args.get('page_size', 20)), 100)
        language_code = request.args.get('lang', 'en')
        is_active = request.args.get('is_active')
        search = request.args.get('search')
        near_lat = request.args.get('lat')
        near_lon = request.args.get('lon')
        radius_km = request.args.get('radius')

        store_service = get_store_service()

        result = store_service.list_stores(
            page=page,
            page_size=page_size,
            language_code=language_code,
            is_active=is_active.lower() == 'true' if is_active else True,
            search=search,
            near_lat=float(near_lat) if near_lat else None,
            near_lon=float(near_lon) if near_lon else None,
            radius_km=float(radius_km) if radius_km else None,
        )

        return jsonify(result), 200

    except ValueError as e:
        return jsonify({'error': 'Invalid parameter', 'details': str(e)}), 400
    except Exception as e:
        logger.error(f"List stores error: {str(e)}")
        return jsonify({'error': 'Failed to list stores'}), 500


@stores_bp.route('/<store_id>', methods=['GET'])
def get_store(store_id):
    """Get store by ID"""
    try:
        store_service = get_store_service()
        language_code = request.args.get('lang', 'en')

        store = store_service.get_store(uuid.UUID(store_id), language_code)
        if not store:
            return jsonify({'error': 'Store not found'}), 404

        return jsonify(store), 200

    except ValueError:
        return jsonify({'error': 'Invalid store ID'}), 400
    except Exception as e:
        logger.error(f"Get store error: {str(e)}")
        return jsonify({'error': 'Failed to fetch store'}), 500


@stores_bp.route('/code/<code>', methods=['GET'])
def get_store_by_code(code):
    """Get store by code"""
    try:
        store_service = get_store_service()
        language_code = request.args.get('lang', 'en')

        store = store_service.get_store_by_code(code, language_code)
        if not store:
            return jsonify({'error': 'Store not found'}), 404

        return jsonify(store), 200

    except Exception as e:
        logger.error(f"Get store by code error: {str(e)}")
        return jsonify({'error': 'Failed to fetch store'}), 500


@stores_bp.route('', methods=['POST'])
@jwt_required()
def create_store():
    """Create a new store (admin only)"""
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    data = request.get_json() or {}

    required_fields = ['code', 'latitude', 'longitude']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'{field} is required'}), 400

    try:
        store_service = get_store_service()
        store = store_service.create_store(data)

        return jsonify({
            'message': 'Store created successfully',
            'store': store_service._serialize_store(store),
        }), 201

    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Create store error: {str(e)}")
        return jsonify({'error': 'Failed to create store'}), 500


@stores_bp.route('/<store_id>', methods=['PUT'])
@jwt_required()
def update_store(store_id):
    """Update a store (admin only)"""
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    data = request.get_json() or {}

    try:
        store_service = get_store_service()
        store = store_service.update_store(uuid.UUID(store_id), data)

        if not store:
            return jsonify({'error': 'Store not found'}), 404

        return jsonify({
            'message': 'Store updated successfully',
            'store': store_service._serialize_store(store),
        }), 200

    except ValueError:
        return jsonify({'error': 'Invalid store ID'}), 400
    except Exception as e:
        logger.error(f"Update store error: {str(e)}")
        return jsonify({'error': 'Failed to update store'}), 500


@stores_bp.route('/<store_id>', methods=['DELETE'])
@jwt_required()
def delete_store(store_id):
    """Soft delete a store (admin only)"""
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    try:
        store_service = get_store_service()
        deleted = store_service.delete_store(uuid.UUID(store_id))

        if not deleted:
            return jsonify({'error': 'Store not found'}), 404

        return jsonify({'message': 'Store deleted successfully'}), 200

    except ValueError:
        return jsonify({'error': 'Invalid store ID'}), 400
    except Exception as e:
        logger.error(f"Delete store error: {str(e)}")
        return jsonify({'error': 'Failed to delete store'}), 500


# ========================================================================
# Opening Hours
# ========================================================================

@stores_bp.route('/<store_id>/hours', methods=['GET'])
def get_opening_hours(store_id):
    """Get opening hours for a store"""
    try:
        store_service = get_store_service()
        hours = store_service.get_opening_hours(uuid.UUID(store_id))
        return jsonify({'opening_hours': hours}), 200

    except ValueError:
        return jsonify({'error': 'Invalid store ID'}), 400
    except Exception as e:
        logger.error(f"Get opening hours error: {str(e)}")
        return jsonify({'error': 'Failed to fetch opening hours'}), 500


@stores_bp.route('/<store_id>/hours', methods=['POST'])
@jwt_required()
def add_opening_hours(store_id):
    """Add opening hours for a store (admin only)"""
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    data = request.get_json() or {}
    hours = data.get('hours', [])

    if not hours:
        return jsonify({'error': 'Opening hours required'}), 400

    # Validate hours format
    for h in hours:
        if 'weekday' not in h or 'opens_at' not in h or 'closes_at' not in h:
            return jsonify({'error': 'Each hour entry must have weekday, opens_at, closes_at'}), 400
        if not (0 <= h['weekday'] <= 6):
            return jsonify({'error': 'Weekday must be 0-6 (Monday-Sunday)'}), 400

    try:
        store_service = get_store_service()
        created = store_service.add_opening_hours(uuid.UUID(store_id), hours)

        return jsonify({
            'message': 'Opening hours added successfully',
            'count': len(created),
        }), 201

    except ValueError:
        return jsonify({'error': 'Invalid store ID'}), 400
    except Exception as e:
        logger.error(f"Add opening hours error: {str(e)}")
        return jsonify({'error': 'Failed to add opening hours'}), 500


# ========================================================================
# Notices
# ========================================================================

@stores_bp.route('/<store_id>/notices', methods=['GET'])
def get_notices(store_id):
    """Get notices for a store"""
    try:
        language_code = request.args.get('lang', 'en')
        active_only = request.args.get('active_only', 'true').lower() == 'true'

        store_service = get_store_service()
        notices = store_service.get_notices(uuid.UUID(store_id), language_code, active_only)

        return jsonify({'notices': notices}), 200

    except ValueError:
        return jsonify({'error': 'Invalid store ID'}), 400
    except Exception as e:
        logger.error(f"Get notices error: {str(e)}")
        return jsonify({'error': 'Failed to fetch notices'}), 500


@stores_bp.route('/<store_id>/notices', methods=['POST'])
@jwt_required()
def create_notice(store_id):
    """Create a store notice (admin only)"""
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    data = request.get_json() or {}

    required_fields = ['starts_at', 'translations']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'{field} is required'}), 400

    if not isinstance(data['translations'], list) or not data['translations']:
        return jsonify({'error': 'At least one translation required'}), 400

    for trans in data['translations']:
        if 'language_code' not in trans or 'title' not in trans or 'message' not in trans:
            return jsonify({'error': 'Each translation must have language_code, title, message'}), 400

    try:
        store_service = get_store_service()
        notice = store_service.create_notice(uuid.UUID(store_id), data)

        return jsonify({
            'message': 'Notice created successfully',
            'notice_id': str(notice.id),
        }), 201

    except ValueError:
        return jsonify({'error': 'Invalid store ID'}), 400
    except Exception as e:
        logger.error(f"Create notice error: {str(e)}")
        return jsonify({'error': 'Failed to create notice'}), 500