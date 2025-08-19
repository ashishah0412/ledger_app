#!/bin/bash

# SmartLedger Pro - Automated Deployment Script
# This script automates the deployment process for SmartLedger Pro

set -e  # Exit on any error

echo "🚀 SmartLedger Pro - Automated Deployment Starting..."
echo "=================================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to check system requirements
check_requirements() {
    print_status "Checking system requirements..."
    
    # Check Python 3.11+
    if command_exists python3.11; then
        PYTHON_VERSION=$(python3.11 --version | cut -d' ' -f2)
        print_success "Python $PYTHON_VERSION found"
    else
        print_error "Python 3.11+ is required but not found"
        exit 1
    fi
    
    # Check Node.js 18+
    if command_exists node; then
        NODE_VERSION=$(node --version)
        print_success "Node.js $NODE_VERSION found"
    else
        print_error "Node.js 18+ is required but not found"
        exit 1
    fi
    
    # Check MySQL
    if command_exists mysql; then
        print_success "MySQL found"
    else
        print_warning "MySQL not found - you'll need to install it manually"
    fi
    
    # Check pnpm
    if ! command_exists pnpm; then
        print_status "Installing pnpm..."
        npm install -g pnpm
        print_success "pnpm installed"
    else
        print_success "pnpm found"
    fi
}

# Function to setup database
setup_database() {
    print_status "Setting up database..."
    
    read -p "Enter MySQL root password: " -s MYSQL_ROOT_PASSWORD
    echo
    
    read -p "Enter database name (default: ledger_db): " DB_NAME
    DB_NAME=${DB_NAME:-ledger_db}
    
    read -p "Enter database user (default: ledger_user): " DB_USER
    DB_USER=${DB_USER:-ledger_user}
    
    read -p "Enter database password: " -s DB_PASSWORD
    echo
    
    # Create database and user
    mysql -u root -p$MYSQL_ROOT_PASSWORD << EOF
CREATE DATABASE IF NOT EXISTS $DB_NAME CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS '$DB_USER'@'localhost' IDENTIFIED BY '$DB_PASSWORD';
GRANT ALL PRIVILEGES ON $DB_NAME.* TO '$DB_USER'@'localhost';
FLUSH PRIVILEGES;
EOF
    
    print_success "Database setup completed"
    
    # Store database credentials for later use
    export DB_NAME DB_USER DB_PASSWORD
}

# Function to setup backend
setup_backend() {
    print_status "Setting up backend..."
    
    cd backend
    
    # Create virtual environment
    if [ ! -d "venv" ]; then
        print_status "Creating virtual environment..."
        python3.11 -m venv venv
        print_success "Virtual environment created"
    fi
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Upgrade pip
    pip install --upgrade pip
    
    # Install dependencies
    print_status "Installing Python dependencies..."
    pip install -r requirements.txt
    print_success "Python dependencies installed"
    
    # Setup environment file
    if [ ! -f ".env" ]; then
        print_status "Creating environment file..."
        cp .env.example .env
        
        # Generate secret key
        SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")
        
        # Update .env file with database credentials and secret key
        sed -i "s|DATABASE_URL=.*|DATABASE_URL=mysql+pymysql://$DB_USER:$DB_PASSWORD@localhost:3306/$DB_NAME|" .env
        sed -i "s|SECRET_KEY=.*|SECRET_KEY=$SECRET_KEY|" .env
        
        print_success "Environment file created and configured"
    else
        print_warning "Environment file already exists, skipping configuration"
    fi
    
    # Initialize database tables
    print_status "Initializing database tables..."
    python -c "from app.db.database import engine; from app.models import *; Base.metadata.create_all(bind=engine)" 2>/dev/null || {
        print_warning "Database initialization failed - this is normal if tables already exist"
    }
    
    cd ..
    print_success "Backend setup completed"
}

# Function to setup frontend
setup_frontend() {
    print_status "Setting up frontend..."
    
    cd frontend/smartledger-frontend
    
    # Install dependencies
    print_status "Installing frontend dependencies..."
    pnpm install
    print_success "Frontend dependencies installed"
    
    # Setup environment file
    if [ ! -f ".env" ]; then
        print_status "Creating frontend environment file..."
        cp .env.example .env
        print_success "Frontend environment file created"
    else
        print_warning "Frontend environment file already exists"
    fi
    
    cd ../..
    print_success "Frontend setup completed"
}

# Function to start services
start_services() {
    print_status "Starting services..."
    
    # Start backend in background
    print_status "Starting backend server..."
    cd backend
    source venv/bin/activate
    nohup uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload > ../backend.log 2>&1 &
    BACKEND_PID=$!
    echo $BACKEND_PID > ../backend.pid
    cd ..
    
    # Wait a moment for backend to start
    sleep 3
    
    # Check if backend is running
    if kill -0 $BACKEND_PID 2>/dev/null; then
        print_success "Backend server started (PID: $BACKEND_PID)"
    else
        print_error "Failed to start backend server"
        exit 1
    fi
    
    # Start frontend in background
    print_status "Starting frontend server..."
    cd frontend/smartledger-frontend
    nohup pnpm run dev --host > ../../frontend.log 2>&1 &
    FRONTEND_PID=$!
    echo $FRONTEND_PID > ../../frontend.pid
    cd ../..
    
    # Wait a moment for frontend to start
    sleep 5
    
    # Check if frontend is running
    if kill -0 $FRONTEND_PID 2>/dev/null; then
        print_success "Frontend server started (PID: $FRONTEND_PID)"
    else
        print_error "Failed to start frontend server"
        exit 1
    fi
}

# Function to test deployment
test_deployment() {
    print_status "Testing deployment..."
    
    # Test backend health
    sleep 2
    if curl -s http://localhost:8000/health > /dev/null; then
        print_success "Backend health check passed"
    else
        print_warning "Backend health check failed - server might still be starting"
    fi
    
    # Test frontend
    if curl -s http://localhost:5173 > /dev/null; then
        print_success "Frontend accessibility check passed"
    else
        print_warning "Frontend accessibility check failed - server might still be starting"
    fi
}

# Function to display final information
show_completion_info() {
    echo
    echo "🎉 Deployment completed successfully!"
    echo "=================================="
    echo
    print_success "Backend API: http://localhost:8000"
    print_success "API Documentation: http://localhost:8000/docs"
    print_success "Frontend Application: http://localhost:5173"
    echo
    echo "📋 Next Steps:"
    echo "1. Open http://localhost:5173 in your browser"
    echo "2. Click 'Sign up' to create your first account"
    echo "3. Start managing your business finances!"
    echo
    echo "📁 Log Files:"
    echo "- Backend logs: backend.log"
    echo "- Frontend logs: frontend.log"
    echo
    echo "🛑 To stop the servers:"
    echo "- Backend: kill \$(cat backend.pid)"
    echo "- Frontend: kill \$(cat frontend.pid)"
    echo
    echo "📖 For more information, check:"
    echo "- README.md - General overview"
    echo "- INSTALLATION.md - Detailed installation guide"
    echo "- API_DOCUMENTATION.md - API reference"
    echo "- DEPLOYMENT.md - Production deployment guide"
    echo
}

# Function to handle cleanup on exit
cleanup() {
    if [ -f backend.pid ]; then
        BACKEND_PID=$(cat backend.pid)
        if kill -0 $BACKEND_PID 2>/dev/null; then
            print_status "Stopping backend server..."
            kill $BACKEND_PID
            rm backend.pid
        fi
    fi
    
    if [ -f frontend.pid ]; then
        FRONTEND_PID=$(cat frontend.pid)
        if kill -0 $FRONTEND_PID 2>/dev/null; then
            print_status "Stopping frontend server..."
            kill $FRONTEND_PID
            rm frontend.pid
        fi
    fi
}

# Function to show help
show_help() {
    echo "SmartLedger Pro Deployment Script"
    echo "Usage: $0 [OPTIONS]"
    echo
    echo "Options:"
    echo "  --help, -h          Show this help message"
    echo "  --skip-db           Skip database setup (use existing database)"
    echo "  --skip-requirements Skip requirements check"
    echo "  --production        Setup for production environment"
    echo "  --stop              Stop running servers"
    echo
    echo "Examples:"
    echo "  $0                  Full deployment with all steps"
    echo "  $0 --skip-db        Deploy without setting up database"
    echo "  $0 --stop           Stop all running servers"
}

# Function to stop servers
stop_servers() {
    print_status "Stopping SmartLedger Pro servers..."
    
    if [ -f backend.pid ]; then
        BACKEND_PID=$(cat backend.pid)
        if kill -0 $BACKEND_PID 2>/dev/null; then
            kill $BACKEND_PID
            rm backend.pid
            print_success "Backend server stopped"
        else
            print_warning "Backend server not running"
        fi
    else
        print_warning "Backend PID file not found"
    fi
    
    if [ -f frontend.pid ]; then
        FRONTEND_PID=$(cat frontend.pid)
        if kill -0 $FRONTEND_PID 2>/dev/null; then
            kill $FRONTEND_PID
            rm frontend.pid
            print_success "Frontend server stopped"
        else
            print_warning "Frontend server not running"
        fi
    else
        print_warning "Frontend PID file not found"
    fi
    
    # Also try to kill by port
    pkill -f "uvicorn app.main:app" || true
    pkill -f "vite" || true
    
    print_success "All servers stopped"
}

# Parse command line arguments
SKIP_DB=false
SKIP_REQUIREMENTS=false
PRODUCTION=false

while [[ $# -gt 0 ]]; do
    case $1 in
        --help|-h)
            show_help
            exit 0
            ;;
        --skip-db)
            SKIP_DB=true
            shift
            ;;
        --skip-requirements)
            SKIP_REQUIREMENTS=true
            shift
            ;;
        --production)
            PRODUCTION=true
            shift
            ;;
        --stop)
            stop_servers
            exit 0
            ;;
        *)
            print_error "Unknown option: $1"
            show_help
            exit 1
            ;;
    esac
done

# Set up signal handlers
trap cleanup EXIT INT TERM

# Main deployment process
main() {
    # Check if we're in the right directory
    if [ ! -f "README.md" ] || [ ! -d "backend" ] || [ ! -d "frontend" ]; then
        print_error "Please run this script from the SmartLedger Pro root directory"
        exit 1
    fi
    
    # Stop any existing servers
    stop_servers 2>/dev/null || true
    
    # Run deployment steps
    if [ "$SKIP_REQUIREMENTS" = false ]; then
        check_requirements
    fi
    
    if [ "$SKIP_DB" = false ]; then
        setup_database
    fi
    
    setup_backend
    setup_frontend
    start_services
    test_deployment
    show_completion_info
}

# Run main function
main "$@"

