# Database Schema Documentation

## Overview

PostgreSQL database with 27 tables organized in 4 domains. Schema defined in `schema.sql`.

## Table Summary

| Domain | Tables |
|--------|--------|
| **Identity & Auth** | users, user_credentials, user_private_data, user_addresses, password_reset_tokens |
| **Catalogue** | languages, publishers, suppliers, categories, books, book_translations, book_images, book_image_translations |
| **Commerce** | reviews, carts, cart_items, orders, order_items, order_contact_data, order_addresses |
| **Stores** | stores, store_translations, store_opening_hours, store_notices, store_notice_translations, store_images, store_image_translations |

---

## Identity & Authentication

### users
Main user account record.

| Column | Type | Constraints |
|--------|------|-------------|
| id | BIGINT IDENTITY | PK |
| email | VARCHAR(320) | NOT NULL, UNIQUE (case-insensitive) |
| role | VARCHAR(20) | NOT NULL DEFAULT 'customer' |
| is_active | BOOLEAN | NOT NULL DEFAULT TRUE |
| email_verified_at | TIMESTAMPTZ | NULLABLE |
| created_at | TIMESTAMPTZ | NOT NULL DEFAULT NOW() |
| updated_at | TIMESTAMPTZ | NOT NULL DEFAULT NOW() |

**Indexes:** Unique on LOWER(email)

---

### user_credentials
Password credentials (separate from main account).

| Column | Type | Constraints |
|--------|------|-------------|
| user_id | BIGINT | PK, FK → users.id ON DELETE CASCADE |
| password_hash | VARCHAR(255) | NOT NULL |
| password_changed_at | TIMESTAMPTZ | NOT NULL DEFAULT NOW() |
| created_at | TIMESTAMPTZ | NOT NULL DEFAULT NOW() |

---

### user_private_data
Encrypted private profile data (name, phone, etc.).

| Column | Type | Constraints |
|--------|------|-------------|
| user_id | BIGINT | PK, FK → users.id ON DELETE CASCADE |
| encrypted_payload | BYTEA | NOT NULL |
| nonce | BYTEA | NOT NULL (12 bytes) |
| key_version | SMALLINT | NOT NULL |
| updated_at | TIMESTAMPTZ | NOT NULL DEFAULT NOW() |

> AES-256-GCM encrypted. Decrypt in application layer only.

---

### user_addresses
Encrypted saved addresses.

| Column | Type | Constraints |
|--------|------|-------------|
| id | BIGINT IDENTITY | PK |
| user_id | BIGINT | FK → users.id ON DELETE CASCADE |
| label | VARCHAR(50) | NULLABLE |
| encrypted_payload | BYTEA | NOT NULL |
| nonce | BYTEA | NOT NULL (12 bytes) |
| key_version | SMALLINT | NOT NULL |
| is_default_shipping | BOOLEAN | NOT NULL DEFAULT FALSE |
| is_default_billing | BOOLEAN | NOT NULL DEFAULT FALSE |
| created_at | TIMESTAMPTZ | NOT NULL DEFAULT NOW() |
| updated_at | TIMESTAMPTZ | NOT NULL DEFAULT NOW() |

**Indexes:** Partial unique on user_id WHERE is_default_shipping/billing = TRUE

---

### password_reset_tokens
Single-use password reset tokens.

| Column | Type | Constraints |
|--------|------|-------------|
| id | BIGINT IDENTITY | PK |
| user_id | BIGINT | FK → users.id ON DELETE CASCADE |
| token_hash | VARCHAR(255) | NOT NULL, UNIQUE |
| expires_at | TIMESTAMPTZ | NOT NULL |
| used_at | TIMESTAMPTZ | NULLABLE |
| created_at | TIMESTAMPTZ | NOT NULL DEFAULT NOW() |

---

## Catalogue

### languages
Supported languages.

| Column | Type | Constraints |
|--------|------|-------------|
| code | VARCHAR(10) | PK |
| name | VARCHAR(50) | NOT NULL |
| is_active | BOOLEAN | NOT NULL DEFAULT TRUE |

**Seed:** sl (Slovenian), en (English)

---

### publishers
Book publishers.

| Column | Type | Constraints |
|--------|------|-------------|
| id | BIGINT IDENTITY | PK |
| name | VARCHAR(200) | NOT NULL, UNIQUE |
| website | VARCHAR(2048) | NULLABLE |
| created_at | TIMESTAMPTZ | NOT NULL DEFAULT NOW() |

---

### suppliers
Book suppliers/distributors.

| Column | Type | Constraints |
|--------|------|-------------|
| id | BIGINT IDENTITY | PK |
| name | VARCHAR(200) | NOT NULL |
| website | VARCHAR(2048) | NULLABLE |
| created_at | TIMESTAMPTZ | NOT NULL DEFAULT NOW() |

---

### categories
Hierarchical book categories.

| Column | Type | Constraints |
|--------|------|-------------|
| id | BIGINT IDENTITY | PK |
| name | VARCHAR(100) | NOT NULL, UNIQUE |
| parent_id | BIGINT | FK → categories.id ON DELETE SET NULL |
| created_at | TIMESTAMPTZ | NOT NULL DEFAULT NOW() |

---

### books
Core book record.

| Column | Type | Constraints |
|--------|------|-------------|
| id | BIGINT IDENTITY | PK |
| isbn | VARCHAR(13) | NOT NULL, UNIQUE |
| sku | VARCHAR(100) | NOT NULL, UNIQUE |
| title | VARCHAR(500) | NOT NULL |
| author | VARCHAR(300) | NOT NULL |
| edition | VARCHAR(50) | NULLABLE |
| publisher_id | BIGINT | FK → publishers.id ON DELETE SET NULL |
| supplier_id | BIGINT | FK → suppliers.id ON DELETE SET NULL |
| category_id | BIGINT | FK → categories.id ON DELETE SET NULL |
| publication_year | SMALLINT | CHECK (1000-2100) |
| pages | INTEGER | CHECK (>0) |
| format | VARCHAR(30) | CHECK (IN: hardcover, paperback, ebook, audiobook, other) |
| language_code | VARCHAR(10) | FK → languages.code ON DELETE SET NULL |
| price_cents | BIGINT | NOT NULL, CHECK (>=0) |
| currency | CHAR(3) | NOT NULL DEFAULT 'EUR' |
| stock_quantity | INTEGER | NOT NULL DEFAULT 0, CHECK (>=0) |
| weight_grams | INTEGER | CHECK (>0) |
| dimensions | VARCHAR(50) | NULLABLE |
| description | TEXT | NULLABLE |
| is_active | BOOLEAN | NOT NULL DEFAULT TRUE |
| created_at | TIMESTAMPTZ | NOT NULL DEFAULT NOW() |
| updated_at | TIMESTAMPTZ | NOT NULL DEFAULT NOW() |

---

### book_translations
Multi-language titles/descriptions.

| Column | Type | Constraints |
|--------|------|-------------|
| id | BIGINT IDENTITY | PK |
| book_id | BIGINT | FK → books.id ON DELETE CASCADE |
| language_code | VARCHAR(10) | FK → languages.code ON DELETE RESTRICT |
| title | VARCHAR(500) | NOT NULL |
| description | TEXT | NULLABLE |

**Constraint:** UNIQUE (book_id, language_code)

---

### book_images
Book cover images.

| Column | Type | Constraints |
|--------|------|-------------|
| id | BIGINT IDENTITY | PK |
| book_id | BIGINT | FK → books.id ON DELETE CASCADE |
| image_path | VARCHAR(2048) | NOT NULL |
| display_order | INTEGER | NOT NULL DEFAULT 0 |
| is_primary | BOOLEAN | NOT NULL DEFAULT FALSE |
| created_at | TIMESTAMPTZ | NOT NULL DEFAULT NOW() |

**Constraint:** Partial unique on book_id WHERE is_primary = TRUE

---

### book_image_translations
Image alt text translations.

| Column | Type | Constraints |
|--------|------|-------------|
| image_id | BIGINT | FK → book_images.id ON DELETE CASCADE (PK part) |
| language_code | VARCHAR(10) | FK → languages.code ON DELETE RESTRICT (PK part) |
| alt_text | VARCHAR(500) | NOT NULL |

**PK:** (image_id, language_code)

---

## Commerce

### reviews
User book reviews.

| Column | Type | Constraints |
|--------|------|-------------|
| id | BIGINT IDENTITY | PK |
| user_id | BIGINT | FK → users.id ON DELETE CASCADE |
| book_id | BIGINT | FK → books.id ON DELETE CASCADE |
| rating | SMALLINT | NOT NULL, CHECK (1-5) |
| title | VARCHAR(200) | NULLABLE |
| comment | TEXT | NULLABLE |
| created_at | TIMESTAMPTZ | NOT NULL DEFAULT NOW() |
| updated_at | TIMESTAMPTZ | NOT NULL DEFAULT NOW() |

**Constraint:** UNIQUE (user_id, book_id)

---

### carts
User shopping carts.

| Column | Type | Constraints |
|--------|------|-------------|
| id | BIGINT IDENTITY | PK |
| user_id | BIGINT | FK → users.id ON DELETE CASCADE, UNIQUE |
| created_at | TIMESTAMPTZ | NOT NULL DEFAULT NOW() |
| updated_at | TIMESTAMPTZ | NOT NULL DEFAULT NOW() |

---

### cart_items
Items in cart.

| Column | Type | Constraints |
|--------|------|-------------|
| id | BIGINT IDENTITY | PK |
| cart_id | BIGINT | FK → carts.id ON DELETE CASCADE |
| book_id | BIGINT | FK → books.id ON DELETE CASCADE |
| quantity | INTEGER | NOT NULL, CHECK (>0) |
| added_at | TIMESTAMPTZ | NOT NULL DEFAULT NOW() |

**Constraint:** UNIQUE (cart_id, book_id)

---

### orders
Customer orders.

| Column | Type | Constraints |
|--------|------|-------------|
| id | BIGINT IDENTITY | PK |
| order_number | VARCHAR(50) | NOT NULL, UNIQUE |
| user_id | BIGINT | FK → users.id ON DELETE SET NULL |
| status | VARCHAR(30) | NOT NULL DEFAULT 'pending', CHECK (IN: pending, confirmed, processing, shipped, completed, cancelled) |
| delivery_method | VARCHAR(50) | NOT NULL |
| payment_method | VARCHAR(50) | NULLABLE |
| currency | CHAR(3) | NOT NULL DEFAULT 'EUR' |
| subtotal_cents | BIGINT | NOT NULL, CHECK (>=0) |
| tax_cents | BIGINT | NOT NULL, CHECK (>=0) |
| shipping_cents | BIGINT | NOT NULL, CHECK (>=0) |
| total_cents | BIGINT | NOT NULL, CHECK (>=0) |
| created_at | TIMESTAMPTZ | NOT NULL DEFAULT NOW() |
| updated_at | TIMESTAMPTZ | NOT NULL DEFAULT NOW() |

**Constraint:** total_cents = subtotal_cents + tax_cents + shipping_cents

---

### order_items
Order line items with price snapshots.

| Column | Type | Constraints |
|--------|------|-------------|
| id | BIGINT IDENTITY | PK |
| order_id | BIGINT | FK → orders.id ON DELETE CASCADE |
| book_id | BIGINT | FK → books.id ON DELETE SET NULL |
| isbn_snapshot | VARCHAR(13) | NOT NULL |
| title_snapshot | VARCHAR(500) | NOT NULL |
| author_snapshot | VARCHAR(300) | NOT NULL |
| quantity | INTEGER | NOT NULL, CHECK (>0) |
| unit_price_cents | BIGINT | NOT NULL, CHECK (>=0) |
| tax_rate_bps | INTEGER | NOT NULL, CHECK (0-10000) |
| line_subtotal_cents | BIGINT | NOT NULL, CHECK (>=0) |
| line_tax_cents | BIGINT | NOT NULL, CHECK (>=0) |
| line_total_cents | BIGINT | NOT NULL, CHECK (>=0) |

**Constraint:** line_total_cents = line_subtotal_cents + line_tax_cents

---

### order_contact_data
Encrypted contact snapshot per order.

| Column | Type | Constraints |
|--------|------|-------------|
| order_id | BIGINT | PK, FK → orders.id ON DELETE CASCADE |
| encrypted_payload | BYTEA | NOT NULL |
| nonce | BYTEA | NOT NULL (12 bytes) |
| key_version | SMALLINT | NOT NULL |

---

### order_addresses
Encrypted address snapshots (shipping/billing).

| Column | Type | Constraints |
|--------|------|-------------|
| id | BIGINT IDENTITY | PK |
| order_id | BIGINT | FK → orders.id ON DELETE CASCADE |
| address_type | VARCHAR(20) | NOT NULL, CHECK (IN: shipping, billing) |
| encrypted_payload | BYTEA | NOT NULL |
| nonce | BYTEA | NOT NULL (12 bytes) |
| key_version | SMALLINT | NOT NULL |
| created_at | TIMESTAMPTZ | NOT NULL DEFAULT NOW() |

**Constraint:** UNIQUE (order_id, address_type)

---

## Stores

### stores
Physical store locations.

| Column | Type | Constraints |
|--------|------|-------------|
| id | BIGINT IDENTITY | PK |
| code | VARCHAR(50) | NOT NULL, UNIQUE |
| phone | VARCHAR(30) | NULLABLE |
| latitude | NUMERIC(9,6) | NOT NULL, CHECK (-90 to 90) |
| longitude | NUMERIC(9,6) | NOT NULL, CHECK (-180 to 180) |
| timezone | VARCHAR(64) | NOT NULL DEFAULT 'Europe/Ljubljana' |
| is_active | BOOLEAN | NOT NULL DEFAULT TRUE |
| created_at | TIMESTAMPTZ | NOT NULL DEFAULT NOW() |

---

### store_translations
Multi-language store info.

| Column | Type | Constraints |
|--------|------|-------------|
| store_id | BIGINT | FK → stores.id ON DELETE CASCADE (PK part) |
| language_code | VARCHAR(10) | FK → languages.code ON DELETE RESTRICT (PK part) |
| name | VARCHAR(200) | NOT NULL |
| address | TEXT | NOT NULL |
| description | TEXT | NULLABLE |

**PK:** (store_id, language_code)

---

### store_opening_hours
Weekly opening hours.

| Column | Type | Constraints |
|--------|------|-------------|
| id | BIGINT IDENTITY | PK |
| store_id | BIGINT | FK → stores.id ON DELETE CASCADE |
| weekday | SMALLINT | NOT NULL, CHECK (0-6) |
| opens_at | TIME | NOT NULL |
| closes_at | TIME | NOT NULL |
| display_order | SMALLINT | NOT NULL DEFAULT 0 |

**Constraint:** closes_at > opens_at

> Weekday: 0=Monday, 6=Sunday. Multiple intervals per day allowed.

---

### store_notices
Store announcements.

| Column | Type | Constraints |
|--------|------|-------------|
| id | BIGINT IDENTITY | PK |
| store_id | BIGINT | FK → stores.id ON DELETE CASCADE |
| starts_at | TIMESTAMPTZ | NOT NULL |
| ends_at | TIMESTAMPTZ | NULLABLE |
| is_active | BOOLEAN | NOT NULL DEFAULT TRUE |
| created_at | TIMESTAMPTZ | NOT NULL DEFAULT NOW() |

**Constraint:** ends_at IS NULL OR ends_at > starts_at

---

### store_notice_translations
Notice translations.

| Column | Type | Constraints |
|--------|------|-------------|
| notice_id | BIGINT | FK → store_notices.id ON DELETE CASCADE (PK part) |
| language_code | VARCHAR(10) | FK → languages.code ON DELETE RESTRICT (PK part) |
| title | VARCHAR(200) | NOT NULL |
| message | TEXT | NOT NULL |

**PK:** (notice_id, language_code)

---

### store_images
Store images.

| Column | Type | Constraints |
|--------|------|-------------|
| id | BIGINT IDENTITY | PK |
| store_id | BIGINT | FK → stores.id ON DELETE CASCADE |
| image_path | VARCHAR(2048) | NOT NULL |
| display_order | INTEGER | NOT NULL DEFAULT 0 |
| is_primary | BOOLEAN | NOT NULL DEFAULT FALSE |
| created_at | TIMESTAMPTZ | NOT NULL DEFAULT NOW() |

**Constraint:** Partial unique on store_id WHERE is_primary = TRUE

---

### store_image_translations
Image alt text translations.

| Column | Type | Constraints |
|--------|------|-------------|
| image_id | BIGINT | FK → store_images.id ON DELETE CASCADE (PK part) |
| language_code | VARCHAR(10) | FK → languages.code ON DELETE RESTRICT (PK part) |
| alt_text | VARCHAR(500) | NOT NULL |

**PK:** (image_id, language_code)

---

## Conventions

| Aspect | Standard |
|--------|----------|
| Primary Keys | BIGINT GENERATED ALWAYS AS IDENTITY |
| Timestamps | TIMESTAMPTZ (UTC) |
| Money | BIGINT cents (EUR 39.99 = 3999) |
| Encrypted Data | BYTEA with nonce + key_version |
| Soft Deletes | is_active BOOLEAN (preferred over DELETE) |
| FK Actions | CASCADE for owned, SET NULL for references |
| Languages | ISO 639-1 codes (en, sl) |