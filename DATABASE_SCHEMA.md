# SmartLedger Pro - Database Schema Documentation

This document provides a comprehensive overview of the database schema for SmartLedger Pro, including table structures, relationships, indexes, and constraints.

## Database Overview

SmartLedger Pro uses MySQL 8.0+ as its primary database management system. The database is designed with a normalized relational structure to ensure data integrity, minimize redundancy, and optimize performance for small to medium-scale business operations.

### Database Configuration
- **Engine**: InnoDB (default for MySQL 8.0+)
- **Character Set**: utf8mb4
- **Collation**: utf8mb4_unicode_ci
- **Timezone**: UTC (recommended for multi-timezone support)

## Entity Relationship Diagram

```
┌─────────────┐    ┌──────────────────┐    ┌─────────────────┐
│    Users    │    │ Staff_Permissions│    │   Customers     │
│             │    │                  │    │                 │
│ id (PK)     │◄──┤ staff_user_id    │    │ id (PK)         │
│ email       │    │ owner_id         ├───►│ owner_id (FK)   │
│ role        │    │ permissions...   │    │ name            │
│ ...         │    └──────────────────┘    │ balance         │
└─────────────┘                            │ ...             │
       │                                   └─────────────────┘
       │                                            │
       │                                            │
       ▼                                            ▼
┌─────────────┐    ┌──────────────────┐    ┌─────────────────┐
│Activity_Logs│    │ Ledger_Entries   │    │    Payments     │
│             │    │                  │    │                 │
│ user_id(FK) │    │ id (PK)          │    │ id (PK)         │
│ action      │    │ customer_id (FK) ├───►│ customer_id(FK) │
│ ...         │    │ created_by (FK)  │    │ amount          │
└─────────────┘    │ amount           │    │ status          │
                   │ type             │    │ ...             │
                   └──────────────────┘    └─────────────────┘
                            │                        │
                            │                        │
                            ▼                        ▼
                   ┌──────────────────┐    ┌─────────────────┐
                   │    Reminders     │    │                 │
                   │                  │    │                 │
                   │ id (PK)          │    │                 │
                   │ customer_id (FK) │    │                 │
                   │ message          │    │                 │
                   │ scheduled_date   │    │                 │
                   │ ...              │    │                 │
                   └──────────────────┘    └─────────────────┘
```

## Table Definitions

### 1. Users Table

The Users table stores core user information and authentication data for all system users including business owners, staff members, and administrators.

```sql
CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    email VARCHAR(255) UNIQUE NOT NULL,
    phone VARCHAR(20) UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    role ENUM('owner', 'staff', 'admin') DEFAULT 'owner',
    is_active BOOLEAN DEFAULT TRUE,
    is_verified BOOLEAN DEFAULT FALSE,
    business_name VARCHAR(255),
    business_address TEXT,
    business_phone VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    INDEX idx_users_email (email),
    INDEX idx_users_role (role),
    INDEX idx_users_active (is_active)
);
```

#### Field Descriptions
- **id**: Primary key, auto-incrementing integer
- **email**: Unique email address for authentication and communication
- **phone**: Optional personal phone number (unique if provided)
- **hashed_password**: Bcrypt-hashed password for secure authentication
- **full_name**: User's complete name for display purposes
- **role**: User role determining system permissions (owner, staff, admin)
- **is_active**: Boolean flag for account activation status
- **is_verified**: Boolean flag for email verification status
- **business_name**: Optional business name for owners
- **business_address**: Optional business address for owners
- **business_phone**: Optional business phone number
- **created_at**: Timestamp of account creation
- **updated_at**: Timestamp of last profile update

#### Business Rules
- Email addresses must be unique across the system
- Phone numbers must be unique if provided
- Passwords are hashed using bcrypt with salt rounds ≥ 12
- Default role is 'owner' for new registrations
- Soft deletion is implemented through is_active flag

### 2. Customers Table

The Customers table stores information about business customers and their current account balances.

```sql
CREATE TABLE customers (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255),
    phone VARCHAR(20),
    address TEXT,
    relationship_type VARCHAR(100),
    notes TEXT,
    balance DECIMAL(15,2) DEFAULT 0.00,
    owner_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_customers_owner_id (owner_id),
    INDEX idx_customers_name (name),
    INDEX idx_customers_balance (balance),
    INDEX idx_customers_email (email)
);
```

#### Field Descriptions
- **id**: Primary key, auto-incrementing integer
- **name**: Customer's full name or business name (required)
- **email**: Customer's email address for communication
- **phone**: Customer's phone number for contact
- **address**: Customer's physical address
- **relationship_type**: Type of business relationship (customer, supplier, etc.)
- **notes**: Additional notes about the customer
- **balance**: Current account balance (positive = receivable, negative = payable)
- **owner_id**: Foreign key referencing the business owner
- **created_at**: Timestamp of customer creation
- **updated_at**: Timestamp of last customer update

#### Business Rules
- Customer names are required and cannot be empty
- Balance is automatically calculated from ledger entries
- Customers are owned by specific users (data isolation)
- Cascade deletion when owner is deleted

### 3. Ledger Entries Table

The Ledger Entries table records all financial transactions between the business and its customers.

```sql
CREATE TABLE ledger_entries (
    id INT PRIMARY KEY AUTO_INCREMENT,
    customer_id INT NOT NULL,
    transaction_type ENUM('credit', 'debit') NOT NULL,
    amount DECIMAL(15,2) NOT NULL CHECK (amount > 0),
    description TEXT,
    reference_number VARCHAR(100),
    image_path VARCHAR(500),
    created_by INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE,
    FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE RESTRICT,
    INDEX idx_ledger_customer_id (customer_id),
    INDEX idx_ledger_created_by (created_by),
    INDEX idx_ledger_type (transaction_type),
    INDEX idx_ledger_date (created_at),
    INDEX idx_ledger_amount (amount)
);
```

#### Field Descriptions
- **id**: Primary key, auto-incrementing integer
- **customer_id**: Foreign key referencing the customer
- **transaction_type**: Type of transaction (credit increases balance, debit decreases)
- **amount**: Transaction amount (must be positive)
- **description**: Optional description of the transaction
- **reference_number**: Optional reference number for tracking
- **image_path**: Path to uploaded receipt/bill image
- **created_by**: Foreign key referencing the user who created the entry
- **created_at**: Timestamp of transaction creation
- **updated_at**: Timestamp of last transaction update

#### Business Rules
- Transaction amounts must be positive (> 0)
- Credit transactions increase customer balance
- Debit transactions decrease customer balance
- Balance cannot go negative (enforced at application level)
- Audit trail maintained through created_by field

### 4. Payments Table

The Payments table tracks payment obligations and their settlement status.

```sql
CREATE TABLE payments (
    id INT PRIMARY KEY AUTO_INCREMENT,
    customer_id INT NOT NULL,
    amount DECIMAL(15,2) NOT NULL CHECK (amount > 0),
    paid_amount DECIMAL(15,2) DEFAULT 0.00 CHECK (paid_amount >= 0),
    status ENUM('pending', 'paid', 'overdue', 'disputed') DEFAULT 'pending',
    due_date TIMESTAMP NULL,
    payment_date TIMESTAMP NULL,
    notes TEXT,
    reference_number VARCHAR(100),
    created_by INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE,
    FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE RESTRICT,
    INDEX idx_payments_customer_id (customer_id),
    INDEX idx_payments_status (status),
    INDEX idx_payments_due_date (due_date),
    INDEX idx_payments_created_by (created_by),
    CONSTRAINT chk_paid_amount CHECK (paid_amount <= amount)
);
```

#### Field Descriptions
- **id**: Primary key, auto-incrementing integer
- **customer_id**: Foreign key referencing the customer
- **amount**: Total payment amount expected
- **paid_amount**: Amount actually paid (partial payments supported)
- **status**: Current payment status
- **due_date**: When payment is due (optional)
- **payment_date**: When payment was completed (set automatically)
- **notes**: Additional notes about the payment
- **reference_number**: Optional reference for tracking
- **created_by**: Foreign key referencing the user who created the payment
- **created_at**: Timestamp of payment creation
- **updated_at**: Timestamp of last payment update

#### Business Rules
- Payment amounts must be positive
- Paid amount cannot exceed total amount
- Status automatically updates based on paid_amount and due_date
- Payment date is set when status changes to 'paid'

### 5. Reminders Table

The Reminders table manages automated payment reminders sent to customers.

```sql
CREATE TABLE reminders (
    id INT PRIMARY KEY AUTO_INCREMENT,
    customer_id INT NOT NULL,
    reminder_type ENUM('email', 'sms', 'both') NOT NULL,
    message TEXT NOT NULL,
    scheduled_date TIMESTAMP NOT NULL,
    sent_date TIMESTAMP NULL,
    status ENUM('scheduled', 'sent', 'failed') DEFAULT 'scheduled',
    is_recurring BOOLEAN DEFAULT FALSE,
    recurring_interval_days INT NULL,
    created_by INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE,
    FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE RESTRICT,
    INDEX idx_reminders_customer_id (customer_id),
    INDEX idx_reminders_scheduled_date (scheduled_date),
    INDEX idx_reminders_status (status),
    INDEX idx_reminders_type (reminder_type)
);
```

#### Field Descriptions
- **id**: Primary key, auto-incrementing integer
- **customer_id**: Foreign key referencing the customer
- **reminder_type**: Method of reminder delivery
- **message**: Reminder message content
- **scheduled_date**: When the reminder should be sent
- **sent_date**: When the reminder was actually sent
- **status**: Current reminder status
- **is_recurring**: Whether this is a recurring reminder
- **recurring_interval_days**: Days between recurring reminders
- **created_by**: Foreign key referencing the user who created the reminder
- **created_at**: Timestamp of reminder creation
- **updated_at**: Timestamp of last reminder update

#### Business Rules
- Message content is required
- Scheduled date must be in the future for new reminders
- Recurring reminders automatically create new instances
- Status updates automatically when reminders are processed

### 6. Staff Permissions Table

The Staff Permissions table manages granular access control for staff members.

```sql
CREATE TABLE staff_permissions (
    id INT PRIMARY KEY AUTO_INCREMENT,
    staff_user_id INT NOT NULL,
    owner_id INT NOT NULL,
    can_manage_customers BOOLEAN DEFAULT FALSE,
    can_manage_ledgers BOOLEAN DEFAULT FALSE,
    can_manage_payments BOOLEAN DEFAULT FALSE,
    can_view_analytics BOOLEAN DEFAULT FALSE,
    can_send_reminders BOOLEAN DEFAULT FALSE,
    can_export_data BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (staff_user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE KEY unique_staff_owner (staff_user_id, owner_id),
    INDEX idx_staff_permissions_staff_id (staff_user_id),
    INDEX idx_staff_permissions_owner_id (owner_id)
);
```

#### Field Descriptions
- **id**: Primary key, auto-incrementing integer
- **staff_user_id**: Foreign key referencing the staff user
- **owner_id**: Foreign key referencing the business owner
- **can_manage_customers**: Permission to create/edit/delete customers
- **can_manage_ledgers**: Permission to create/edit/delete ledger entries
- **can_manage_payments**: Permission to create/edit/delete payments
- **can_view_analytics**: Permission to view analytics and reports
- **can_send_reminders**: Permission to create and send reminders
- **can_export_data**: Permission to export data to PDF/CSV
- **created_at**: Timestamp of permission creation
- **updated_at**: Timestamp of last permission update

#### Business Rules
- Each staff member can have only one permission record per owner
- All permissions default to FALSE (principle of least privilege)
- Permissions are enforced at the API level
- Owners have implicit full permissions

### 7. Activity Logs Table

The Activity Logs table provides a comprehensive audit trail of all system activities.

```sql
CREATE TABLE activity_logs (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    action VARCHAR(255) NOT NULL,
    entity_type VARCHAR(100) NOT NULL,
    entity_id INT NULL,
    details TEXT NULL,
    ip_address VARCHAR(45) NULL,
    user_agent VARCHAR(500) NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_activity_logs_user_id (user_id),
    INDEX idx_activity_logs_action (action),
    INDEX idx_activity_logs_entity (entity_type, entity_id),
    INDEX idx_activity_logs_date (created_at)
);
```

#### Field Descriptions
- **id**: Primary key, auto-incrementing integer
- **user_id**: Foreign key referencing the user who performed the action
- **action**: Description of the action performed
- **entity_type**: Type of entity affected (customer, payment, etc.)
- **entity_id**: ID of the specific entity affected
- **details**: JSON string with additional action details
- **ip_address**: IP address of the user (for security tracking)
- **user_agent**: Browser/client information
- **created_at**: Timestamp of the action

#### Business Rules
- All significant actions are logged automatically
- Logs are immutable (no updates or deletes)
- IP addresses are stored for security analysis
- Details field contains JSON for structured additional data

## Indexes and Performance

### Primary Indexes
All tables have primary key indexes on their `id` columns for optimal row identification and foreign key relationships.

### Secondary Indexes
Strategic indexes are created on frequently queried columns:

- **Users**: email, role, is_active
- **Customers**: owner_id, name, balance, email
- **Ledger Entries**: customer_id, created_by, transaction_type, created_at, amount
- **Payments**: customer_id, status, due_date, created_by
- **Reminders**: customer_id, scheduled_date, status, reminder_type
- **Staff Permissions**: staff_user_id, owner_id
- **Activity Logs**: user_id, action, entity_type/entity_id, created_at

### Composite Indexes
- **Staff Permissions**: Unique composite index on (staff_user_id, owner_id)
- **Activity Logs**: Composite index on (entity_type, entity_id)

## Data Integrity Constraints

### Foreign Key Constraints
- All foreign keys use appropriate referential actions:
  - `ON DELETE CASCADE`: For dependent records (customers, ledger entries, etc.)
  - `ON DELETE RESTRICT`: For audit trail preservation (created_by references)

### Check Constraints
- **Ledger Entries**: Amount must be positive (> 0)
- **Payments**: Amount must be positive, paid_amount must be non-negative and ≤ amount

### Unique Constraints
- **Users**: email, phone (if not null)
- **Staff Permissions**: (staff_user_id, owner_id) combination

## Data Types and Precision

### Decimal Precision
Financial amounts use `DECIMAL(15,2)` providing:
- 13 digits before decimal point (up to 999 trillion)
- 2 digits after decimal point (cent precision)
- Exact decimal arithmetic (no floating-point errors)

### String Lengths
- **Email**: 255 characters (RFC 5321 compliant)
- **Names**: 255 characters (sufficient for international names)
- **Phone**: 20 characters (international format support)
- **Reference Numbers**: 100 characters
- **Image Paths**: 500 characters (full file system paths)

### Text Fields
- **TEXT** type for variable-length content (addresses, notes, descriptions)
- **JSON** storage in details field for structured data

## Security Considerations

### Password Security
- Passwords are hashed using bcrypt with minimum 12 salt rounds
- Original passwords are never stored in the database
- Password reset requires email verification

### Data Isolation
- All customer data is isolated by owner_id
- Staff permissions are enforced at the application level
- Cross-tenant data access is prevented through proper filtering

### Audit Trail
- All significant actions are logged in activity_logs
- IP addresses and user agents are recorded for security analysis
- Immutable log entries for compliance requirements

## Backup and Recovery

### Backup Strategy
```sql
-- Full database backup
mysqldump -u root -p --single-transaction --routines --triggers ledger_db > backup.sql

-- Table-specific backup
mysqldump -u root -p --single-transaction ledger_db users customers > partial_backup.sql
```

### Recovery Procedures
```sql
-- Full database restore
mysql -u root -p ledger_db < backup.sql

-- Point-in-time recovery (requires binary logging)
mysqlbinlog --start-datetime="2024-01-01 00:00:00" --stop-datetime="2024-01-01 23:59:59" /var/log/mysql/mysql-bin.000001 | mysql -u root -p ledger_db
```

## Migration Scripts

### Initial Schema Creation
```sql
-- Create database with proper character set
CREATE DATABASE ledger_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Use the database
USE ledger_db;

-- Execute table creation scripts in order:
-- 1. users
-- 2. customers
-- 3. ledger_entries
-- 4. payments
-- 5. reminders
-- 6. staff_permissions
-- 7. activity_logs
```

### Common Migrations
```sql
-- Add new column to existing table
ALTER TABLE customers ADD COLUMN tax_id VARCHAR(50) NULL AFTER business_phone;

-- Create index for performance
CREATE INDEX idx_customers_tax_id ON customers(tax_id);

-- Modify column definition
ALTER TABLE payments MODIFY COLUMN reference_number VARCHAR(150);
```

## Performance Monitoring

### Key Metrics to Monitor
- Query execution time for complex joins
- Index usage statistics
- Table size growth rates
- Connection pool utilization
- Slow query log analysis

### Optimization Queries
```sql
-- Find unused indexes
SELECT DISTINCT
    t.table_schema,
    t.table_name,
    i.index_name
FROM information_schema.tables t
INNER JOIN information_schema.statistics i USING (table_schema, table_name)
WHERE t.table_schema = 'ledger_db'
AND i.index_name != 'PRIMARY'
AND i.index_name NOT IN (
    SELECT index_name
    FROM information_schema.key_column_usage
    WHERE table_schema = 'ledger_db'
);

-- Analyze table sizes
SELECT 
    table_name,
    ROUND(((data_length + index_length) / 1024 / 1024), 2) AS 'Size (MB)'
FROM information_schema.tables
WHERE table_schema = 'ledger_db'
ORDER BY (data_length + index_length) DESC;
```

This database schema provides a robust foundation for SmartLedger Pro, ensuring data integrity, performance, and scalability for small to medium-sized business operations.

