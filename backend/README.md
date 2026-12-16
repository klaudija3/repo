# Bookstore Backend

> **REPO_DIR**: The directory where you cloned the git repository. Replace `$REPO_DIR` with your actual path (e.g., `/home/yourname/Documents/RPO/devrepo`) or export it: `export REPO_DIR=/path/to/devrepo`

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
| Database | PostgreSQL 15+ (SQLite for dev/testing) |
| Auth | Flask-JWT-Extended, Argon2id |
| Encryption | cryptography (AES-256-GCM) |
| Email | Flask-Mail |
| Migrations | Alembic |

---

## Table of Contents

1. [Quick Start (Linux/Debian)](#quick-start-linuxdebian)
2. [Other Platforms](#other-platforms)
3. [Configuration](#configuration)
4. [API Endpoints](#api-endpoints)
5. [Project Structure](#project-structure)
6. [Database](#database)
7. [Testing](#testing)
8. [Deployment](#deployment)

---

## Quick Start (Linux/Debian)

### Prerequisites

- Python 3.11+
- PostgreSQL 15+
- `libpq-dev`, `python3-dev`, `build-essential` (for building Python packages)

### Step 1: Install System Dependencies

```bash
sudo apt update
sudo apt install -y libpq-dev python3-dev build-essential postgresql postgresql-contrib
```

### Step 2: Set Up the Database

```bash
cd $REPO_DIR/database
chmod +x setup_db.sh
./setup_db.sh --install-pg --non-interactive
```

This creates the `webshop` database, runs the schema (27 tables + 25+ languages), and saves connection info to `.db_config`.

### Step 3: Import Seed Data (Optional)

```bash
./setup_and_import.sh --non-interactive
```

This generates and imports 1000+ books with EN/SI translations, publishers, suppliers, and categories.

### Step 4: Backend Setup

```bash
cd $REPO_DIR/backend
chmod +x setup_env.sh
./setup_env.sh
# OR manually:
cp .env.example .env
# Edit .env with your database credentials from database/.db_config
```

### Step 5: Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Run the Backend

```bash
# Development
export FLASK_ENV=development
python3 app.py
# Starts on http://localhost:3000

# Production (with Gunicorn)
export FLASK_ENV=production
gunicorn -w 4 -b 0.0.0.0:3000 "app:create_app('production')"
```

### Step 7: Verify

```bash
curl http://localhost:3000/health
# {"status": "healthy"}

curl http://localhost:3000/
# {"name": "Bookstore API", "version": "1.0.0", ...}
```

---

## Other Platforms

Platform-specific setup guides are in the `docs/` directory:

| Platform | Guide |
|----------|-------|
| Linux (Debian/Ubuntu) | `docs/setup/debian.md` |
| Linux (Arch) | `docs/setup/arch.md` |
| Linux (Fedora/RHEL) | `docs/setup/fedora.md` |
| Linux (openSUSE/SUSE) | `docs/setup/suse.md` |
| macOS | `docs/setup/macos.md` |
| Windows | `docs/setup/windows.md` |

---

## Configuration

### Required Environment Variables (`.env`)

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

---

## API Endpoints

| Blueprint | Prefix | Description |
|-----------|--------|-------------|
| `auth` | `/auth` | Register, login, profile, addresses, passwords |
| `books` | `/api/books` | Catalogue, categories, publishers, reviews |
| `cart` | `/api/cart` | Shopping cart operations |
| `checkout` | `/api/checkout` | Quote calculation, order submission |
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

### Cart

```
GET    /api/cart                # Get current user's cart
POST   /api/cart/items          # Add item to cart
PUT    /api/cart/items/<id>     # Update item quantity
DELETE /api/cart/items/<id>     # Remove item from cart
DELETE /api/cart                # Clear cart
```

### Checkout

```
POST   /api/checkout/quote      # Calculate quote (subtotal, tax, shipping, total)
POST   /api/checkout/orders     # Submit order (guest or authenticated)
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

---

## Project Structure

```
backend/
├── app.py                 # Flask factory, middleware, blueprints
├── config.py              # Config classes (dev/prod/test)
├── database.py            # SQLAlchemy engine/session
├── utils.py               # Validators, decorators
├── email_service.py       # Email verification, password reset
├── alembic.ini            # Alembic migration configuration
├── migrations/            # Alembic migration versions
│   ├── env.py             # Alembic environment
│   └── versions/          # Migration revision files
├── models/                # SQLAlchemy models
│   ├── __init__.py        # Model exports
│   ├── base.py            # SQLAlchemy Base + mixins
│   ├── identity.py        # User, credentials, private data
│   ├── catalogue.py       # Book, publisher, category, languages
│   ├── commerce.py        # Review, cart, order
│   └── stores.py          # Store, hours, notices
├── routes/                # API blueprints
│   ├── __init__.py        # Blueprint registration
│   ├── auth.py            # /auth
│   ├── books.py           # /api/books
│   ├── cart.py            # /api/cart
│   ├── checkout.py        # /api/checkout
│   └── stores.py          # /api/stores
├── services/              # Business logic
│   ├── auth_service.py    # Auth + encryption
│   ├── book_service.py    # Book operations
│   ├── cart_service.py    # Cart operations
│   ├── checkout_service.py # Checkout + order creation
│   ├── encryption.py      # AES-256-GCM encryption
│   └── store_service.py   # Store operations
├── tests/                 # pytest test suite
│   ├── conftest.py        # pytest fixtures
│   ├── test_auth.py       # Auth endpoint tests
│   ├── test_books.py      # Book endpoint tests
│   └── test_cart.py       # Cart endpoint tests
├── docs/                  # Documentation
├── setup_env.sh           # Interactive .env wizard
├── requirements.txt       # Production dependencies
├── requirements-test.txt  # Test dependencies
└── .env.example           # Example environment file
```

---

## Database

27 core tables across 4 domains:

| Domain | Tables |
|--------|--------|
| Identity & Auth | users, user_credentials, user_private_data, user_addresses, password_reset_tokens |
| Catalogue | languages (25+), publishers, suppliers, categories, books, book_translations, book_images, book_image_translations, book_specifications |
| Commerce | reviews, carts, cart_items, orders, order_items, order_contact_data, order_addresses |
| Stores | stores, store_translations, store_opening_hours, store_notices, store_notice_translations, store_images, store_image_translations |

Database setup: `cd $REPO_DIR/database && ./setup_db.sh`

---

## Testing

```bash
# Install test dependencies
pip install -r requirements-test.txt

# Run tests
export FLASK_ENV=testing
python -m pytest tests/ -v

# With coverage
python -m pytest tests/ --cov=. --cov-report=html
```

---

## Deployment

### Production (systemd + Nginx)

See `docs/deployment/production.md` for full guide:
- Gunicorn service + Nginx reverse proxy + SSL (Let's Encrypt)

### Docker

See `docs/deployment/docker.md`:
```bash
docker-compose up -d
```

---

## Troubleshooting

### psycopg2 build fails

If you see `fatal error: pg_config.h: No such file or directory`:

```bash
# Debian/Ubuntu
sudo apt update
sudo apt install -y libpq-dev python3-dev build-essential

# Then use psycopg2-binary (already in requirements.txt)
pip install -r requirements.txt
```

### ProductionConfig TESTING error

If Gunicorn fails with `AttributeError: type object 'ProductionConfig' has no attribute 'TESTING'`:

This has been fixed - `TESTING = False` is now defined in the base `Config` class.

### Duplicate key errors on import

The import script (`import_books.py`) now truncates tables before importing, making it safe to re-run:

```bash
./setup_and_import.sh --non-interactive
```

---

## License

University project - internal use only.