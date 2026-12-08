# Authentication API

Base URL: `/auth`

All endpoints return JSON. Protected routes require `Authorization: Bearer <access_token>` header.

## Endpoints

### Register User
```
POST /auth/register
```

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "Secure!Pass123",
  "private_data": {
    "first_name": "John",
    "last_name": "Doe",
    "phone": "+386 40 123 456"
  }
}
```

**Response (201):**
```json
{
  "message": "User registered successfully",
  "access_token": "eyJ...",
  "refresh_token": "eyJ...",
  "user_id": "uuid"
}
```

**Validation:**
- Email: valid format, unique
- Password: 10+ chars, uppercase, number, special char
- private_data: optional, encrypted with AES-256-GCM

---

### Login
```
POST /auth/login
```

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "Secure!Pass123"
}
```

**Response (200):**
```json
{
  "message": "Login successful",
  "access_token": "eyJ...",
  "refresh_token": "eyJ...",
  "user_id": "uuid",
  "role": "customer"
}
```

**Security:**
- Rate limited: 5 requests/minute
- Account lockout after 5 failed attempts (15 min)
- Brute-force protection with failed attempt tracking

---

### Refresh Access Token
```
POST /auth/refresh
```

**Headers:** `Authorization: Bearer <refresh_token>`

**Response (200):**
```json
{
  "access_token": "eyJ..."
}
```

---

### Logout
```
POST /auth/logout
```

**Headers:** `Authorization: Bearer <access_token>`

**Response (200):**
```json
{
  "message": "Logged out successfully"
}
```

---

### Get Profile
```
GET /auth/profile
```

**Headers:** `Authorization: Bearer <access_token>`

**Response (200):**
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "role": "customer",
  "is_active": true,
  "email_verified_at": "2024-01-15T10:30:00Z",
  "private_data": {
    "first_name": "John",
    "last_name": "Doe",
    "phone": "+386 40 123 456"
  },
  "addresses": [
    {
      "id": "uuid",
      "label": "Home",
      "street": "Ljubljanska 12",
      "city": "Ljubljana",
      "postal_code": "1000",
      "country": "Slovenia",
      "is_default_shipping": true,
      "is_default_billing": false
    }
  ],
  "created_at": "2024-01-15T10:30:00Z"
}
```

---

### Update Profile
```
PUT /auth/profile
```

**Headers:** `Authorization: Bearer <access_token>`

**Request Body:**
```json
{
  "first_name": "Jane",
  "last_name": "Smith",
  "phone": "+386 41 987 654"
}
```

**Response (200):**
```json
{
  "message": "Profile updated successfully"
}
```

---

### List Addresses
```
GET /auth/addresses
```

**Headers:** `Authorization: Bearer <access_token>`

**Response (200):**
```json
{
  "addresses": [
    {
      "id": "uuid",
      "label": "Home",
      "street": "Ljubljanska 12",
      "city": "Ljubljana",
      "postal_code": "1000",
      "country": "Slovenia",
      "is_default_shipping": true,
      "is_default_billing": false
    }
  ]
}
```

---

### Add Address
```
POST /auth/addresses
```

**Headers:** `Authorization: Bearer <access_token>`

**Request Body:**
```json
{
  "street": "Ljubljanska 12",
  "city": "Ljubljana",
  "postal_code": "1000",
  "country": "Slovenia",
  "label": "Home",
  "is_default_shipping": true,
  "is_default_billing": false
}
```

**Response (201):**
```json
{
  "message": "Address added successfully",
  "address_id": "uuid"
}
```

---

### Update Address
```
PUT /auth/addresses/<address_id>
```

**Headers:** `Authorization: Bearer <access_token>`

**Request Body:**
```json
{
  "address_data": {
    "street": "Nova 5",
    "city": "Maribor",
    "postal_code": "2000",
    "country": "Slovenia"
  },
  "is_default_shipping": true,
  "is_default_billing": false
}
```

---

### Delete Address
```
DELETE /auth/addresses/<address_id>
```

**Headers:** `Authorization: Bearer <access_token>`

**Response (200):**
```json
{
  "message": "Address deleted successfully"
}
```

---

### Forgot Password
```
POST /auth/forgot-password
```

**Request Body:**
```json
{
  "email": "user@example.com"
}
```

**Response (200):**
```json
{
  "message": "If email exists in our system, password reset link sent"
}
```

> Always returns same message for security (prevents email enumeration).

---

### Reset Password
```
POST /auth/reset-password
```

**Request Body:**
```json
{
  "token": "eyJ...",
  "password": "NewSecure!Pass456"
}
```

**Response (200):**
```json
{
  "message": "Password reset successful. Please login with your new password."
}
```

> Requires email service configuration.

---

### Change Password (Authenticated)
```
POST /auth/change-password
```

**Headers:** `Authorization: Bearer <access_token>`

**Request Body:**
```json
{
  "current_password": "OldPass123",
  "new_password": "NewSecure!Pass456"
}
```

**Response (200):**
```json
{
  "message": "Password changed successfully"
}
```

---

## Error Responses

| Code | Description |
|------|-------------|
| 400 | Bad request / validation error |
| 401 | Invalid/expired token or credentials |
| 403 | Insufficient permissions |
| 404 | Resource not found |
| 409 | Conflict (duplicate email) |
| 429 | Rate limit exceeded |
| 500 | Internal server error |

**Example:**
```json
{
  "error": "Invalid credentials",
  "details": ["Password must contain special character"]
}
```

## Security Notes

- All passwords hashed with Argon2id (pbkdf2:sha256 fallback)
- Private data encrypted with AES-256-GCM
- Access tokens: 30 min expiry
- Refresh tokens: 7 day expiry
- Rate limits enforced per IP
- Account lockout after 5 failed logins (15 min)