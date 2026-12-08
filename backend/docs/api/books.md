# Books API

Base URL: `/api/books`

All endpoints return JSON. Admin-only endpoints require `Authorization: Bearer <access_token>` with admin role.

## Endpoints

### List Books
```
GET /api/books
```

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| page | int | 1 | Page number |
| page_size | int | 20 | Items per page (max 100) |
| lang | string | en | Language: en, sl |
| category_id | uuid | - | Filter by category |
| publisher_id | uuid | - | Filter by publisher |
| supplier_id | uuid | - | Filter by supplier |
| format | string | - | hardcover, paperback, ebook, audiobook, other |
| is_active | bool | true | Filter active/inactive |
| search | string | - | Search title, author, ISBN |
| min_price | int | - | Minimum price in cents |
| max_price | int | - | Maximum price in cents |
| sort_by | string | created_at | created_at, updated_at, title, author, price_cents, publication_year |
| sort_order | string | desc | asc, desc |

**Response (200):**
```json
{
  "books": [
    {
      "id": "uuid",
      "isbn": "9780134685991",
      "sku": "BK001",
      "title": "Effective Java",
      "author": "Joshua Bloch",
      "edition": "3rd",
      "description": "Best practices for Java...",
      "publication_year": 2018,
      "pages": 416,
      "format": "paperback",
      "language_code": "en",
      "price_cents": 3999,
      "currency": "EUR",
      "stock_quantity": 25,
      "weight_grams": 680,
      "dimensions": "187x235x25 mm",
      "is_active": true,
      "image": {
        "id": "uuid",
        "image_path": "/covers/9780134685991_effective_java.jpg",
        "is_primary": true,
        "alt_text": "Cover of Effective Java by Joshua Bloch"
      },
      "publisher": {"id": "uuid", "name": "Addison-Wesley"},
      "supplier": {"id": "uuid", "name": "Ingram Content Group"},
      "category": {"id": "uuid", "name": "Programming"},
      "translations": {
        "en": {"title": "Effective Java", "description": "Best practices..."},
        "sl": {"title": "Učinkovita Java", "description": "Najboljše prakse..."}
      },
      "created_at": "2024-01-15T10:30:00Z",
      "updated_at": "2024-01-15T10:30:00Z"
    }
  ],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total": 1000,
    "pages": 50
  }
}
```

---

### Get Book by ID
```
GET /api/books/<book_id>
```

**Query Parameters:** `lang` (en/sl, default: en)

**Response (200):** Single book object (same as list item)

---

### Get Book by ISBN
```
GET /api/books/isbn/<isbn>
```

**Query Parameters:** `lang` (en/sl, default: en)

---

### Get Book by SKU
```
GET /api/books/sku/<sku>
```

**Query Parameters:** `lang` (en/sl, default: en)

---

### Create Book (Admin)
```
POST /api/books
```

**Headers:** `Authorization: Bearer <admin_token>`

**Request Body:**
```json
{
  "isbn": "9780134685991",
  "sku": "BK001",
  "title": "Effective Java",
  "author": "Joshua Bloch",
  "edition": "3rd",
  "publisher_id": "uuid",
  "supplier_id": "uuid",
  "category_id": "uuid",
  "publication_year": 2018,
  "pages": 416,
  "format": "paperback",
  "language_code": "en",
  "price_cents": 3999,
  "currency": "EUR",
  "stock_quantity": 25,
  "weight_grams": 680,
  "dimensions": "187x235x25 mm",
  "description": "Best practices for Java...",
  "is_active": true,
  "translations": [
    {"language_code": "sl", "title": "Učinkovita Java", "description": "Najboljše prakse..."}
  ],
  "images": [
    {
      "image_path": "/covers/9780134685991.jpg",
      "display_order": 0,
      "is_primary": true,
      "translations": [
        {"language_code": "en", "alt_text": "Cover of Effective Java"},
        {"language_code": "sl", "alt_text": "Ovirka knjige Učinkovita Java"}
      ]
    }
  ]
}
```

**Response (201):** Created book object

---

### Update Book (Admin)
```
PUT /api/books/<book_id>
```

**Headers:** `Authorization: Bearer <admin_token>`

**Request Body:** Any subset of book fields

---

### Delete Book (Admin)
```
DELETE /api/books/<book_id>
```

**Headers:** `Authorization: Bearer <admin_token>`

> Soft delete: sets `is_active = false`

---

### List Categories
```
GET /api/books/categories
```

**Response (200):**
```json
{
  "categories": [
    {"id": "uuid", "name": "Programming", "parent_id": null, "children": [...]},
    {"id": "uuid", "name": "Fiction", "parent_id": null, "children": []}
  ]
}
```

---

### Create Category (Admin)
```
POST /api/books/categories
```

**Headers:** `Authorization: Bearer <admin_token>`

**Request Body:**
```json
{"name": "Science Fiction", "parent_id": "uuid"}
```

---

### List Publishers
```
GET /api/books/publishers
```

---

### Create Publisher (Admin)
```
POST /api/books/publishers
```

**Headers:** `Authorization: Bearer <admin_token>`

**Request Body:**
```json
{"name": "O'Reilly Media", "website": "https://oreilly.com"}
```

---

### List Suppliers
```
GET /api/books/suppliers
```

---

### Create Supplier (Admin)
```
POST /api/books/suppliers
```

**Headers:** `Authorization: Bearer <admin_token>`

**Request Body:**
```json
{"name": "Ingram Content Group", "website": "https://ingramcontent.com"}
```

---

## Reviews

### Get Reviews
```
GET /api/books/<book_id>/reviews
```

**Query Parameters:** `page`, `page_size` (default 20, max 100)

**Response (200):**
```json
{
  "reviews": [
    {
      "id": "uuid",
      "user_id": "uuid",
      "rating": 5,
      "title": "Excellent book",
      "comment": "Must read for Java developers",
      "created_at": "2024-01-15T10:30:00Z"
    }
  ],
  "pagination": {"page": 1, "page_size": 20, "total": 50, "pages": 3}
}
```

---

### Create Review
```
POST /api/books/<book_id>/reviews
```

**Headers:** `Authorization: Bearer <access_token>`

**Request Body:**
```json
{
  "rating": 5,
  "title": "Excellent book",
  "comment": "Must read for Java developers"
}
```

**Response (201):** Created review object

> One review per user per book enforced by database constraint.

---

### Update Review
```
PUT /api/books/<book_id>/reviews/<review_id>
```

**Headers:** `Authorization: Bearer <access_token>` (own review only)

---

### Delete Review
```
DELETE /api/books/<book_id>/reviews/<review_id>
```

**Headers:** `Authorization: Bearer <access_token>` (own review only)

---

## Error Responses

| Code | Description |
|------|-------------|
| 400 | Bad request / validation error |
| 401 | Invalid/expired token |
| 403 | Admin required (for admin endpoints) |
| 404 | Book not found |
| 409 | Duplicate ISBN/SKU (create) |
| 429 | Rate limit exceeded |
| 500 | Internal server error |

---

## Notes

- Prices stored as integer cents (EUR 39.99 = 3999)
- ISBN-13 format validated
- One primary image per book enforced
- Translations: EN (default) + SL supported
- Categories support hierarchy (parent_id)
- Stock quantity validated >= 0