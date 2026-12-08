# Bookstore Backend

Flask REST API for a bookstore webshop with authentication, catalogue management, and physical store locations.

## Features

- **Authentication**: JWT access/refresh tokens, email verification, password reset, role-based access
- **Catalogue**: Books with ISBN, authors, publishers, categories, EN/SL translations, reviews
- **Commerce**: Shopping carts, orders with price snapshots, encrypted addresses/contact data
- **Stores**: Physical locations with opening hours, notices, images, multi-language support
- **Security**: Argon2id passwords, AES-256-GCM encryption for PII, rate limiting, CORS

## Tech Stack

| Layer | Technology |
|-------|------------|
| Framework | Flask 3, SQLAlchemy 2.x |
| Database | PostgreSQL 15+ (SQLite for dev) |
| Auth | Flask-JWT-Extended, Argon2id |
| Encryption | cryptography (AES-256-GCM) |
| Email | Flask-Mail |
| Migrations | Custom migrations module |

## Quick Start

### Prerequisites
- Python 3.11+
- PostgreSQL 15+ (or SQLite for development)

### 1. Database Setup
```bash
cd database
chmod +x setup_db.sh
./setup_db.sh              # Interactive first run (creates .env)
# Creates: webshop database, 27 tables, seed data (sl/en languages)
```

### 2. Backend Setup
```bash
cd ../backend
chmod +x setup_env.sh
./setup_env.sh             # Interactive .env creation
# OR manually:
cp .env.example .env
# Edit .env with your values

pip install -r requirements.txt
```

### 3. Run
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
curl http://localhost:3000/health
# {"status": "healthy"}

curl http://localhost:3000/
# {"name": "Bookstore API", "version": "1.0.0", ...}
```

## Configuration

### Required Environment Variables (.env)
```bash
# Application
FLASK_ENV=development
DEBUG=true
SECRET_KEY=your-flask-secret-key          # openssl rand -base64 32
JWT_SECRET_KEY=your-jwt-secret-key        # openssl rand -base64 32

# Database
DB_HOST=localhost
DB_PORT=5432
DB_NAME=webshop
DB_USER=postgres
DB_PASSWORD=your-password

# Encryption (AES-256-GCM for PII)
ENCRYPTION_KEY=base64-encoded-32-byte-key # openssl rand -base64 32

# Email (Flask-Mail)
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=true
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password           # Gmail: use App Password!
MAIL_DEFAULT_SENDER=noreply@bookstore.com
```

### Generate Keys
```bash
openssl rand -base64 32  # Run 3 times for SECRET_KEY, JWT_SECRET_KEY, ENCRYPTION_KEY
```

## API Endpoints

| Blueprint | Prefix | Description |
|-----------|--------|-------------|
| `auth` | `/auth` | Register, login, profile, addresses, passwords |
| `books` | `/api/books` | Catalogue, categories, publishers, reviews |
| `stores` | `/api/stores` | Locations, hours, notices |

### Authentication
```
POST   /auth/register           # Register new user
POST   /auth/login              # Login, returns access+refresh tokens
POST   /auth/refresh            # Refresh access token
POST   /auth/logout             # Logout
GET    /auth/profile            # Get current user profile
PUT    /auth/profile            # Update private data
GET    /auth/addresses          # List saved addresses
POST   /auth/addresses          # Add address
PUT    /auth/addresses/<id>     # Update address
DELETE /auth/addresses/<id>     # Delete address
POST   /auth/forgot-password    # Request reset email
POST   /auth/reset-password     # Reset with token
POST   /auth/change-password    # Change password (authenticated)
```

### Books
```
GET    /api/books               # List with filters, pagination
GET    /api/books/<id>          # Get by ID
GET    /api/books/isbn/<isbn>   # Get by ISBN
GET    /api/books/sku/<sku>     # Get by SKU
POST   /api/books               # Create (admin)
PUT    /api/books/<id>          # Update (admin)
DELETE /api/books/<id>          # Soft delete (admin)
GET    /api/books/categories    # List categories
POST   /api/books/categories    # Create category (admin)
GET    /api/books/publishers    # List publishers
GET    /api/books/suppliers     # List suppliers
GET    /api/books/<id>/reviews  # Get reviews
POST   /api/books/<id>/reviews  # Create review
PUT    /api/books/<id>/reviews/<rid>  # Update own review
DELETE /api/books/<id>/reviews/<rid>  # Delete own review
```

### Stores
```
GET    /api/stores              # List with geo search
GET    /api/stores/<id>         # Get by ID
GET    /api/stores/code/<code>  # Get by code
POST   /api/stores              # Create (admin)
PUT    /api/stores/<id>         # Update (admin)
DELETE /api/stores/<id>         # Soft delete (admin)
GET    /api/stores/<id>/hours   # Opening hours
POST   /api/stores/<id>/hours   # Add hours (admin)
GET    /api/stores/<id>/notices # Active notices
POST   /api/stores/<id>/notices # Create notice (admin)
```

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

## Database

27 tables across 4 domains:

| Domain | Tables |
|--------|--------|
| Identity & Auth | users, user_credentials, user_private_data, user_addresses, password_reset_tokens |
| Catalogue | languages, publishers, suppliers, categories, books, book_translations, book_images, book_image_translations |
| Commerce | reviews, carts, cart_items, orders, order_items, order_contact_data, order_addresses |
| Stores | stores, store_translations, store_opening_hours, store_notices, store_notice_translations, store_images, store_image_translations |

Run setup: `cd database && ./setup_db.sh`

## Development

```bash
# Install deps
pip install -r requirements.txt

# Run tests
export FLASK_ENV=testing
pytest -v

# With coverage
pytest --cov=. --cov-report=html
```

## Deployment

### Production (systemd + Nginx)
```bash
# See docs/deployment/production.md for full guide
# Gunicorn service + Nginx reverse proxy + SSL (Let's Encrypt)
```

### Docker
```bash
# See docs/deployment/docker.md
docker-compose up -d
```

## Documentation

| Topic | File |
|-------|------|
| API Reference | `docs/api/` |
| Database Schema | `docs/database/schema.md` |
| Relationships | `docs/database/relationships.md` |
| Local Setup | `docs/development/setup.md` |
| Environment Config | `docs/development/env-config.md` |
| Testing | `docs/development/testing.md` |
| Production Deploy | `docs/deployment/production.md` |
| Docker | `docs/deployment/docker.md` |

## License

University project - internal use only.
