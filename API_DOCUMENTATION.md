# SmartLedger Pro - API Documentation

This document provides comprehensive documentation for the SmartLedger Pro REST API, including authentication, endpoints, request/response formats, and usage examples.

## API Overview

The SmartLedger Pro API is built using FastAPI and follows RESTful principles. It provides secure, efficient access to all business finance management features through a well-structured HTTP interface.

### Base Information
- **Base URL**: `http://localhost:8000/api/v1` (development)
- **Protocol**: HTTP/HTTPS
- **Data Format**: JSON
- **Authentication**: JWT Bearer tokens
- **API Version**: v1

### Key Features
- **OpenAPI/Swagger Documentation**: Available at `/docs`
- **ReDoc Documentation**: Available at `/redoc`
- **Automatic Request Validation**: Using Pydantic schemas
- **Comprehensive Error Handling**: Structured error responses
- **Rate Limiting**: Configurable request limits
- **CORS Support**: Cross-origin resource sharing enabled

## Authentication

### Overview
SmartLedger Pro uses JWT (JSON Web Token) based authentication with Bearer token authorization. All protected endpoints require a valid JWT token in the Authorization header.

### Authentication Flow
1. **Registration**: Create a new user account
2. **Login**: Authenticate with email/password to receive JWT token
3. **Authorization**: Include JWT token in subsequent requests
4. **Token Refresh**: Tokens expire after 30 minutes (configurable)

### Token Format
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ1c2VyQGV4YW1wbGUuY29tIiwiZXhwIjoxNjQzNzI0MDAwfQ.signature
```

## Authentication Endpoints

### POST /auth/register
Register a new user account in the system.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securepassword123",
  "full_name": "John Doe",
  "phone": "+1234567890",
  "business_name": "John's Electronics Store",
  "business_address": "123 Main Street, Anytown, ST 12345",
  "business_phone": "+1234567891"
}
```

**Response (201 Created):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "full_name": "John Doe",
  "role": "owner",
  "is_active": true,
  "business_name": "John's Electronics Store",
  "created_at": "2024-01-15T10:30:00Z"
}
```

**Error Responses:**
- `400 Bad Request`: Invalid input data
- `409 Conflict`: Email already registered

### POST /auth/login
Authenticate user credentials and receive access token.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

**Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

**Error Responses:**
- `401 Unauthorized`: Invalid credentials
- `403 Forbidden`: Account inactive or unverified

## User Management Endpoints

### GET /users/me
Retrieve current user profile information.

**Headers:**
```
Authorization: Bearer <token>
```

**Response (200 OK):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "full_name": "John Doe",
  "phone": "+1234567890",
  "role": "owner",
  "is_active": true,
  "business_name": "John's Electronics Store",
  "business_address": "123 Main Street, Anytown, ST 12345",
  "business_phone": "+1234567891",
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z"
}
```

### PUT /users/me
Update current user profile information.

**Request Body:**
```json
{
  "full_name": "John Smith",
  "phone": "+1234567890",
  "business_name": "Smith Electronics Store",
  "business_address": "456 Oak Avenue, Newtown, ST 54321",
  "business_phone": "+1234567892"
}
```

**Response (200 OK):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "full_name": "John Smith",
  "phone": "+1234567890",
  "role": "owner",
  "business_name": "Smith Electronics Store",
  "updated_at": "2024-01-15T14:30:00Z"
}
```

## Customer Management Endpoints

### GET /customers
Retrieve all customers with optional filtering and pagination.

**Query Parameters:**
- `skip` (integer): Number of records to skip for pagination (default: 0)
- `limit` (integer): Maximum number of records to return (default: 100, max: 1000)
- `search` (string): Search term for customer names
- `balance_filter` (string): Filter by balance type (`positive`, `negative`, `zero`)

**Example Request:**
```
GET /customers?skip=0&limit=50&search=john&balance_filter=positive
```

**Response (200 OK):**
```json
{
  "items": [
    {
      "id": 1,
      "name": "John Customer",
      "email": "john@example.com",
      "phone": "+1234567890",
      "address": "789 Customer Lane, City, ST 12345",
      "relationship_type": "customer",
      "notes": "Regular customer, good payment history",
      "balance": 150.75,
      "created_at": "2024-01-10T09:00:00Z",
      "updated_at": "2024-01-14T16:30:00Z"
    }
  ],
  "total": 1,
  "skip": 0,
  "limit": 50
}
```

### POST /customers
Create a new customer record.

**Request Body:**
```json
{
  "name": "Jane Customer",
  "email": "jane@example.com",
  "phone": "+1987654321",
  "address": "321 Customer Street, Town, ST 54321",
  "relationship_type": "customer",
  "notes": "New customer from referral"
}
```

**Response (201 Created):**
```json
{
  "id": 2,
  "name": "Jane Customer",
  "email": "jane@example.com",
  "phone": "+1987654321",
  "address": "321 Customer Street, Town, ST 54321",
  "relationship_type": "customer",
  "notes": "New customer from referral",
  "balance": 0.00,
  "created_at": "2024-01-15T11:00:00Z",
  "updated_at": "2024-01-15T11:00:00Z"
}
```

### GET /customers/{customer_id}
Retrieve a specific customer by ID.

**Path Parameters:**
- `customer_id` (integer): Unique customer identifier

**Response (200 OK):**
```json
{
  "id": 1,
  "name": "John Customer",
  "email": "john@example.com",
  "phone": "+1234567890",
  "address": "789 Customer Lane, City, ST 12345",
  "relationship_type": "customer",
  "notes": "Regular customer, good payment history",
  "balance": 150.75,
  "created_at": "2024-01-10T09:00:00Z",
  "updated_at": "2024-01-14T16:30:00Z"
}
```

### PUT /customers/{customer_id}
Update an existing customer record.

**Request Body:**
```json
{
  "name": "John Updated Customer",
  "email": "john.updated@example.com",
  "phone": "+1234567899",
  "address": "789 Updated Lane, City, ST 12345",
  "relationship_type": "premium_customer",
  "notes": "Updated customer information"
}
```

### DELETE /customers/{customer_id}
Delete a customer record (soft delete).

**Response (204 No Content)**

### GET /customers/{customer_id}/balance
Retrieve current balance for a specific customer.

**Response (200 OK):**
```json
{
  "customer_id": 1,
  "customer_name": "John Customer",
  "current_balance": 150.75,
  "total_credits": 500.00,
  "total_debits": 349.25,
  "last_transaction_date": "2024-01-14T16:30:00Z"
}
```

## Ledger Management Endpoints

### GET /ledger
Retrieve ledger entries with optional filtering.

**Query Parameters:**
- `skip` (integer): Pagination offset
- `limit` (integer): Maximum records to return
- `customer_id` (integer): Filter by specific customer
- `transaction_type` (string): Filter by type (`credit`, `debit`)
- `start_date` (string): Start date filter (ISO format)
- `end_date` (string): End date filter (ISO format)

**Response (200 OK):**
```json
{
  "items": [
    {
      "id": 1,
      "customer_id": 1,
      "customer_name": "John Customer",
      "transaction_type": "credit",
      "amount": 100.00,
      "description": "Payment for services rendered",
      "reference_number": "INV-001",
      "image_path": "/uploads/receipts/receipt_001.jpg",
      "created_by": 1,
      "created_by_name": "John Doe",
      "created_at": "2024-01-14T10:00:00Z",
      "updated_at": "2024-01-14T10:00:00Z"
    }
  ],
  "total": 1,
  "skip": 0,
  "limit": 100
}
```

### POST /ledger
Create a new ledger entry.

**Request Body:**
```json
{
  "customer_id": 1,
  "transaction_type": "credit",
  "amount": 250.00,
  "description": "Product sale - Electronics",
  "reference_number": "SALE-002"
}
```

**Response (201 Created):**
```json
{
  "id": 2,
  "customer_id": 1,
  "transaction_type": "credit",
  "amount": 250.00,
  "description": "Product sale - Electronics",
  "reference_number": "SALE-002",
  "created_by": 1,
  "created_at": "2024-01-15T14:00:00Z"
}
```

### GET /ledger/customer/{customer_id}
Retrieve all ledger entries for a specific customer.

**Query Parameters:**
- `skip` (integer): Pagination offset
- `limit` (integer): Maximum records to return
- `transaction_type` (string): Filter by transaction type

**Response (200 OK):**
```json
{
  "customer_id": 1,
  "customer_name": "John Customer",
  "entries": [
    {
      "id": 1,
      "transaction_type": "credit",
      "amount": 100.00,
      "description": "Payment for services",
      "reference_number": "INV-001",
      "created_at": "2024-01-14T10:00:00Z"
    }
  ],
  "total_entries": 1,
  "current_balance": 100.00
}
```

### POST /ledger/{ledger_id}/upload-image
Upload an image attachment for a ledger entry.

**Request:**
- Content-Type: `multipart/form-data`
- Body: File upload with key `file`

**Response (200 OK):**
```json
{
  "ledger_id": 1,
  "image_path": "/uploads/receipts/receipt_001_20240115.jpg",
  "uploaded_at": "2024-01-15T15:00:00Z"
}
```

## Payment Management Endpoints

### GET /payments
Retrieve payment records with optional filtering.

**Query Parameters:**
- `skip` (integer): Pagination offset
- `limit` (integer): Maximum records to return
- `customer_id` (integer): Filter by customer
- `status` (string): Filter by status (`pending`, `paid`, `overdue`, `disputed`)
- `overdue_only` (boolean): Show only overdue payments

**Response (200 OK):**
```json
{
  "items": [
    {
      "id": 1,
      "customer_id": 1,
      "customer_name": "John Customer",
      "amount": 500.00,
      "paid_amount": 200.00,
      "remaining_amount": 300.00,
      "status": "pending",
      "due_date": "2024-01-20T00:00:00Z",
      "payment_date": null,
      "notes": "Partial payment received",
      "reference_number": "PAY-001",
      "created_at": "2024-01-10T09:00:00Z"
    }
  ],
  "total": 1
}
```

### POST /payments
Create a new payment record.

**Request Body:**
```json
{
  "customer_id": 1,
  "amount": 750.00,
  "due_date": "2024-02-15T00:00:00Z",
  "notes": "Monthly service payment",
  "reference_number": "PAY-002"
}
```

**Response (201 Created):**
```json
{
  "id": 2,
  "customer_id": 1,
  "amount": 750.00,
  "paid_amount": 0.00,
  "status": "pending",
  "due_date": "2024-02-15T00:00:00Z",
  "notes": "Monthly service payment",
  "reference_number": "PAY-002",
  "created_at": "2024-01-15T16:00:00Z"
}
```

### POST /payments/{payment_id}/record-payment
Record a payment against an existing payment record.

**Query Parameters:**
- `amount` (float): Amount being paid

**Request:**
```
POST /payments/1/record-payment?amount=300.00
```

**Response (200 OK):**
```json
{
  "payment_id": 1,
  "total_amount": 500.00,
  "paid_amount": 500.00,
  "remaining_amount": 0.00,
  "status": "paid",
  "payment_date": "2024-01-15T16:30:00Z"
}
```

### POST /payments/update-overdue
Update payment statuses based on due dates (system maintenance endpoint).

**Response (200 OK):**
```json
{
  "updated_payments": 5,
  "newly_overdue": 3,
  "message": "Payment statuses updated successfully"
}
```

## Reminder Management Endpoints

### GET /reminders
Retrieve reminder records with optional filtering.

**Query Parameters:**
- `skip` (integer): Pagination offset
- `limit` (integer): Maximum records to return
- `customer_id` (integer): Filter by customer
- `status` (string): Filter by status (`scheduled`, `sent`, `failed`)
- `reminder_type` (string): Filter by type (`email`, `sms`, `both`)

**Response (200 OK):**
```json
{
  "items": [
    {
      "id": 1,
      "customer_id": 1,
      "customer_name": "John Customer",
      "reminder_type": "email",
      "message": "Payment reminder: Your payment of $300.00 is due on 2024-01-20",
      "scheduled_date": "2024-01-18T09:00:00Z",
      "sent_date": null,
      "status": "scheduled",
      "is_recurring": false,
      "created_at": "2024-01-15T17:00:00Z"
    }
  ],
  "total": 1
}
```

### POST /reminders
Create a new reminder.

**Request Body:**
```json
{
  "customer_id": 1,
  "reminder_type": "email",
  "message": "Friendly reminder: Your payment is due soon. Please contact us if you have any questions.",
  "scheduled_date": "2024-01-19T10:00:00Z",
  "is_recurring": true,
  "recurring_interval_days": 7
}
```

**Response (201 Created):**
```json
{
  "id": 2,
  "customer_id": 1,
  "reminder_type": "email",
  "message": "Friendly reminder: Your payment is due soon.",
  "scheduled_date": "2024-01-19T10:00:00Z",
  "status": "scheduled",
  "is_recurring": true,
  "recurring_interval_days": 7,
  "created_at": "2024-01-15T17:30:00Z"
}
```

### GET /reminders/scheduled/pending
Retrieve all pending scheduled reminders (system endpoint).

**Response (200 OK):**
```json
{
  "pending_reminders": [
    {
      "id": 1,
      "customer_id": 1,
      "customer_email": "john@example.com",
      "customer_phone": "+1234567890",
      "reminder_type": "email",
      "message": "Payment reminder message",
      "scheduled_date": "2024-01-18T09:00:00Z"
    }
  ],
  "total": 1
}
```

### POST /reminders/{reminder_id}/mark-sent
Mark a reminder as successfully sent.

**Response (200 OK):**
```json
{
  "reminder_id": 1,
  "status": "sent",
  "sent_date": "2024-01-18T09:05:00Z"
}
```

### POST /reminders/{reminder_id}/mark-failed
Mark a reminder as failed to send.

**Response (200 OK):**
```json
{
  "reminder_id": 1,
  "status": "failed",
  "error_message": "Email delivery failed"
}
```

## Staff Management Endpoints

### GET /staff
Retrieve all staff members and their permissions (owner only).

**Response (200 OK):**
```json
{
  "staff_members": [
    {
      "staff_user_id": 2,
      "staff_name": "Jane Staff",
      "staff_email": "jane@example.com",
      "permissions": {
        "can_manage_customers": true,
        "can_manage_ledgers": true,
        "can_manage_payments": false,
        "can_view_analytics": true,
        "can_send_reminders": true,
        "can_export_data": false
      },
      "created_at": "2024-01-12T14:00:00Z"
    }
  ],
  "total": 1
}
```

### POST /staff/invite
Invite a new staff member (owner only).

**Request Body:**
```json
{
  "email": "newstaff@example.com",
  "full_name": "New Staff Member",
  "permissions": {
    "can_manage_customers": true,
    "can_manage_ledgers": false,
    "can_manage_payments": false,
    "can_view_analytics": true,
    "can_send_reminders": true,
    "can_export_data": false
  }
}
```

**Response (201 Created):**
```json
{
  "staff_user_id": 3,
  "email": "newstaff@example.com",
  "full_name": "New Staff Member",
  "invitation_sent": true,
  "permissions_set": true
}
```

### PUT /staff/{staff_id}/permissions
Update staff member permissions (owner only).

**Request Body:**
```json
{
  "can_manage_customers": true,
  "can_manage_ledgers": true,
  "can_manage_payments": true,
  "can_view_analytics": true,
  "can_send_reminders": true,
  "can_export_data": true
}
```

### GET /staff/{staff_id}/check-permission/{permission}
Check if staff member has specific permission.

**Path Parameters:**
- `staff_id` (integer): Staff member ID
- `permission` (string): Permission to check

**Response (200 OK):**
```json
{
  "staff_id": 2,
  "permission": "can_manage_customers",
  "has_permission": true
}
```

## Analytics Endpoints

### GET /analytics
Retrieve complete analytics data including summary, trends, and insights.

**Response (200 OK):**
```json
{
  "summary": {
    "total_customers": 25,
    "total_receivables": 15750.50,
    "total_payables": 3200.00,
    "net_balance": 12550.50,
    "overdue_amount": 1200.00,
    "overdue_customers": 3
  },
  "monthly_analytics": [
    {
      "year": 2024,
      "month": "January",
      "total_credits": 8500.00,
      "total_debits": 2300.00,
      "net_flow": 6200.00,
      "transaction_count": 45
    }
  ],
  "top_customers": [
    {
      "customer_id": 1,
      "customer_name": "John Customer",
      "total_amount": 2500.00,
      "transaction_count": 12
    }
  ],
  "overdue_accounts": [
    {
      "customer_id": 5,
      "customer_name": "Late Customer",
      "overdue_amount": 500.00,
      "days_overdue": 15
    }
  ]
}
```

### GET /analytics/summary
Retrieve summary analytics only.

**Response (200 OK):**
```json
{
  "total_customers": 25,
  "total_receivables": 15750.50,
  "total_payables": 3200.00,
  "net_balance": 12550.50,
  "overdue_amount": 1200.00,
  "overdue_customers": 3,
  "last_updated": "2024-01-15T18:00:00Z"
}
```

### GET /analytics/monthly
Retrieve monthly analytics data.

**Query Parameters:**
- `months` (integer): Number of months to retrieve (default: 12, max: 24)

**Response (200 OK):**
```json
{
  "monthly_data": [
    {
      "year": 2024,
      "month": "January",
      "total_credits": 8500.00,
      "total_debits": 2300.00,
      "net_flow": 6200.00,
      "transaction_count": 45,
      "customer_count": 25
    }
  ],
  "period": "12 months"
}
```

## Error Handling

### Error Response Format
All API errors follow a consistent format:

```json
{
  "detail": "Error message description",
  "error_code": "SPECIFIC_ERROR_CODE",
  "timestamp": "2024-01-15T18:30:00Z",
  "path": "/api/v1/customers/999"
}
```

### HTTP Status Codes

#### Success Codes
- `200 OK`: Request successful
- `201 Created`: Resource created successfully
- `204 No Content`: Request successful, no content returned

#### Client Error Codes
- `400 Bad Request`: Invalid request data
- `401 Unauthorized`: Authentication required
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: Resource not found
- `409 Conflict`: Resource conflict (e.g., duplicate email)
- `422 Unprocessable Entity`: Validation error

#### Server Error Codes
- `500 Internal Server Error`: Unexpected server error
- `503 Service Unavailable`: Service temporarily unavailable

### Common Error Scenarios

#### Authentication Errors
```json
{
  "detail": "Could not validate credentials",
  "error_code": "INVALID_TOKEN",
  "timestamp": "2024-01-15T18:30:00Z"
}
```

#### Validation Errors
```json
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ],
  "error_code": "VALIDATION_ERROR"
}
```

#### Permission Errors
```json
{
  "detail": "Insufficient permissions to access this resource",
  "error_code": "INSUFFICIENT_PERMISSIONS",
  "required_permission": "can_manage_customers"
}
```

## Rate Limiting

### Default Limits
- **Authentication endpoints**: 5 requests per minute
- **General API endpoints**: 100 requests per minute
- **File upload endpoints**: 10 requests per minute

### Rate Limit Headers
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1642694400
```

## Pagination

### Standard Pagination
Most list endpoints support pagination using `skip` and `limit` parameters:

```
GET /customers?skip=20&limit=10
```

### Response Format
```json
{
  "items": [...],
  "total": 150,
  "skip": 20,
  "limit": 10,
  "has_more": true
}
```

## File Uploads

### Supported Formats
- **Images**: JPEG, PNG, GIF (max 5MB)
- **Documents**: PDF (max 10MB)

### Upload Process
1. Use `multipart/form-data` content type
2. Include file in `file` field
3. Receive file path in response
4. File is automatically processed and stored

### Example Upload
```bash
curl -X POST \
  -H "Authorization: Bearer <token>" \
  -F "file=@receipt.jpg" \
  http://localhost:8000/api/v1/ledger/1/upload-image
```

## Webhooks (Future Feature)

### Webhook Events
- `customer.created`
- `payment.overdue`
- `reminder.sent`
- `balance.threshold_reached`

### Webhook Payload Format
```json
{
  "event": "payment.overdue",
  "data": {
    "payment_id": 123,
    "customer_id": 45,
    "amount": 500.00,
    "days_overdue": 5
  },
  "timestamp": "2024-01-15T18:30:00Z"
}
```

## SDK and Client Libraries

### JavaScript/TypeScript
```javascript
import { SmartLedgerAPI } from 'smartledger-js-sdk';

const api = new SmartLedgerAPI({
  baseURL: 'http://localhost:8000/api/v1',
  token: 'your-jwt-token'
});

// Get customers
const customers = await api.customers.list();

// Create customer
const newCustomer = await api.customers.create({
  name: 'New Customer',
  email: 'new@example.com'
});
```

### Python
```python
from smartledger_sdk import SmartLedgerClient

client = SmartLedgerClient(
    base_url='http://localhost:8000/api/v1',
    token='your-jwt-token'
)

# Get customers
customers = client.customers.list()

# Create customer
new_customer = client.customers.create({
    'name': 'New Customer',
    'email': 'new@example.com'
})
```

## Testing the API

### Using cURL
```bash
# Login
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"password"}' \
  http://localhost:8000/api/v1/auth/login

# Get customers (with token)
curl -X GET \
  -H "Authorization: Bearer <token>" \
  http://localhost:8000/api/v1/customers
```

### Using Postman
1. Import the OpenAPI specification from `/docs`
2. Set up environment variables for base URL and token
3. Use the pre-configured requests for testing

### Using the Interactive Documentation
Visit `http://localhost:8000/docs` for interactive API testing with Swagger UI.

This comprehensive API documentation provides all the information needed to integrate with SmartLedger Pro's backend services effectively.

