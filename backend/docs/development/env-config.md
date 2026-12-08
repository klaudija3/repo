# Environment Configuration

Complete reference for all environment variables in `.env`.

## Application

| Variable | Default | Description |
|----------|---------|-------------|
| `FLASK_ENV` | `development` | `development`, `production`, `testing` |
| `DEBUG` | `true` | Debug mode (never `true` in production!) |
| `SECRET_KEY` | *required* | Flask session/CSRF secret. Generate: `openssl rand -base64 32` |

## JWT Authentication

| Variable | Default | Description |
|----------|---------|-------------|
| `JWT_SECRET_KEY` | *required* | JWT signing key. Generate: `openssl rand -base64 32` |
| `ACCESS_TOKEN_EXPIRES` | `1800` | Access token TTL in seconds (30 min) |
| `REFRESH_TOKEN_EXPIRES` | `604800` | Refresh token TTL in seconds (7 days) |

## Database (PostgreSQL)

| Variable | Default | Description |
|----------|---------|-------------|
| `DB_HOST` | `localhost` | Database host |
| `DB_PORT` | `5432` | Database port |
| `DB_NAME` | `webshop` | Database name |
| `DB_USER` | `postgres` | Database user |
| `DB_PASSWORD` | *required* | Database password |
| `DB_POOL_SIZE` | `20` | SQLAlchemy pool size |
| `DB_MAX_OVERFLOW` | `40` | Max overflow connections |

## Encryption (AES-256-GCM)

| Variable | Default | Description |
|----------|---------|-------------|
| `ENCRYPTION_KEY` | *required* | Base64-encoded 32-byte key. Generate: `openssl rand -base64 32` |
| `ENCRYPTION_KEY_VERSION` | `1` | Key version for rotation |

> Used for: user private data, addresses, order contact, order addresses

## Security

| Variable | Default | Description |
|----------|---------|-------------|
| `ALLOWED_ORIGINS` | `http://localhost:3000` | CORS origins (comma-separated) |
| `SENTRY_DSN` | *(optional)* | Sentry error tracking DSN |
| `RATE_LIMIT_LOGIN` | `5 per minute` | Flask-Limiter syntax |
| `RATE_LIMIT_REGISTER` | `3 per hour` | Flask-Limiter syntax |
| `RATE_LIMIT_API` | `100 per hour` | Flask-Limiter syntax |
| `RATE_LIMIT_STORAGE_URL` | `memory://` | Redis URL for distributed limiting |
| `MAX_LOGIN_ATTEMPTS` | `5` | Failed attempts before lockout |
| `LOCKOUT_DURATION` | `900` | Lockout seconds (15 min) |

## Password Requirements

| Variable | Default | Description |
|----------|---------|-------------|
| `MIN_PASSWORD_LENGTH` | `10` | Minimum password length |
| `REQUIRE_UPPERCASE` | `true` | Require A-Z |
| `REQUIRE_NUMBERS` | `true` | Require 0-9 |
| `REQUIRE_SPECIAL_CHARS` | `true` | Require !@#$%^&*() |

## Logging

| Variable | Default | Description |
|----------|---------|-------------|
| `LOG_LEVEL` | `INFO` | DEBUG, INFO, WARNING, ERROR, CRITICAL |

## Email (Flask-Mail)

| Variable | Default | Description |
|----------|---------|-------------|
| `MAIL_SERVER` | `smtp.gmail.com` | SMTP hostname |
| `MAIL_PORT` | `587` | SMTP port (587=TLS, 465=SSL) |
| `MAIL_USE_TLS` | `true` | Use STARTTLS (port 587) |
| `MAIL_USE_SSL` | `false` | Use SSL/SMTPS (port 465) |
| `MAIL_USERNAME` | *required* | SMTP username (email) |
| `MAIL_PASSWORD` | *required* | SMTP password (app password!) |
| `MAIL_DEFAULT_SENDER` | `noreply@bookstore.com` | From address |
| `EMAIL_VERIFICATION_EXPIRES` | `86400` | Verify token TTL (24h) |
| `PASSWORD_RESET_EXPIRES` | `3600` | Reset token TTL (1h) |

> **Gmail**: Use App Password (not regular password). Enable 2FA first.

## Frontend

| Variable | Default | Description |
|----------|---------|-------------|
| `FRONTEND_URL` | `http://localhost:3000` | For email links |

## Pagination

| Variable | Default | Description |
|----------|---------|-------------|
| `DEFAULT_PAGE_SIZE` | `20` | Default items per page |
| `MAX_PAGE_SIZE` | `100` | Max allowed page_size |

---

## Configuration by Environment

### Development (.env)
```bash
FLASK_ENV=development
DEBUG=true
DB_HOST=localhost
DB_PASSWORD=devpass
MAIL_SERVER=smtp.gmail.com
MAIL_USERNAME=dev@bookstore.com
MAIL_PASSWORD=app-password
```

### Production
```bash
FLASK_ENV=production
DEBUG=false
SECRET_KEY=production-secret-from-vault
JWT_SECRET_KEY=production-jwt-from-vault
DB_HOST=prod-db.internal
DB_PASSWORD=from-secrets-manager
ENCRYPTION_KEY=from-secrets-manager
MAIL_SERVER=smtp.sendgrid.net
MAIL_USERNAME=apikey
MAIL_PASSWORD=sendgrid-api-key
SENTRY_DSN=https://xxx@sentry.io/xxx
RATE_LIMIT_STORAGE_URL=redis://redis:6379/0
LOG_LEVEL=WARNING
```

### Testing
```bash
FLASK_ENV=testing
DEBUG=false
TESTING=true
JWT_SECRET_KEY=test-secret-key
ENCRYPTION_KEY=dGVzdC1lbmNyeXB0aW9uLWtleS1mb3ItdGVzdGluZw==
DB_NAME=webshop_test
MAIL_SERVER=localhost
MAIL_PORT=1025
MAIL_USE_TLS=false
```

---

## Validation Checklist

Before deploying, verify:

- [ ] `SECRET_KEY` is 32+ random bytes
- [ ] `JWT_SECRET_KEY` is 32+ random bytes
- [ ] `ENCRYPTION_KEY` is base64-encoded 32 bytes
- [ ] `DB_PASSWORD` is strong
- [ ] `MAIL_PASSWORD` is app password (not regular)
- [ ] `ALLOWED_ORIGINS` matches frontend domain
- [ ] `FRONTEND_URL` matches frontend domain
- [ ] `DEBUG=false` in production
- [ ] `SENTRY_DSN` configured for production
- [ ] `RATE_LIMIT_STORAGE_URL` uses Redis in production