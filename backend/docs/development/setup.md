# Local Development Setup

## Prerequisites

- **Python 3.11+**
- **PostgreSQL 15+** (or use SQLite fallback)
- **Git**

## Quick Start

### 1. Clone & Setup Database
```bash
cd database
chmod +x setup_db.sh
./setup_db.sh              # Interactive first run (creates .env)
# Creates: webshop database, 27 tables, seed data
```

### 2. Setup Backend
```bash
cd ../backend
chmod +x setup_env.sh
./setup_env.sh             # Interactive .env creation
# OR manually:
cp .env.example .env
# Edit .env with your values

# Install dependencies
pip install -r requirements.txt
# Or: pip install -r requirements.txt --upgrade
```

### 3. Run Application
```bash
# Development
export FLASK_ENV=development
python3 app.py
# Starts on http://localhost:3000

# Production
export FLASK_ENV=production
gunicorn -w 4 -b 0.0.0.0:3000 "app:create_app('production')"
```

### 4. Verify
```bash
# Health check
curl http://localhost:3000/health
# {"status": "healthy"}

# API root
curl http://localhost:3000/
# {"name": "Bookstore API", "version": "1.0.0", ...}
```

---

## Environment Configuration

### Required Variables (.env)
```bash
# Application
FLASK_ENV=development
DEBUG=true
SECRET_KEY=your-flask-secret-key
JWT_SECRET_KEY=your-jwt-secret-key

# Database
DB_HOST=localhost
DB_PORT=5432
DB_NAME=webshop
DB_USER=postgres
DB_PASSWORD=your-password

# Encryption (AES-256-GCM)
ENCRYPTION_KEY=base64-encoded-32-byte-key
# Generate: openssl rand -base64 32

# Email (Flask-Mail)
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=true
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
MAIL_DEFAULT_SENDER=noreply@bookstore.com
```

### Generate Keys
```bash
# Flask secret
openssl rand -base64 32

# JWT secret
openssl rand -base64 32

# Encryption key
openssl rand -base64 32
```

---

## Project Structure

```
backend/
├── app.py                 # Flask factory, middleware, blueprints
├── config.py              # Config classes (dev/prod/test)
├── database.py            # SQLAlchemy engine/session
├── utils.py               # Validators, decorators
├── email_service.py       # Email verification, password reset
├── migrations.py          # Schema migrations
├── models/                # SQLAlchemy models
│   ├── identity.py        # User, credentials, private data
│   ├── catalogue.py       # Book, publisher, category
│   ├── commerce.py        # Review, cart, order
│   └── stores.py          # Store, hours, notices
├── routes/                # API blueprints
│   ├── auth.py            # /auth
│   ├── books.py           # /api/books
│   └── stores.py          # /api/stores
├── services/              # Business logic
│   ├── auth_service.py    # Auth + encryption
│   ├── book_service.py    # Book operations
│   └── store_service.py   # Store operations
├── docs/                  # Documentation
├── setup_env.sh           # Interactive .env wizard
└── requirements.txt       # Dependencies
```

---

## Running Tests

```bash
# Unit tests
pytest tests/ -v

# With coverage
pytest tests/ --cov=. --cov-report=html

# Specific test file
pytest tests/test_auth.py -v
```

---

## Common Issues

### PostgreSQL Connection Refused
```bash
# Check service
sudo systemctl status postgresql

# Check port
ss -tlnp | grep 5432

# Fix pg_hba.conf for local connections
```

### Permission Denied Creating Database
```sql
ALTER USER youruser CREATEDB;
```

### Module Import Errors
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Check Python path
PYTHONPATH=. python -m pytest
```

### Migration Issues
```bash
# Reset and re-run (dev only)
dropdb webshop
createdb webshop
python -c "from migrations import run_all_migrations; run_all_migrations()"
```

---

## IDE Configuration

### VS Code
```json
// .vscode/settings.json
{
  "python.defaultInterpreterPath": "./.venv/bin/python",
  "python.linting.enabled": true,
  "python.linting.pylintEnabled": true,
  "python.testing.pytestEnabled": true,
  "python.testing.pytestArgs": ["tests"]
}
```

### PyCharm
- Mark `backend/` as Sources Root
- Set interpreter to virtualenv
- Configure pytest as test runner