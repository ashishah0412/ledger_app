# SmartLedger Pro - Business Finance Manager

A comprehensive web-based application designed specifically for small business owners and shopkeepers to manage customer ledgers, track credits and debits, monitor cash flow, send payment reminders, and generate detailed financial analytics. This modern solution replaces traditional paper ledger books with a reliable, secure, and user-friendly digital system.

## 🌟 Features

### Core Functionality
- **Multi-User Support**: Secure user registration and authentication with role-based access control
- **Customer Management**: Complete CRUD operations for customer accounts with contact information and relationship tracking
- **Digital Ledger**: Advanced ledger management with credit/debit entries, image attachments for bills/receipts
- **Payment Tracking**: Comprehensive payment recording with partial settlements and status tracking
- **Smart Reminders**: Automated payment reminders via SMS/Email with scheduling capabilities
- **Financial Analytics**: Real-time analytics dashboard with cash flow monitoring and business insights
- **Staff Management**: Owner-controlled staff invitations with granular permission management
- **Data Security**: Enterprise-grade security with password hashing and data encryption

### Advanced Features
- **Business Rules Enforcement**: Prevents negative balances and validates transaction amounts
- **Audit Logging**: Complete activity tracking for compliance and monitoring
- **Export Capabilities**: PDF/CSV export for statements and transaction history
- **Responsive Design**: Mobile-friendly interface that works seamlessly across all devices
- **Real-time Updates**: Live data synchronization for accurate financial information

## 🏗️ Architecture

### Backend Technology Stack
- **Framework**: FastAPI (Python) - High-performance, modern web framework
- **Database**: MySQL with SQLAlchemy ORM for robust data management
- **Authentication**: JWT-based authentication with bcrypt password hashing
- **API Documentation**: Automatic OpenAPI/Swagger documentation generation
- **Data Validation**: Pydantic schemas for request/response validation
- **Migration Support**: Alembic for database schema management

### Frontend Technology Stack
- **Framework**: React 18 with modern hooks and functional components
- **Routing**: React Router DOM for client-side navigation
- **State Management**: React Query (TanStack Query) for server state management
- **UI Components**: Shadcn/UI with Tailwind CSS for modern, responsive design
- **Form Handling**: React Hook Form with Zod validation
- **HTTP Client**: Axios with interceptors for API communication
- **Charts**: Recharts for data visualization and analytics

### Database Schema
The application uses a well-structured relational database with the following key entities:
- **Users**: Core user information with role-based access
- **Customers**: Customer details and relationship management
- **Ledger Entries**: Transaction records with audit trails
- **Payments**: Payment tracking with status management
- **Reminders**: Automated reminder system
- **Staff Permissions**: Granular access control for team members
- **Activity Logs**: Comprehensive audit trail

## 🚀 Quick Start

### Prerequisites
Before you begin, ensure you have the following installed on your system:
- **Python 3.11+**: Required for the backend FastAPI application
- **Node.js 18+**: Required for the React frontend application
- **MySQL 8.0+**: Database server for data storage
- **Git**: For version control and cloning the repository

### Installation Steps

#### 1. Clone the Repository
```bash
git clone <repository-url>
cd ledger-app
```

#### 2. Backend Setup
```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create environment file
cp .env.example .env
```

#### 3. Database Configuration
Create a MySQL database and update the `.env` file with your database credentials:

```env
DATABASE_URL=mysql+pymysql://username:password@localhost:3306/ledger_db
SECRET_KEY=your-super-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USERNAME=your-email@gmail.com
EMAIL_PASSWORD=your-app-password
SMS_API_KEY=your-sms-api-key
ENVIRONMENT=development
```

#### 4. Database Migration
```bash
# Create database tables
python -c "from app.db.database import engine; from app.models import *; Base.metadata.create_all(bind=engine)"
```

#### 5. Start Backend Server
```bash
# Start the FastAPI server
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The backend API will be available at `http://localhost:8000`
- API Documentation: `http://localhost:8000/docs`
- Alternative Documentation: `http://localhost:8000/redoc`

#### 6. Frontend Setup
Open a new terminal and navigate to the frontend directory:

```bash
# Navigate to frontend directory
cd frontend/smartledger-frontend

# Install dependencies
pnpm install

# Create environment file
cp .env.example .env

# Update API base URL if needed
echo "VITE_API_BASE_URL=http://localhost:8000" > .env

# Start development server
pnpm run dev --host
```

The frontend application will be available at `http://localhost:5173`

## 📖 Usage Guide

### Getting Started

#### 1. User Registration
1. Navigate to the application URL
2. Click "Sign up" to create a new account
3. Fill in your personal and business information
4. Complete the registration process
5. Log in with your credentials

#### 2. Dashboard Overview
After logging in, you'll see the main dashboard featuring:
- **Financial Summary**: Total receivables, payables, and net balance
- **Customer Overview**: Total number of active customers
- **Overdue Alerts**: Immediate visibility of overdue payments
- **Monthly Cash Flow**: Visual representation of your business finances
- **Top Customers**: Your most valuable customers by transaction volume

#### 3. Customer Management
- **Add Customers**: Create new customer profiles with contact information
- **Search & Filter**: Quickly find customers using search functionality
- **Customer Details**: View complete customer information and transaction history
- **Balance Tracking**: Monitor individual customer balances and payment status

#### 4. Ledger Operations
- **Transaction Entry**: Record credit and debit transactions with detailed descriptions
- **Image Attachments**: Upload bill photos and receipts for record keeping
- **Transaction History**: View complete transaction history with filtering options
- **Balance Validation**: Automatic prevention of negative balances

#### 5. Payment Management
- **Payment Recording**: Track full and partial payments with due dates
- **Status Tracking**: Monitor payment status (Pending, Paid, Overdue, Disputed)
- **Overdue Management**: Automatic identification and management of overdue accounts
- **Payment History**: Complete payment audit trail

#### 6. Reminder System
- **Automated Reminders**: Set up automatic payment reminders via email or SMS
- **Scheduling**: Configure reminder timing and frequency
- **Template Management**: Customize reminder messages
- **Delivery Tracking**: Monitor reminder delivery status

#### 7. Staff Management (Owner Only)
- **Staff Invitations**: Invite team members with email-based invitations
- **Permission Control**: Set granular permissions for each staff member
- **Access Management**: Enable or disable specific features for staff
- **Activity Monitoring**: Track staff actions and changes

### Advanced Features

#### Analytics and Reporting
The analytics dashboard provides comprehensive insights into your business performance:

- **Financial Summary**: Real-time overview of your financial position
- **Monthly Trends**: Track cash flow patterns over time
- **Customer Analysis**: Identify your most valuable customers
- **Overdue Management**: Monitor and manage overdue accounts
- **Export Capabilities**: Generate PDF and CSV reports for external use

#### Security Features
SmartLedger Pro implements enterprise-grade security measures:

- **Password Security**: Bcrypt hashing for secure password storage
- **JWT Authentication**: Secure token-based authentication system
- **Role-Based Access**: Granular permission system for different user roles
- **Data Encryption**: Sensitive data encryption for enhanced security
- **Audit Logging**: Complete activity tracking for compliance

## 🔧 API Documentation

### Authentication Endpoints

#### POST /api/v1/auth/register
Register a new user account.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securepassword",
  "full_name": "John Doe",
  "phone": "+1234567890",
  "business_name": "John's Store",
  "business_address": "123 Main St, City, State",
  "business_phone": "+1234567891"
}
```

#### POST /api/v1/auth/login
Authenticate user and receive access token.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securepassword"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Customer Management Endpoints

#### GET /api/v1/customers
Retrieve all customers with optional filtering.

**Query Parameters:**
- `skip`: Number of records to skip (pagination)
- `limit`: Maximum number of records to return
- `search`: Search term for customer names
- `balance_filter`: Filter by balance type (positive, negative, zero)

#### POST /api/v1/customers
Create a new customer.

**Request Body:**
```json
{
  "name": "Customer Name",
  "email": "customer@example.com",
  "phone": "+1234567890",
  "address": "Customer Address",
  "relationship_type": "customer",
  "notes": "Additional notes"
}
```

### Ledger Management Endpoints

#### GET /api/v1/ledger
Retrieve ledger entries with optional filtering.

#### POST /api/v1/ledger
Create a new ledger entry.

**Request Body:**
```json
{
  "customer_id": 1,
  "transaction_type": "credit",
  "amount": 100.00,
  "description": "Payment received",
  "reference_number": "REF001"
}
```

### Payment Management Endpoints

#### GET /api/v1/payments
Retrieve payments with optional status filtering.

#### POST /api/v1/payments
Create a new payment record.

### Analytics Endpoints

#### GET /api/v1/analytics
Retrieve complete analytics data including summary, monthly trends, top customers, and overdue accounts.

## 🗄️ Database Schema

### Users Table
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
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);
```

### Customers Table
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
    FOREIGN KEY (owner_id) REFERENCES users(id)
);
```

### Ledger Entries Table
```sql
CREATE TABLE ledger_entries (
    id INT PRIMARY KEY AUTO_INCREMENT,
    customer_id INT NOT NULL,
    transaction_type ENUM('credit', 'debit') NOT NULL,
    amount DECIMAL(15,2) NOT NULL,
    description TEXT,
    reference_number VARCHAR(100),
    image_path VARCHAR(500),
    created_by INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(id),
    FOREIGN KEY (created_by) REFERENCES users(id)
);
```

## 🧪 Testing

### Backend Testing
The backend includes comprehensive unit tests covering all major functionality:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test file
pytest app/tests/test_customers.py
```

### Frontend Testing
Frontend testing uses React Testing Library and Jest:

```bash
# Run all tests
pnpm test

# Run tests in watch mode
pnpm test:watch

# Generate coverage report
pnpm test:coverage
```

## 🚀 Deployment

### Production Deployment

#### Backend Deployment
1. Set up a production server (Ubuntu 20.04+ recommended)
2. Install Python 3.11+, MySQL, and Nginx
3. Clone the repository and set up the virtual environment
4. Configure production environment variables
5. Set up Gunicorn as the WSGI server
6. Configure Nginx as a reverse proxy
7. Set up SSL certificates for HTTPS

#### Frontend Deployment
1. Build the production version:
```bash
pnpm run build
```
2. Deploy the `dist` folder to your web server
3. Configure your web server to serve the static files
4. Set up proper routing for single-page application

### Docker Deployment
Docker configuration files are provided for easy deployment:

```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## 🤝 Contributing

We welcome contributions to SmartLedger Pro! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines
- Follow PEP 8 for Python code
- Use ESLint and Prettier for JavaScript/React code
- Write comprehensive tests for new features
- Update documentation for any API changes
- Ensure all tests pass before submitting PR

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

For support, please contact:
- Email: support@smartledgerpro.com
- Documentation: [docs.smartledgerpro.com](https://docs.smartledgerpro.com)
- Issues: [GitHub Issues](https://github.com/your-repo/smartledger-pro/issues)

## 🙏 Acknowledgments

- FastAPI framework for the robust backend foundation
- React and the amazing React ecosystem
- Tailwind CSS for beautiful, responsive design
- The open-source community for invaluable tools and libraries

---

**SmartLedger Pro** - Transforming small business finance management, one ledger at a time.

