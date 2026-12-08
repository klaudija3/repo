# Backend Documentation

This directory contains detailed documentation for the Bookstore Flask backend.

## Documentation Structure

```
docs/
├── api/                    # API endpoint documentation
│   ├── auth.md             # Authentication endpoints (/auth)
│   ├── books.md            # Book catalogue endpoints (/api/books)
│   └── stores.md           # Store endpoints (/api/stores)
├── database/               # Database documentation
│   ├── schema.md           # Table descriptions & columns
│   └── relationships.md    # ER diagram & relationships
├── development/            # Development guides
│   ├── setup.md            # Local development setup
│   ├── env-config.md       # Environment configuration
│   └── testing.md          # Testing guide
└── deployment/             # Deployment guides
    ├── docker.md           # Docker setup
    └── production.md       # Production deployment
```

## Quick Links

| Topic | Document |
|-------|----------|
| Authentication API | [api/auth.md](api/auth.md) |
| Books API | [api/books.md](api/books.md) |
| Stores API | [api/stores.md](api/stores.md) |
| Database Schema | [database/schema.md](database/schema.md) |
| Local Setup | [development/setup.md](development/setup.md) |
| Environment Config | [development/env-config.md](development/env-config.md) |
| Production Deploy | [deployment/production.md](deployment/production.md) |

## API Overview

| Blueprint | Prefix | Description |
|-----------|--------|-------------|
| auth | `/auth` | Registration, login, profile, addresses |
| books | `/api/books` | Catalogue, categories, publishers, reviews |
| stores | `/api/stores` | Locations, hours, notices |

All protected routes require: `Authorization: Bearer <access_token>`