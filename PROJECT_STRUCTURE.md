# SmartLedger Pro - Project Structure

This document provides a comprehensive overview of the SmartLedger Pro project structure, explaining the purpose and organization of all files and directories.

## 📁 Root Directory Structure

```
ledger-app/
├── backend/                    # FastAPI backend application
├── frontend/                   # React frontend application
├── docs/                       # Additional documentation (if any)
├── scripts/                    # Utility scripts
├── README.md                   # Main project documentation
├── INSTALLATION.md             # Detailed installation guide
├── API_DOCUMENTATION.md        # Complete API reference
├── DATABASE_SCHEMA.md          # Database structure documentation
├── DEPLOYMENT.md               # Production deployment guide
├── STEP_BY_STEP_GUIDE.md       # Execution instructions
├── PROJECT_STRUCTURE.md        # This file
├── deploy.sh                   # Automated deployment script
├── .gitignore                  # Git ignore rules
└── LICENSE                     # Project license
```

## 🔧 Backend Structure

```
backend/
├── app/                        # Main application package
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point
│   ├── core/                   # Core application configuration
│   │   ├── __init__.py
│   │   ├── config.py           # Application settings and configuration
│   │   └── security.py         # Security utilities (JWT, password hashing)
│   ├── db/                     # Database configuration
│   │   ├── __init__.py
│   │   └── database.py         # SQLAlchemy database setup
│   ├── models/                 # SQLAlchemy ORM models
│   │   ├── __init__.py
│   │   ├── user.py             # User model
│   │   ├── customer.py         # Customer model
│   │   ├── ledger.py           # Ledger entry model
│   │   ├── payment.py          # Payment model
│   │   ├── reminder.py         # Reminder model
│   │   ├── staff.py            # Staff permissions model
│   │   └── activity_log.py     # Activity logging model
│   ├── schemas/                # Pydantic schemas for API validation
│   │   ├── __init__.py
│   │   ├── user.py             # User request/response schemas
│   │   ├── customer.py         # Customer schemas
│   │   ├── ledger.py           # Ledger schemas
│   │   ├── payment.py          # Payment schemas
│   │   ├── reminder.py         # Reminder schemas
│   │   ├── staff.py            # Staff schemas
│   │   └── analytics.py        # Analytics schemas
│   ├── crud/                   # Database CRUD operations
│   │   ├── __init__.py
│   │   ├── user.py             # User database operations
│   │   ├── customer.py         # Customer database operations
│   │   ├── ledger.py           # Ledger database operations
│   │   ├── payment.py          # Payment database operations
│   │   ├── reminder.py         # Reminder database operations
│   │   ├── staff.py            # Staff database operations
│   │   └── analytics.py        # Analytics database operations
│   └── api/                    # API route handlers
│       ├── __init__.py
│       ├── deps.py             # API dependencies (auth, db session)
│       ├── auth.py             # Authentication endpoints
│       ├── users.py            # User management endpoints
│       ├── customers.py        # Customer management endpoints
│       ├── ledger.py           # Ledger management endpoints
│       ├── payments.py         # Payment management endpoints
│       ├── reminders.py        # Reminder management endpoints
│       ├── staff.py            # Staff management endpoints
│       └── analytics.py        # Analytics endpoints
├── alembic/                    # Database migration management
│   ├── __init__.py
│   ├── env.py                  # Alembic environment configuration
│   ├── script.py.mako          # Migration script template
│   └── versions/               # Migration version files
├── tests/                      # Unit and integration tests
│   ├── __init__.py
│   ├── conftest.py             # Test configuration and fixtures
│   ├── test_auth.py            # Authentication tests
│   ├── test_customers.py       # Customer management tests
│   ├── test_ledger.py          # Ledger management tests
│   └── test_payments.py        # Payment management tests
├── uploads/                    # File upload directory (created at runtime)
├── requirements.txt            # Python dependencies
├── .env.example                # Environment variables template
├── .env                        # Environment variables (created during setup)
├── alembic.ini                 # Alembic configuration
└── gunicorn.conf.py            # Gunicorn production server configuration
```

## 🎨 Frontend Structure

```
frontend/smartledger-frontend/
├── public/                     # Static public assets
│   ├── favicon.ico
│   └── vite.svg
├── src/                        # Source code
│   ├── assets/                 # Static assets (images, icons)
│   ├── components/             # Reusable React components
│   │   ├── ui/                 # UI components from shadcn/ui
│   │   │   ├── button.jsx
│   │   │   ├── card.jsx
│   │   │   ├── input.jsx
│   │   │   ├── label.jsx
│   │   │   ├── alert.jsx
│   │   │   └── textarea.jsx
│   │   ├── Layout.jsx          # Main application layout
│   │   └── ProtectedRoute.jsx  # Route protection component
│   ├── contexts/               # React contexts
│   │   └── AuthContext.jsx     # Authentication context
│   ├── hooks/                  # Custom React hooks
│   ├── lib/                    # Utility libraries
│   │   ├── api.js              # API client configuration
│   │   ├── auth.js             # Authentication utilities
│   │   └── utils.js            # General utility functions
│   ├── pages/                  # Page components
│   │   ├── Login.jsx           # Login page
│   │   ├── Register.jsx        # Registration page
│   │   ├── Dashboard.jsx       # Main dashboard
│   │   ├── Customers.jsx       # Customer management (placeholder)
│   │   ├── Ledger.jsx          # Ledger management (placeholder)
│   │   ├── Payments.jsx        # Payment management (placeholder)
│   │   ├── Reminders.jsx       # Reminder management (placeholder)
│   │   ├── Staff.jsx           # Staff management (placeholder)
│   │   └── Analytics.jsx       # Analytics page (placeholder)
│   ├── App.jsx                 # Main App component
│   ├── App.css                 # Application styles
│   ├── index.css               # Global styles
│   └── main.jsx                # Application entry point
├── .env.example                # Environment variables template
├── .env                        # Environment variables (created during setup)
├── components.json             # shadcn/ui configuration
├── eslint.config.js            # ESLint configuration
├── index.html                  # HTML entry point
├── package.json                # Node.js dependencies and scripts
├── pnpm-lock.yaml              # Package lock file
├── postcss.config.js           # PostCSS configuration
├── tailwind.config.js          # Tailwind CSS configuration
└── vite.config.js              # Vite bundler configuration
```

## 📄 Key Files Explained

### Backend Key Files

#### `app/main.py`
The main FastAPI application entry point that:
- Configures CORS middleware
- Sets up API routes
- Defines global exception handlers
- Includes health check endpoints

#### `app/core/config.py`
Central configuration management:
- Environment variable loading
- Database connection settings
- JWT configuration
- Email/SMS settings

#### `app/core/security.py`
Security utilities:
- Password hashing with bcrypt
- JWT token creation and verification
- Authentication dependencies

#### `app/db/database.py`
Database configuration:
- SQLAlchemy engine setup
- Database session management
- Connection pooling configuration

#### `app/models/`
SQLAlchemy ORM models defining:
- Database table structures
- Relationships between entities
- Constraints and validations

#### `app/schemas/`
Pydantic schemas for:
- Request validation
- Response serialization
- Data type enforcement
- API documentation

#### `app/crud/`
Database operations:
- Create, Read, Update, Delete functions
- Complex queries and aggregations
- Business logic implementation

#### `app/api/`
API route handlers:
- HTTP endpoint definitions
- Request/response handling
- Authentication and authorization
- Error handling

### Frontend Key Files

#### `src/App.jsx`
Main application component:
- React Router setup
- Route definitions
- Global providers (Auth, Query Client)
- Layout structure

#### `src/contexts/AuthContext.jsx`
Authentication state management:
- User login/logout functionality
- Token management
- Authentication state persistence
- User profile management

#### `src/lib/api.js`
API client configuration:
- Axios instance setup
- Request/response interceptors
- Authentication token handling
- API endpoint definitions

#### `src/lib/utils.js`
Utility functions:
- Date formatting
- Currency formatting
- Validation helpers
- UI utility functions

#### `src/components/Layout.jsx`
Main application layout:
- Navigation sidebar
- Header with user info
- Responsive design
- Route-based navigation

#### `src/pages/Dashboard.jsx`
Main dashboard page:
- Financial summary cards
- Analytics charts
- Recent activity
- Quick actions

## 🔧 Configuration Files

### Backend Configuration

#### `requirements.txt`
Python dependencies including:
- FastAPI and Uvicorn (web framework)
- SQLAlchemy and PyMySQL (database)
- Pydantic (data validation)
- Passlib and PyJWT (security)
- Alembic (database migrations)

#### `.env.example` / `.env`
Environment variables:
- Database connection string
- JWT secret key and settings
- Email/SMS configuration
- File upload settings
- Environment-specific settings

#### `alembic.ini`
Database migration configuration:
- Migration script location
- Database URL configuration
- Logging settings

### Frontend Configuration

#### `package.json`
Node.js dependencies and scripts:
- React and related libraries
- Vite build tool
- Tailwind CSS and UI components
- Development and build scripts

#### `vite.config.js`
Vite bundler configuration:
- Build optimization
- Development server settings
- Plugin configuration
- Path aliases

#### `tailwind.config.js`
Tailwind CSS configuration:
- Custom color schemes
- Component styling
- Responsive breakpoints
- Plugin extensions

#### `components.json`
shadcn/ui configuration:
- Component library settings
- Styling preferences
- Import paths

## 📚 Documentation Files

### `README.md`
Main project documentation:
- Project overview and features
- Quick start guide
- Architecture overview
- API endpoints summary
- Deployment instructions

### `INSTALLATION.md`
Detailed installation guide:
- System requirements
- Step-by-step installation
- Configuration instructions
- Troubleshooting guide

### `API_DOCUMENTATION.md`
Complete API reference:
- Authentication flow
- Endpoint documentation
- Request/response examples
- Error handling
- Rate limiting

### `DATABASE_SCHEMA.md`
Database structure documentation:
- Table definitions
- Relationships and constraints
- Indexes and performance
- Migration procedures

### `DEPLOYMENT.md`
Production deployment guide:
- Server setup
- Docker configuration
- SSL/HTTPS setup
- Monitoring and logging
- Backup strategies

### `STEP_BY_STEP_GUIDE.md`
Execution instructions:
- Prerequisites checklist
- Manual installation steps
- Troubleshooting common issues
- Testing procedures

## 🚀 Scripts and Automation

### `deploy.sh`
Automated deployment script:
- System requirements check
- Database setup
- Backend configuration
- Frontend setup
- Service startup
- Health checks

## 🧪 Testing Structure

### Backend Tests (`backend/tests/`)
- Unit tests for CRUD operations
- API endpoint testing
- Authentication testing
- Database integration tests

### Frontend Tests (Future)
- Component unit tests
- Integration tests
- End-to-end tests
- User interaction tests

## 📦 Build and Distribution

### Development Build
- Hot reloading for both frontend and backend
- Source maps for debugging
- Development-specific configurations

### Production Build
- Optimized and minified frontend bundle
- Production-ready backend configuration
- Static asset optimization
- Security hardening

## 🔐 Security Considerations

### File Permissions
- Sensitive configuration files (.env) should be readable only by the application user
- Upload directories should have restricted permissions
- Log files should be protected from unauthorized access

### Environment Separation
- Development, staging, and production environments use separate configurations
- Secrets are managed through environment variables
- Database credentials are never hardcoded

This project structure ensures maintainability, scalability, and security while following modern web development best practices.

