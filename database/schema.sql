-- Bookstore Database Schema
-- PostgreSQL 15+
-- Version: 1.0

-- Languages
CREATE TABLE languages (
    code        VARCHAR(10)  PRIMARY KEY,
    name        VARCHAR(50)  NOT NULL,
    is_active   BOOLEAN      NOT NULL DEFAULT TRUE
);

INSERT INTO languages (code, name, is_active) VALUES
    ('sl', 'Slovenian', TRUE),
    ('en', 'English', TRUE),
    ('de', 'German', TRUE),
    ('fr', 'French', TRUE),
    ('it', 'Italian', TRUE),
    ('es', 'Spanish', TRUE),
    ('pl', 'Polish', TRUE),
    ('hr', 'Croatian', TRUE),
    ('cs', 'Czech', TRUE),
    ('sk', 'Slovak', TRUE),
    ('hu', 'Hungarian', TRUE),
    ('ro', 'Romanian', TRUE),
    ('bg', 'Bulgarian', TRUE),
    ('el', 'Greek', TRUE),
    ('pt', 'Portuguese', TRUE),
    ('nl', 'Dutch', TRUE),
    ('da', 'Danish', TRUE),
    ('fi', 'Finnish', TRUE),
    ('sv', 'Swedish', TRUE),
    ('lt', 'Lithuanian', TRUE),
    ('lv', 'Latvian', TRUE),
    ('et', 'Estonian', TRUE),
    ('mt', 'Maltese', TRUE),
    ('ga', 'Irish', TRUE)
ON CONFLICT (code) DO NOTHING;

-- Users
CREATE TABLE users (
    id                  BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email               VARCHAR(320) NOT NULL,
    role                VARCHAR(20)  NOT NULL DEFAULT 'customer',
    is_active           BOOLEAN      NOT NULL DEFAULT TRUE,
    email_verified_at   TIMESTAMPTZ,
    created_at          TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

CREATE UNIQUE INDEX uq_users_email_lower ON users (LOWER(email));

-- User credentials
CREATE TABLE user_credentials (
    user_id             BIGINT       PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    password_hash       VARCHAR(255) NOT NULL,
    password_changed_at TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    created_at          TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

-- User private data (encrypted)
CREATE TABLE user_private_data (
    user_id             BIGINT      PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    encrypted_payload   BYTEA       NOT NULL,
    nonce               BYTEA       NOT NULL,
    key_version         SMALLINT    NOT NULL,
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- User addresses (encrypted)
CREATE TABLE user_addresses (
    id                      BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id                 BIGINT      NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    label                   VARCHAR(50),
    encrypted_payload       BYTEA       NOT NULL,
    nonce                   BYTEA       NOT NULL,
    key_version             SMALLINT    NOT NULL,
    is_default_shipping     BOOLEAN     NOT NULL DEFAULT FALSE,
    is_default_billing      BOOLEAN     NOT NULL DEFAULT FALSE,
    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE UNIQUE INDEX uq_user_default_shipping
    ON user_addresses (user_id)
    WHERE is_default_shipping = TRUE;

CREATE UNIQUE INDEX uq_user_default_billing
    ON user_addresses (user_id)
    WHERE is_default_billing = TRUE;

-- Password reset tokens
CREATE TABLE password_reset_tokens (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id         BIGINT      NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token_hash      VARCHAR(255) NOT NULL UNIQUE,
    expires_at      TIMESTAMPTZ NOT NULL,
    used_at         TIMESTAMPTZ,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Publishers (replaces brands)
CREATE TABLE publishers (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name        VARCHAR(200) NOT NULL UNIQUE,
    website     VARCHAR(2048),
    created_at  TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

-- Suppliers (distributors)
CREATE TABLE suppliers (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name        VARCHAR(200) NOT NULL,
    website     VARCHAR(2048),
    created_at  TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

-- Categories/Genres
CREATE TABLE categories (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name        VARCHAR(100) NOT NULL UNIQUE,
    parent_id   BIGINT REFERENCES categories(id) ON DELETE SET NULL,
    created_at  TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

-- Books (replaces products)
CREATE TABLE books (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    isbn            VARCHAR(13)  NOT NULL UNIQUE,
    sku             VARCHAR(100) NOT NULL UNIQUE,
    title           VARCHAR(500) NOT NULL,
    author          VARCHAR(300) NOT NULL,
    edition         VARCHAR(50),
    publisher_id    BIGINT REFERENCES publishers(id) ON DELETE SET NULL,
    supplier_id     BIGINT REFERENCES suppliers(id) ON DELETE SET NULL,
    category_id     BIGINT REFERENCES categories(id) ON DELETE SET NULL,
    publication_year SMALLINT CHECK (publication_year BETWEEN 1000 AND 2100),
    pages           INTEGER CHECK (pages > 0),
    format          VARCHAR(30) CHECK (format IN ('hardcover', 'paperback', 'ebook', 'audiobook', 'other')),
    language_code   VARCHAR(10) REFERENCES languages(code) ON DELETE SET NULL,
    price_cents     BIGINT      NOT NULL CHECK (price_cents >= 0),
    currency        CHAR(3)     NOT NULL DEFAULT 'EUR',
    stock_quantity  INTEGER     NOT NULL DEFAULT 0 CHECK (stock_quantity >= 0),
    weight_grams    INTEGER CHECK (weight_grams > 0),
    dimensions      VARCHAR(50),
    description     TEXT,
    is_active       BOOLEAN     NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Book translations (for multi-language title/description)
CREATE TABLE book_translations (
    id                  BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    book_id             BIGINT      NOT NULL REFERENCES books(id) ON DELETE CASCADE,
    language_code       VARCHAR(10) NOT NULL REFERENCES languages(code) ON DELETE RESTRICT,
    title               VARCHAR(500) NOT NULL,
    description         TEXT,
    UNIQUE (book_id, language_code)
);

-- Book images (covers, additional images)
CREATE TABLE book_images (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    book_id         BIGINT      NOT NULL REFERENCES books(id) ON DELETE CASCADE,
    image_path      VARCHAR(2048) NOT NULL,
    display_order   INTEGER     NOT NULL DEFAULT 0,
    is_primary      BOOLEAN     NOT NULL DEFAULT FALSE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE UNIQUE INDEX uq_book_primary_image
    ON book_images (book_id)
    WHERE is_primary = TRUE;

-- Book image translations (alt text)
CREATE TABLE book_image_translations (
    image_id      BIGINT      NOT NULL REFERENCES book_images(id) ON DELETE CASCADE,
    language_code VARCHAR(10) NOT NULL REFERENCES languages(code) ON DELETE RESTRICT,
    alt_text      VARCHAR(500) NOT NULL,
    PRIMARY KEY (image_id, language_code)
);

-- Reviews
CREATE TABLE reviews (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id     BIGINT      NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    book_id     BIGINT      NOT NULL REFERENCES books(id) ON DELETE CASCADE,
    rating      SMALLINT    NOT NULL CHECK (rating BETWEEN 1 AND 5),
    title       VARCHAR(200),
    comment     TEXT,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (user_id, book_id)
);

-- Carts
CREATE TABLE carts (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id     BIGINT      NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Cart items
CREATE TABLE cart_items (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    cart_id     BIGINT      NOT NULL REFERENCES carts(id) ON DELETE CASCADE,
    book_id     BIGINT      NOT NULL REFERENCES books(id) ON DELETE CASCADE,
    quantity    INTEGER     NOT NULL CHECK (quantity > 0),
    added_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (cart_id, book_id)
);

-- Orders
CREATE TABLE orders (
    id                  BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_number        VARCHAR(50) NOT NULL UNIQUE,
    user_id             BIGINT REFERENCES users(id) ON DELETE SET NULL,
    status              VARCHAR(30) NOT NULL DEFAULT 'pending'
                            CHECK (status IN ('pending', 'confirmed', 'processing', 'shipped', 'completed', 'cancelled')),
    delivery_method     VARCHAR(50) NOT NULL,
    payment_method      VARCHAR(50),
    currency            CHAR(3)     NOT NULL DEFAULT 'EUR',
    subtotal_cents      BIGINT      NOT NULL CHECK (subtotal_cents >= 0),
    tax_cents           BIGINT      NOT NULL CHECK (tax_cents >= 0),
    shipping_cents      BIGINT      NOT NULL CHECK (shipping_cents >= 0),
    total_cents         BIGINT      NOT NULL CHECK (total_cents >= 0),
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CHECK (total_cents = subtotal_cents + tax_cents + shipping_cents)
);

-- Order items
CREATE TABLE order_items (
    id                      BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id                BIGINT      NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    book_id                 BIGINT REFERENCES books(id) ON DELETE SET NULL,
    isbn_snapshot           VARCHAR(13)  NOT NULL,
    title_snapshot          VARCHAR(500) NOT NULL,
    author_snapshot         VARCHAR(300) NOT NULL,
    quantity                INTEGER     NOT NULL CHECK (quantity > 0),
    unit_price_cents        BIGINT      NOT NULL CHECK (unit_price_cents >= 0),
    tax_rate_bps            INTEGER     NOT NULL CHECK (tax_rate_bps BETWEEN 0 AND 10000),
    line_subtotal_cents     BIGINT      NOT NULL CHECK (line_subtotal_cents >= 0),
    line_tax_cents          BIGINT      NOT NULL CHECK (line_tax_cents >= 0),
    line_total_cents        BIGINT      NOT NULL CHECK (line_total_cents >= 0),
    CHECK (line_total_cents = line_subtotal_cents + line_tax_cents)
);

-- Order contact data (encrypted)
CREATE TABLE order_contact_data (
    order_id            BIGINT PRIMARY KEY REFERENCES orders(id) ON DELETE CASCADE,
    encrypted_payload   BYTEA    NOT NULL,
    nonce               BYTEA    NOT NULL,
    key_version         SMALLINT NOT NULL
);

-- Order addresses (encrypted)
CREATE TABLE order_addresses (
    id                  BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id            BIGINT      NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    address_type        VARCHAR(20) NOT NULL CHECK (address_type IN ('shipping', 'billing')),
    encrypted_payload   BYTEA       NOT NULL,
    nonce               BYTEA       NOT NULL,
    key_version         SMALLINT    NOT NULL,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (order_id, address_type)
);

-- Stores (physical locations)
CREATE TABLE stores (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    code        VARCHAR(50)   NOT NULL UNIQUE,
    phone       VARCHAR(30),
    latitude    NUMERIC(9,6)  NOT NULL CHECK (latitude BETWEEN -90 AND 90),
    longitude   NUMERIC(9,6)  NOT NULL CHECK (longitude BETWEEN -180 AND 180),
    timezone    VARCHAR(64)   NOT NULL DEFAULT 'Europe/Ljubljana',
    is_active   BOOLEAN       NOT NULL DEFAULT TRUE,
    created_at  TIMESTAMPTZ   NOT NULL DEFAULT NOW()
);

-- Store translations
CREATE TABLE store_translations (
    store_id        BIGINT      NOT NULL REFERENCES stores(id) ON DELETE CASCADE,
    language_code   VARCHAR(10) NOT NULL REFERENCES languages(code) ON DELETE RESTRICT,
    name            VARCHAR(200) NOT NULL,
    address         TEXT        NOT NULL,
    description     TEXT,
    PRIMARY KEY (store_id, language_code)
);

-- Store opening hours
CREATE TABLE store_opening_hours (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    store_id    BIGINT  NOT NULL REFERENCES stores(id) ON DELETE CASCADE,
    weekday     SMALLINT NOT NULL CHECK (weekday BETWEEN 0 AND 6),
    opens_at    TIME    NOT NULL,
    closes_at   TIME    NOT NULL,
    display_order SMALLINT NOT NULL DEFAULT 0,
    CHECK (closes_at > opens_at)
);

-- Store notices
CREATE TABLE store_notices (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    store_id    BIGINT      NOT NULL REFERENCES stores(id) ON DELETE CASCADE,
    starts_at   TIMESTAMPTZ NOT NULL,
    ends_at     TIMESTAMPTZ,
    is_active   BOOLEAN     NOT NULL DEFAULT TRUE,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CHECK (ends_at IS NULL OR ends_at > starts_at)
);

-- Store notice translations
CREATE TABLE store_notice_translations (
    notice_id     BIGINT      NOT NULL REFERENCES store_notices(id) ON DELETE CASCADE,
    language_code VARCHAR(10) NOT NULL REFERENCES languages(code) ON DELETE RESTRICT,
    title         VARCHAR(200) NOT NULL,
    message       TEXT        NOT NULL,
    PRIMARY KEY (notice_id, language_code)
);

-- Store images
CREATE TABLE store_images (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    store_id        BIGINT      NOT NULL REFERENCES stores(id) ON DELETE CASCADE,
    image_path      VARCHAR(2048) NOT NULL,
    display_order   INTEGER     NOT NULL DEFAULT 0,
    is_primary      BOOLEAN     NOT NULL DEFAULT FALSE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE UNIQUE INDEX uq_store_primary_image
    ON store_images (store_id)
    WHERE is_primary = TRUE;

-- Store image translations
CREATE TABLE store_image_translations (
    image_id      BIGINT      NOT NULL REFERENCES store_images(id) ON DELETE CASCADE,
    language_code VARCHAR(10) NOT NULL REFERENCES languages(code) ON DELETE RESTRICT,
    alt_text      VARCHAR(500) NOT NULL,
    PRIMARY KEY (image_id, language_code)
);