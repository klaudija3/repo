"""Store service for physical locations"""
import logging
import uuid
from typing import List, Optional, Dict, Any
from datetime import datetime, time
from sqlalchemy import select, func, or_, and_, desc
from sqlalchemy.orm import Session, joinedload

from models import (
    Store, StoreTranslation, StoreOpeningHours, StoreNotice,
    StoreNoticeTranslation, StoreImage, StoreImageTranslation,
    Language
)
from database import get_db_session

logger = logging.getLogger(__name__)


class StoreService:
    """Service for managing physical store locations"""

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
    # Store CRUD
    # ========================================================================

    def get_store(self, store_id: uuid.UUID, language_code: str = 'en') -> Optional[Dict]:
        """Get store by ID with translations and images"""
        session = self._get_session()
        store = session.query(Store).options(
            joinedload(Store.translations),
            joinedload(Store.opening_hours),
            joinedload(Store.notices).joinedload(StoreNotice.translations),
            joinedload(Store.images).joinedload(StoreImage.translations),
        ).filter(Store.id == store_id).first()

        if not store:
            return None

        return self._serialize_store(store, language_code)

    def get_store_by_code(self, code: str, language_code: str = 'en') -> Optional[Dict]:
        """Get store by code"""
        session = self._get_session()
        store = session.query(Store).options(
            joinedload(Store.translations),
            joinedload(Store.opening_hours),
            joinedload(Store.notices).joinedload(StoreNotice.translations),
            joinedload(Store.images).joinedload(StoreImage.translations),
        ).filter(Store.code == code).first()

        if not store:
            return None

        return self._serialize_store(store, language_code)

    def list_stores(
        self,
        page: int = 1,
        page_size: int = 20,
        language_code: str = 'en',
        is_active: Optional[bool] = True,
        search: Optional[str] = None,
        near_lat: Optional[float] = None,
        near_lon: Optional[float] = None,
        radius_km: Optional[float] = None,
    ) -> Dict[str, Any]:
        """List stores with filtering and pagination"""
        session = self._get_session()

        query = session.query(Store).options(
            joinedload(Store.translations),
            joinedload(Store.images).joinedload(StoreImage.translations),
        )

        if is_active is not None:
            query = query.filter(Store.is_active == is_active)

        if search:
            search_term = f"%{search}%"
            query = query.join(Store.translations).filter(
                or_(
                    Store.code.ilike(search_term),
                    StoreTranslation.name.ilike(search_term),
                    StoreTranslation.address.ilike(search_term),
                )
            )

        # Geo-based filtering (simple bounding box approximation)
        if near_lat is not None and near_lon is not None and radius_km is not None:
            # Rough approximation: 1 degree ~ 111 km
            deg = radius_km / 111.0
            query = query.filter(
                and_(
                    Store.latitude.between(near_lat - deg, near_lat + deg),
                    Store.longitude.between(near_lon - deg, near_lon + deg),
                )
            )

        query = query.order_by(Store.code)

        total = query.count()
        stores = query.offset((page - 1) * page_size).limit(page_size).all()

        return {
            'stores': [self._serialize_store(s, language_code) for s in stores],
            'pagination': {
                'page': page,
                'page_size': page_size,
                'total': total,
                'pages': (total + page_size - 1) // page_size,
            }
        }

    def create_store(self, data: Dict[str, Any]) -> Store:
        """Create a new store"""
        session = self._get_session()

        store = Store(
            code=data['code'],
            phone=data.get('phone'),
            latitude=data['latitude'],
            longitude=data['longitude'],
            timezone=data.get('timezone', 'Europe/Ljubljana'),
            is_active=data.get('is_active', True),
        )
        session.add(store)
        session.flush()

        # Add translations
        if 'translations' in data:
            for trans in data['translations']:
                translation = StoreTranslation(
                    store_id=store.id,
                    language_code=trans['language_code'],
                    name=trans['name'],
                    address=trans['address'],
                    description=trans.get('description'),
                )
                session.add(translation)

        # Add opening hours
        if 'opening_hours' in data:
            for oh in data['opening_hours']:
                opening_hour = StoreOpeningHours(
                    store_id=store.id,
                    weekday=oh['weekday'],
                    opens_at=time.fromisoformat(oh['opens_at']),
                    closes_at=time.fromisoformat(oh['closes_at']),
                    display_order=oh.get('display_order', 0),
                )
                session.add(opening_hour)

        # Add images
        if 'images' in data:
            for i, img in enumerate(data['images']):
                image = StoreImage(
                    store_id=store.id,
                    image_path=img['image_path'],
                    display_order=img.get('display_order', i),
                    is_primary=img.get('is_primary', i == 0),
                )
                session.add(image)
                session.flush()

                if 'translations' in img:
                    for trans in img['translations']:
                        img_trans = StoreImageTranslation(
                            image_id=image.id,
                            language_code=trans['language_code'],
                            alt_text=trans['alt_text'],
                        )
                        session.add(img_trans)

        session.commit()
        session.refresh(store)
        return store

    def update_store(self, store_id: uuid.UUID, data: Dict[str, Any]) -> Optional[Store]:
        """Update store"""
        session = self._get_session()
        store = session.query(Store).filter(Store.id == store_id).first()

        if not store:
            return None

        for key, value in data.items():
            if hasattr(store, key) and key not in ('id', 'created_at', 'translations', 'opening_hours', 'notices', 'images'):
                setattr(store, key, value)

        session.commit()
        session.refresh(store)
        return store

    def delete_store(self, store_id: uuid.UUID) -> bool:
        """Soft delete store (set is_active=False)"""
        session = self._get_session()
        store = session.query(Store).filter(Store.id == store_id).first()

        if not store:
            return False

        store.is_active = False
        session.commit()
        return True

    # ========================================================================
    # Opening Hours
    # ========================================================================

    def get_opening_hours(self, store_id: uuid.UUID) -> List[Dict]:
        """Get opening hours for a store"""
        session = self._get_session()
        hours = session.query(StoreOpeningHours).filter(
            StoreOpeningHours.store_id == store_id
        ).order_by(StoreOpeningHours.weekday, StoreOpeningHours.display_order).all()

        return [
            {
                'weekday': h.weekday,
                'opens_at': h.opens_at.strftime('%H:%M') if h.opens_at else None,
                'closes_at': h.closes_at.strftime('%H:%M') if h.closes_at else None,
                'display_order': h.display_order,
            }
            for h in hours
        ]

    def add_opening_hours(self, store_id: uuid.UUID, hours: List[Dict]) -> List[StoreOpeningHours]:
        """Add opening hours for a store"""
        session = self._get_session()
        created = []

        for oh in hours:
            opening_hour = StoreOpeningHours(
                store_id=store_id,
                weekday=oh['weekday'],
                opens_at=time.fromisoformat(oh['opens_at']),
                closes_at=time.fromisoformat(oh['closes_at']),
                display_order=oh.get('display_order', 0),
            )
            session.add(opening_hour)
            created.append(opening_hour)

        session.commit()
        for c in created:
            session.refresh(c)
        return created

    # ========================================================================
    # Notices
    # ========================================================================

    def get_notices(self, store_id: uuid.UUID, language_code: str = 'en',
                    active_only: bool = True) -> List[Dict]:
        """Get notices for a store"""
        session = self._get_session()
        query = session.query(StoreNotice).options(
            joinedload(StoreNotice.translations)
        ).filter(StoreNotice.store_id == store_id)

        if active_only:
            now = datetime.utcnow()
            query = query.filter(
                StoreNotice.is_active == True,
                StoreNotice.starts_at <= now,
                or_(StoreNotice.ends_at.is_(None), StoreNotice.ends_at > now)
            )

        notices = query.order_by(desc(StoreNotice.starts_at)).all()

        return [
            self._serialize_notice(n, language_code) for n in notices
        ]

    def create_notice(self, store_id: uuid.UUID, data: Dict[str, Any]) -> StoreNotice:
        """Create a store notice"""
        session = self._get_session()

        notice = StoreNotice(
            store_id=store_id,
            starts_at=datetime.fromisoformat(data['starts_at']) if isinstance(data['starts_at'], str) else data['starts_at'],
            ends_at=datetime.fromisoformat(data['ends_at']) if data.get('ends_at') and isinstance(data['ends_at'], str) else data.get('ends_at'),
            is_active=data.get('is_active', True),
        )
        session.add(notice)
        session.flush()

        # Add translations
        if 'translations' in data:
            for trans in data['translations']:
                translation = StoreNoticeTranslation(
                    notice_id=notice.id,
                    language_code=trans['language_code'],
                    title=trans['title'],
                    message=trans['message'],
                )
                session.add(translation)

        session.commit()
        session.refresh(notice)
        return notice

    # ========================================================================
    # Serialization helpers
    # ========================================================================

    def _serialize_store(self, store: Store, language_code: str = 'en') -> Dict:
        # Get translation for requested language
        translation = next(
            (t for t in store.translations if t.language_code == language_code),
            None
        )

        # Get primary image
        primary_image = next((img for img in store.images if img.is_primary), None)
        if not primary_image and store.images:
            primary_image = store.images[0]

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

        # Opening hours
        opening_hours = [
            {
                'weekday': h.weekday,
                'opens_at': h.opens_at.strftime('%H:%M') if h.opens_at else None,
                'closes_at': h.closes_at.strftime('%H:%M') if h.closes_at else None,
                'display_order': h.display_order,
            }
            for h in store.opening_hours
        ]

        # Active notices
        now = datetime.utcnow()
        active_notices = [
            self._serialize_notice(n, language_code)
            for n in store.notices
            if n.is_active and n.starts_at <= now and (n.ends_at is None or n.ends_at > now)
        ]

        return {
            'id': str(store.id),
            'code': store.code,
            'name': translation.name if translation else None,
            'address': translation.address if translation else None,
            'description': translation.description if translation else None,
            'phone': store.phone,
            'latitude': float(store.latitude) if store.latitude else None,
            'longitude': float(store.longitude) if store.longitude else None,
            'timezone': store.timezone,
            'is_active': store.is_active,
            'created_at': store.created_at.isoformat() if store.created_at else None,
            'image': image_data,
            'opening_hours': opening_hours,
            'notices': active_notices,
            'translations': {
                t.language_code: {
                    'name': t.name,
                    'address': t.address,
                    'description': t.description,
                }
                for t in store.translations
            },
        }

    def _serialize_notice(self, notice: StoreNotice, language_code: str = 'en') -> Dict:
        translation = next(
            (t for t in notice.translations if t.language_code == language_code),
            None
        )
        return {
            'id': str(notice.id),
            'title': translation.title if translation else None,
            'message': translation.message if translation else None,
            'starts_at': notice.starts_at.isoformat() if notice.starts_at else None,
            'ends_at': notice.ends_at.isoformat() if notice.ends_at else None,
            'is_active': notice.is_active,
        }


# Singleton instance
_store_service = None


def get_store_service() -> StoreService:
    """Get or create singleton instance of StoreService."""
    global _store_service
    if _store_service is None:
        _store_service = StoreService()
    return _store_service