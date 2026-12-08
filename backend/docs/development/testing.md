# Testing Guide

## Overview

Testing strategy for the Bookstore backend.

## Test Structure

```
backend/
├── tests/
│   ├── __init__.py
│   ├── conftest.py          # Pytest fixtures
│   ├── test_auth.py         # Authentication tests
│   ├── test_books.py        # Book catalogue tests
│   ├── test_stores.py       # Store tests
│   ├── test_services/       # Service layer tests
│   │   ├── test_auth_service.py
│   │   ├── test_book_service.py
│   │   └── test_store_service.py
│   └── test_utils.py        # Utility tests
```

## Running Tests

```bash
# All tests
pytest

# Verbose
pytest -v

# With coverage
pytest --cov=. --cov-report=term-missing --cov-report=html

# Specific test file
pytest tests/test_auth.py -v

# Specific test
pytest tests/test_auth.py::test_register_user -v

# Skip slow tests
pytest -m "not slow"

# Parallel (if pytest-xdist installed)
pytest -n auto
```

## Fixtures (conftest.py)

```python
import pytest
from app import create_app
from database import DatabaseManager

@pytest.fixture(scope='session')
def app():
    app = create_app('testing')
    with app.app_context():
        yield app

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def auth_headers(client):
    # Register + login to get token
    client.post('/auth/register', json={
        'email': 'test@example.com',
        'password': 'TestPass123!'
    })
    resp = client.post('/auth/login', json={
        'email': 'test@example.com',
        'password': 'TestPass123!'
    })
    token = resp.get_json()['access_token']
    return {'Authorization': f'Bearer {token}'}
```

## Test Categories

### Unit Tests
- Validators (`test_utils.py`)
- Encryption service
- Password hashing

### Integration Tests
- Auth flow (register → login → profile)
- Book CRUD operations
- Store CRUD operations
- Review flow

### API Tests
- Endpoint status codes
- Response schema validation
- Error handling
- Rate limiting

---

## Test Examples

### Auth Test
```python
def test_register_user(client):
    resp = client.post('/auth/register', json={
        'email': 'newuser@example.com',
        'password': 'SecurePass123!'
    })
    assert resp.status_code == 201
    data = resp.get_json()
    assert 'access_token' in data
    assert 'refresh_token' in data

def test_login_invalid_credentials(client):
    resp = client.post('/auth/login', json={
        'email': 'user@example.com',
        'password': 'WrongPass'
    })
    assert resp.status_code == 401

def test_protected_route_requires_auth(client):
    resp = client.get('/auth/profile')
    assert resp.status_code == 401
```

### Book Test
```python
def test_create_book_admin(client, admin_headers):
    resp = client.post('/api/books', json={
        'isbn': '9780134685991',
        'sku': 'TEST001',
        'title': 'Test Book',
        'author': 'Test Author',
        'price_cents': 2999
    }, headers=admin_headers)
    assert resp.status_code == 201

def test_list_books(client):
    resp = client.get('/api/books?page=1&page_size=10')
    assert resp.status_code == 200
    data = resp.get_json()
    assert 'books' in data
    assert 'pagination' in data
```

### Store Test
```python
def test_create_store_admin(client, admin_headers):
    resp = client.post('/api/stores', json={
        'code': 'TEST001',
        'latitude': 46.05,
        'longitude': 14.50
    }, headers=admin_headers)
    assert resp.status_code == 201

def test_get_store_notices(client):
    resp = client.get('/api/stores/<store_id>/notices')
    assert resp.status_code == 200
```

---

## Running in CI/CD

### GitHub Actions Example
```yaml
# .github/workflows/test.yml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_DB: webshop_test
          POSTGRES_USER: postgres
          POSTGRES_PASSWORD: postgres
        ports: ['5432:5432']
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
    
    steps:
      - uses: actions/checkout@v4
      
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          cd backend
          pip install -r requirements.txt
      
      - name: Run migrations
        run: |
          cd backend
          python -c "from migrations import run_all_migrations; run_all_migrations()"
        env:
          FLASK_ENV: testing
          DB_HOST: localhost
          DB_PORT: 5432
          DB_NAME: webshop_test
          DB_USER: postgres
          DB_PASSWORD: postgres
      
      - name: Run tests
        run: |
          cd backend
          pytest --cov=. --cov-report=xml
        env:
          FLASK_ENV: testing
          DB_HOST: localhost
          DB_PORT: 5432
          DB_NAME: webshop_test
          DB_USER: postgres
          DB_PASSWORD: postgres
      
      - name: Upload coverage
        uses: codecov/codecov-action@v3
```

---

## Test Database

The testing config uses a separate database:
```python
# config.py TestingConfig
class TestingConfig(Config):
    TESTING = True
    DB_NAME = 'webshop_test'
    JWT_SECRET_KEY = 'test-secret-key'
    ENCRYPTION_KEY = 'dGVzdC1lbmNyeXB0aW9uLWtleS1mb3ItdGVzdGluZw=='
```

Run with: `export FLASK_ENV=testing && pytest`

---

## Coverage Goals

| Component | Target |
|-----------|--------|
| Auth routes | 90%+ |
| Book routes | 85%+ |
| Store routes | 85%+ |
| Services | 90%+ |
| Utils | 95%+ |
| Overall | 85%+ |

## Debugging Tests

```bash
# Drop into debugger on failure
pytest --pdb

# Verbose with output
pytest -vvv -s

# Show slowest tests
pytest --durations=10
```