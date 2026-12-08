# Database Relationships & ER Diagram

## Entity Relationship Overview

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              IDENTITY & AUTH                                    │
├─────────────────────────────────────────────────────────────────────────────────┤
│  users ──────┬──── user_credentials (1:1)                                        │
│       │      ├──── user_private_data (1:1)                                       │
│       │      ├──── user_addresses (1:N)                                          │
│       │      └──── password_reset_tokens (1:N)                                   │
│       │                                                                      │
│       │      ┌──── carts (1:1) ──── cart_items (1:N) ──── books (N:1)          │
│       └──────┤                                                                  │
│              └──── orders (1:N) ────┬──── order_items (1:N) ──── books (N:1)   │
│                                      │                                          │
│                                      ├──── order_contact_data (1:1)             │
│                                      └──── order_addresses (1:N)                │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────────┐
│                              CATALOGUE                                          │
├─────────────────────────────────────────────────────────────────────────────────┤
│  languages ──┬── book_translations (N:1) ── books (N:1) ── book_images (1:N)  │
│              │           │                      │     │                        │
│              │           │                      │     └── book_image_translations│
│              │           │                      │                                │
│              │           └── reviews (N:1) ──── users (1:N)                      │
│              │                                                                    │
│              ├── categories (1:N) ──── books (N:1)                              │
│              │                                                                    │
│              ├── publishers (1:N) ──── books (N:1)                               │
│              │                                                                    │
│              └── suppliers (1:N) ──── books (N:1)                                │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────────┐
│                              STORES                                             │
├─────────────────────────────────────────────────────────────────────────────────┤
│  languages ──┬── store_translations (N:1) ── stores (1:N) ── store_images (1:N)│
│              │           │                      │     │                        │
│              │           │                      │     └── store_image_translations│
│              │           │                      │                                │
│              │           ├──── store_opening_hours (1:N)                         │
│              │           │                      │                                │
│              │           └──── store_notices (1:N) ── store_notice_translations │
└─────────────────────────────────────────────────────────────────────────────────┘
```

---

## Key Relationships

### Identity → Commerce
| Parent | Child | Type | FK Action |
|--------|-------|------|-----------|
| users | user_credentials | 1:1 | CASCADE |
| users | user_private_data | 1:1 | CASCADE |
| users | user_addresses | 1:N | CASCADE |
| users | password_reset_tokens | 1:N | CASCADE |
| users | carts | 1:1 | CASCADE |
| users | orders | 1:N | SET NULL |

### Commerce → Catalogue
| Parent | Child | Type | FK Action |
|--------|-------|------|-----------|
| books | reviews | 1:N | CASCADE |
| books | cart_items | 1:N | CASCADE |
| books | order_items | 1:N | SET NULL |

### Catalogue Internal
| Parent | Child | Type | FK Action |
|--------|-------|------|-----------|
| books | book_translations | 1:N | CASCADE |
| books | book_images | 1:N | CASCADE |
| book_images | book_image_translations | 1:N | CASCADE |
| categories | books | 1:N | SET NULL |
| publishers | books | 1:N | SET NULL |
| suppliers | books | 1:N | SET NULL |
| languages | book_translations | 1:N | RESTRICT |

### Stores
| Parent | Child | Type | FK Action |
|--------|-------|------|-----------|
| stores | store_translations | 1:N | CASCADE |
| stores | store_opening_hours | 1:N | CASCADE |
| stores | store_notices | 1:N | CASCADE |
| store_notices | store_notice_translations | 1:N | CASCADE |
| stores | store_images | 1:N | CASCADE |
| store_images | store_image_translations | 1:N | CASCADE |
| languages | store_translations | 1:N | RESTRICT |

---

## Critical Constraints

### Uniqueness
- `users.email` - case-insensitive unique
- `books.isbn` - unique ISBN-13
- `books.sku` - unique internal code
- `user_addresses` - one default shipping/billing per user
- `book_images` - one primary image per book
- `store_images` - one primary image per store
- `reviews` - one review per user per book
- `cart_items` - one line per book per cart
- `order_addresses` - one shipping, one billing per order

### Check Constraints
- `rating` 1-5
- `price_cents` >= 0
- `stock_quantity` >= 0
- `publication_year` 1000-2100
- `format` IN (hardcover, paperback, ebook, audiobook, other)
- `order_status` IN (pending, confirmed, processing, shipped, completed, cancelled)
- `address_type` IN (shipping, billing)
- `weekday` 0-6 (Mon-Sun)
- `closes_at` > `opens_at`

### Encrypted Fields
All private data uses AES-256-GCM:
- `user_private_data.encrypted_payload`
- `user_addresses.encrypted_payload`
- `order_contact_data.encrypted_payload`
- `order_addresses.encrypted_payload`

Each has: `encrypted_payload` (BYTEA), `nonce` (12-byte BYTEA), `key_version` (SMALLINT)

---

## Query Patterns

### User Profile (single query with joins)
```sql
SELECT u.*, uc.password_hash, upd.encrypted_payload, ua.encrypted_payload
FROM users u
LEFT JOIN user_credentials uc ON u.id = uc.user_id
LEFT JOIN user_private_data upd ON u.id = upd.user_id
LEFT JOIN user_addresses ua ON u.id = ua.user_id
WHERE u.id = ?
```

### Book Detail (with translations, images, publisher, category)
```sql
SELECT b.*, bt.title AS translated_title, bt.description AS translated_desc,
       bi.image_path, bi.is_primary, bit.alt_text,
       p.name AS publisher_name, c.name AS category_name
FROM books b
LEFT JOIN book_translations bt ON b.id = bt.book_id AND bt.language_code = 'en'
LEFT JOIN book_images bi ON b.id = bi.book_id AND bi.is_primary = TRUE
LEFT JOIN book_image_translations bit ON bi.id = bit.image_id AND bit.language_code = 'en'
LEFT JOIN publishers p ON b.publisher_id = p.id
LEFT JOIN categories c ON b.category_id = c.id
WHERE b.id = ?
```

### Order with Items and Snapshots
```sql
SELECT o.*, oi.*, ocd.encrypted_payload AS contact_data,
       oa.encrypted_payload AS address_data, oa.address_type
FROM orders o
LEFT JOIN order_items oi ON o.id = oi.order_id
LEFT JOIN order_contact_data ocd ON o.id = ocd.order_id
LEFT JOIN order_addresses oa ON o.id = oa.order_id
WHERE o.id = ?
```

### Store with Hours and Notices
```sql
SELECT s.*, st.name, st.address, soh.weekday, soh.opens_at, soh.closes_at,
       sn.title, sn.message, sn.starts_at, sn.ends_at
FROM stores s
LEFT JOIN store_translations st ON s.id = st.store_id AND st.language_code = 'en'
LEFT JOIN store_opening_hours soh ON s.id = soh.store_id
LEFT JOIN store_notices sn ON s.id = sn.store_id AND sn.is_active = TRUE
WHERE s.id = ?
```

---

## Index Strategy

| Table | Key Indexes |
|-------|-------------|
| users | UNIQUE on LOWER(email) |
| books | UNIQUE on isbn, sku; idx on is_active, category_id |
| reviews | UNIQUE on (user_id, book_id); idx on book_id |
| cart_items | UNIQUE on (cart_id, book_id) |
| orders | idx on (user_id, created_at DESC) |
| order_items | idx on order_id |
| user_addresses | idx on user_id; partial unique on defaults |
| book_images | idx on (book_id, display_order); partial unique on primary |
| store_opening_hours | idx on (store_id, weekday) |
| store_notices | idx on (store_id, is_active, starts_at, ends_at) |

---

## Soft Delete Pattern

Preferred over DELETE:
```sql
UPDATE books SET is_active = FALSE, updated_at = NOW() WHERE id = ?
```

All list queries filter: `WHERE is_active = TRUE`