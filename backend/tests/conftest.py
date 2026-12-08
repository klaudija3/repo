"""Pytest configuration and fixtures for backend tests."""
import os
import sys
import pytest
from unittest.mock import patch
from sqlalchemy import text

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Set testing environment before importing app
os.environ['FLASK_ENV'] = 'testing'
os.environ.setdefault('JWT_SECRET_KEY', 'test-secret-key')
os.environ.setdefault('ENCRYPTION_KEY', 'dGVzdC1rZXktMTIzNDU2Nzg5MDEyMzQ1Njc4OTAxMjM=')
# DATABASE_URL, DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD are loaded from .env


@pytest.fixture(scope='session')
def app():
    """Create Flask app for testing."""
    from app import create_app
    app = create_app('testing')
    with app.app_context():
        # Create all tables in the test database
        from models import Base
        from database import DatabaseManager
        engine = DatabaseManager.get_engine()
        Base.metadata.create_all(engine)
        yield app
        # Drop all tables after session
        Base.metadata.drop_all(engine)


@pytest.fixture
def client(app):
    """Test client for making requests."""
    return app.test_client()


@pytest.fixture(autouse=True)
def clean_db_before(app):
    """Clean all data from tables before each test to ensure isolation."""
    from models import Base
    from database import DatabaseManager
    engine = DatabaseManager.get_engine()
    with engine.connect() as conn:
        dialect = engine.dialect.name
        if dialect == 'postgresql':
            conn.execute(text("TRUNCATE TABLE " + ", ".join(
                f'"{t.name}"' for t in reversed(Base.metadata.sorted_tables)
            ) + " CASCADE"))
        else:
            for table in reversed(Base.metadata.sorted_tables):
                conn.execute(table.delete())
        conn.commit()
    yield


@pytest.fixture
def db_session(app):
    """Database session for testing."""
    from database import get_db_session
    session = get_db_session()
    yield session
    session.rollback()
    session.close()


@pytest.fixture
def auth_headers(client):
    """Create a test user and return auth headers."""
    # Register a user
    resp = client.post('/auth/register', json={
        'email': 'test@example.com',
        'password': 'SecurePass123!',
    })
    assert resp.status_code == 201, f"Registration failed: {resp.get_json()}"
    data = resp.get_json()
    access_token = data['access_token']
    return {'Authorization': f'Bearer {access_token}'}


@pytest.fixture
def admin_headers(client):
    """Create an admin user and return auth headers."""
    from models import User, UserCredentials
    from database import get_db_session
    import uuid
    from werkzeug.security import generate_password_hash

    session = get_db_session()
    admin_id = uuid.uuid4()
    user = User(
        id=admin_id,
        email='admin@example.com',
        role='admin',
        is_active=True,
        email_verified_at=None,
    )
    session.add(user)
    creds = UserCredentials(
        user_id=admin_id,
        password_hash=generate_password_hash('AdminPass123!'),
    )
    session.add(creds)
    session.commit()
    session.close()

    resp = client.post('/auth/login', json={
        'email': 'admin@example.com',
        'password': 'AdminPass123!',
    })
    assert resp.status_code == 200, f"Admin login failed: {resp.get_json()}"
    data = resp.get_json()
    access_token = data['access_token']
    return {'Authorization': f'Bearer {access_token}'}


@pytest.fixture
def seed_books(client):
    """Seed test books into the database."""
    import uuid
    from datetime import datetime
    from models import (
        Base, Language, Publisher, Supplier, Category,
        Book, BookTranslation, BookImage, BookImageTranslation
    )
    from database import get_db_session
    from werkzeug.security import generate_password_hash

    session = get_db_session()

    # Create languages
    sl = Language(code='sl', name='Slovenian', is_active=True)
    en = Language(code='en', name='English', is_active=True)
    session.add_all([sl, en])
    session.flush()

    # Create publisher
    publisher = Publisher(name='Test Publisher', website='https://example.com')
    session.add(publisher)
    session.flush()

    # Create supplier
    supplier = Supplier(name='Test Supplier', website='https://example.com')
    session.add(supplier)
    session.flush()

    # Create category
    category = Category(name='Fiction')
    session.add(category)
    session.flush()

    # Create books
    books_data = [
        {
            'isbn': '978-0-000-00001-0',
            'sku': 'BOOK-001',
            'title': 'The First Book',
            'author': 'Author One',
            'price_cents': 1999,
            'stock_quantity': 10,
            'publisher_id': publisher.id,
            'supplier_id': supplier.id,
            'category_id': category.id,
            'translations': [
                {'language_code': 'en', 'title': 'The First Book', 'description': 'A great book'},
                {'language_code': 'sl', 'title': 'Prva knjiga', 'description': 'Superna knjiga'},
            ],
            'images': [
                {
                    'image_path': '/covers/book1.jpg',
                    'is_primary': True,
                    'translations': [
                        {'language_code': 'en', 'alt_text': 'Cover of The First Book'},
                        {'language_code': 'sl', 'alt_text': 'Naslovnica Prve knjige'},
                    ],
                },
            ],
        },
        {
            'isbn': '978-0-000-00002-0',
            'sku': 'BOOK-002',
            'title': 'The Second Book',
            'author': 'Author Two',
            'price_cents': 2999,
            'stock_quantity': 0,
            'publisher_id': publisher.id,
            'category_id': category.id,
            'translations': [
                {'language_code': 'en', 'title': 'The Second Book', 'description': 'Another great book'},
                {'language_code': 'sl', 'title': 'Druga knjiga', 'description': 'Druga superna knjiga'},
            ],
            'images': [
                {
                    'image_path': '/covers/book2.jpg',
                    'is_primary': True,
                    'translations': [
                        {'language_code': 'en', 'alt_text': 'Cover of The Second Book'},
                        {'language_code': 'sl', 'alt_text': 'Naslovnica Druge knjige'},
                    ],
                },
            ],
        },
    ]

    for bd in books_data:
        book = Book(
            id=uuid.uuid4(),
            isbn=bd['isbn'],
            sku=bd['sku'],
            title=bd['title'],
            author=bd['author'],
            publisher_id=bd['publisher_id'],
            supplier_id=bd.get('supplier_id'),
            category_id=bd['category_id'],
            price_cents=bd['price_cents'],
            stock_quantity=bd['stock_quantity'],
            is_active=True,
        )
        session.add(book)
        session.flush()

        for trans in bd['translations']:
            book_trans = BookTranslation(
                book_id=book.id,
                language_code=trans['language_code'],
                title=trans['title'],
                description=trans.get('description'),
            )
            session.add(book_trans)

        for img in bd['images']:
            image = BookImage(
                book_id=book.id,
                image_path=img['image_path'],
                display_order=0,
                is_primary=img['is_primary'],
            )
            session.add(image)
            session.flush()

            for img_trans in img['translations']:
                img_t = BookImageTranslation(
                    image_id=image.id,
                    language_code=img_trans['language_code'],
                    alt_text=img_trans['alt_text'],
                )
                session.add(img_t)

    session.commit()
    session.close()
    return books_data