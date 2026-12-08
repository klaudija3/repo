# Stores API

Base URL: `/api/stores`

All endpoints return JSON. Admin-only endpoints require `Authorization: Bearer <access_token>` with admin role.

## Endpoints

### List Stores
```
GET /api/stores
```

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| page | int | 1 | Page number |
| page_size | int | 20 | Items per page (max 100) |
| lang | string | en | Language: en, sl |
| is_active | bool | true | Filter active/inactive |
| search | string | - | Search code, name, address |
| lat | float | - | Latitude for geo search |
| lon | float | - | Longitude for geo search |
| radius | float | - | Search radius in km |

**Response (200):**
```json
{
  "stores": [
    {
      "id": "uuid",
      "code": "LJU001",
      "name": "Bookstore Ljubljana Center",
      "address": "Prešernova 10, 1000 Ljubljana",
      "phone": "+386 1 234 5678",
      "latitude": 46.0569,
      "longitude": 14.5058,
      "timezone": "Europe/Ljubljana",
      "is_active": true,
      "image": {
        "id": "uuid",
        "image_path": "/stores/LJU001_main.jpg",
        "is_primary": true,
        "alt_text": "Ljubljana Center bookstore exterior"
      },
      "opening_hours": [
        {"weekday": 0, "opens_at": "09:00", "closes_at": "19:00", "display_order": 0},
        {"weekday": 1, "opens_at": "09:00", "closes_at": "19:00", "display_order": 0},
        {"weekday": 5, "opens_at": "09:00", "closes_at": "14:00", "display_order": 0}
      ],
      "notices": [
        {
          "id": "uuid",
          "title": "Holiday Hours",
          "message": "Closed Dec 25-26, open Dec 27 10-16",
          "starts_at": "2024-12-25T00:00:00Z",
          "ends_at": "2024-12-27T16:00:00Z"
        }
      ],
      "created_at": "2024-01-15T10:30:00Z"
    }
  ],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total": 15,
    "pages": 1
  }
}
```

---

### Get Store by ID
```
GET /api/stores/<store_id>
```

**Query Parameters:** `lang` (en/sl, default: en)

**Response (200):** Single store object (same as list item)

---

### Get Store by Code
```
GET /api/stores/code/<code>
```

**Query Parameters:** `lang` (en/sl, default: en)

---

### Create Store (Admin)
```
POST /api/stores
```

**Headers:** `Authorization: Bearer <admin_token>`

**Request Body:**
```json
{
  "code": "MB001",
  "phone": "+386 2 345 6789",
  "latitude": 46.5547,
  "longitude": 15.6459,
  "timezone": "Europe/Ljubljana",
  "is_active": true,
  "translations": [
    {"language_code": "en", "name": "Maribor Center", "address": "Glavni trg 5, 2000 Maribor", "description": "Main square location"},
    {"language_code": "sl", "name": "Maribor Center", "address": "Glavni trg 5, 2000 Maribor", "description": "Lokacija na Glavnem trgu"}
  ],
  "opening_hours": [
    {"weekday": 0, "opens_at": "09:00", "closes_at": "19:00", "display_order": 0},
    {"weekday": 1, "opens_at": "09:00", "closes_at": "19:00", "display_order": 0},
    {"weekday": 5, "opens_at": "09:00", "closes_at": "13:00", "display_order": 0}
  ],
  "images": [
    {
      "image_path": "/stores/MB001_main.jpg",
      "display_order": 0,
      "is_primary": true,
      "translations": [
        {"language_code": "en", "alt_text": "Maribor Center bookstore"},
        {"language_code": "sl", "alt_text": "Knjigarna Maribor Center"}
      ]
    }
  ]
}
```

**Response (201):** Created store object

---

### Update Store (Admin)
```
PUT /api/stores/<store_id>
```

**Headers:** `Authorization: Bearer <admin_token>`

---

### Delete Store (Admin)
```
DELETE /api/stores/<store_id>
```

**Headers:** `Authorization: Bearer <admin_token>`

> Soft delete: sets `is_active = false`

---

## Opening Hours

### Get Opening Hours
```
GET /api/stores/<store_id>/hours
```

**Response (200):**
```json
{
  "opening_hours": [
    {"weekday": 0, "opens_at": "09:00", "closes_at": "19:00", "display_order": 0},
    {"weekday": 1, "opens_at": "09:00", "closes_at": "19:00", "display_order": 0},
    {"weekday": 5, "opens_at": "09:00", "closes_at": "14:00", "display_order": 0}
  ]
}
```

> Weekday: 0=Monday, 6=Sunday. Missing days = closed.

---

### Add Opening Hours (Admin)
```
POST /api/stores/<store_id>/hours
```

**Headers:** `Authorization: Bearer <admin_token>`

**Request Body:**
```json
{
  "hours": [
    {"weekday": 2, "opens_at": "09:00", "closes_at": "19:00", "display_order": 0},
    {"weekday": 3, "opens_at": "09:00", "closes_at": "19:00", "display_order": 0}
  ]
}
```

---

## Notices

### Get Notices
```
GET /api/stores/<store_id>/notices
```

**Query Parameters:** `lang` (en/sl), `active_only` (bool, default: true)

**Response (200):**
```json
{
  "notices": [
    {
      "id": "uuid",
      "title": "Holiday Hours",
      "message": "Closed Dec 25-26, open Dec 27 10-16",
      "starts_at": "2024-12-25T00:00:00Z",
      "ends_at": "2024-12-27T16:00:00Z",
      "is_active": true
    }
  ]
}
```

> Only active notices within date range returned when `active_only=true`.

---

### Create Notice (Admin)
```
POST /api/stores/<store_id>/notices
```

**Headers:** `Authorization: Bearer <admin_token>`

**Request Body:**
```json
{
  "starts_at": "2024-12-24T00:00:00Z",
  "ends_at": "2024-12-26T23:59:59Z",
  "is_active": true,
  "translations": [
    {"language_code": "en", "title": "Christmas Hours", "message": "Closed Dec 25-26"},
    {"language_code": "sl", "title": "Božični urnik", "message": "Zaprto 25.-26. decembra"}
  ]
}
```

---

## Error Responses

| Code | Description |
|------|-------------|
| 400 | Bad request / validation error |
| 401 | Invalid/expired token |
| 403 | Admin required (for admin endpoints) |
| 404 | Store not found |
| 429 | Rate limit exceeded |
| 500 | Internal server error |

---

## Notes

- **Coordinates**: WGS84 decimal degrees (latitude -90 to 90, longitude -180 to 180)
- **Timezone**: IANA format (e.g., Europe/Ljubljana)
- **Opening hours**: Multiple intervals per day supported
- **Notices**: Date range filtering, translations for EN/SL
- **Images**: One primary image per store enforced
- **Geo search**: Bounding box approximation (1° ≈ 111km)
- **Translations**: EN (default) + SL supported for all text