# SmartLedger Pro - Step-by-Step Execution Guide

This guide provides detailed, sequential steps to get SmartLedger Pro running on your machine without any errors.

## 🎯 Prerequisites Checklist

Before starting, ensure you have the following installed:

### Required Software
- [ ] **Python 3.11 or higher** - [Download here](https://www.python.org/downloads/)
- [ ] **Node.js 18 or higher** - [Download here](https://nodejs.org/)
- [ ] **MySQL 8.0 or higher** - [Download here](https://dev.mysql.com/downloads/)
- [ ] **Git** - [Download here](https://git-scm.com/downloads)

### Verify Installations
Run these commands to verify your installations:

```bash
# Check Python version (should be 3.11+)
python3.11 --version

# Check Node.js version (should be 18+)
node --version

# Check MySQL (should connect without errors)
mysql --version

# Check Git
git --version
```

## 🚀 Quick Start (Automated)

### Option 1: Use the Automated Deployment Script

1. **Navigate to the project directory:**
```bash
cd ledger-app
```

2. **Run the deployment script:**
```bash
./deploy.sh
```

3. **Follow the prompts:**
   - Enter MySQL root password
   - Set database name (default: ledger_db)
   - Set database user (default: ledger_user)
   - Set database password

4. **Wait for completion** - The script will automatically:
   - Check system requirements
   - Set up the database
   - Configure the backend
   - Configure the frontend
   - Start both servers

5. **Access the application:**
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

## 📋 Manual Step-by-Step Installation

### Step 1: Database Setup

1. **Start MySQL service:**
```bash
# On Ubuntu/Linux:
sudo systemctl start mysql

# On macOS:
brew services start mysql

# On Windows:
# Start MySQL from Services or MySQL Workbench
```

2. **Connect to MySQL:**
```bash
mysql -u root -p
```

3. **Create database and user:**
```sql
-- Create the database
CREATE DATABASE ledger_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Create a user for the application
CREATE USER 'ledger_user'@'localhost' IDENTIFIED BY 'your_secure_password_here';

-- Grant permissions
GRANT ALL PRIVILEGES ON ledger_db.* TO 'ledger_user'@'localhost';

-- Apply changes
FLUSH PRIVILEGES;

-- Exit MySQL
EXIT;
```

4. **Test the connection:**
```bash
mysql -u ledger_user -p ledger_db
# Enter the password you set above
# If successful, you'll see the MySQL prompt
EXIT;
```

### Step 2: Backend Setup

1. **Navigate to backend directory:**
```bash
cd ledger-app/backend
```

2. **Create Python virtual environment:**
```bash
# Create virtual environment
python3.11 -m venv venv

# Activate virtual environment
# On Linux/macOS:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

3. **Install Python dependencies:**
```bash
# Upgrade pip first
pip install --upgrade pip

# Install all required packages
pip install -r requirements.txt
```

4. **Configure environment variables:**
```bash
# Copy the example environment file
cp .env.example .env

# Edit the .env file with your settings
# On Linux/macOS:
nano .env

# On Windows:
notepad .env
```

5. **Update the .env file with your database credentials:**
```env
DATABASE_URL=mysql+pymysql://ledger_user:your_secure_password_here@localhost:3306/ledger_db
SECRET_KEY=your-super-secret-key-at-least-32-characters-long
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USERNAME=your-email@gmail.com
EMAIL_PASSWORD=your-app-password
ENVIRONMENT=development
```

6. **Initialize the database:**
```bash
# Create all database tables
python -c "from app.db.database import engine; from app.models import *; Base.metadata.create_all(bind=engine)"
```

7. **Start the backend server:**
```bash
# Start the FastAPI server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

8. **Verify backend is running:**
   - Open http://localhost:8000/health in your browser
   - You should see: `{"status":"healthy","database":"connected"}`
   - Check API docs at: http://localhost:8000/docs

### Step 3: Frontend Setup

1. **Open a new terminal/command prompt** (keep backend running)

2. **Navigate to frontend directory:**
```bash
cd ledger-app/frontend/smartledger-frontend
```

3. **Install pnpm (if not already installed):**
```bash
npm install -g pnpm
```

4. **Install frontend dependencies:**
```bash
pnpm install
```

5. **Configure frontend environment:**
```bash
# Copy the example environment file
cp .env.example .env

# Edit the .env file
# On Linux/macOS:
nano .env

# On Windows:
notepad .env
```

6. **Update the .env file:**
```env
VITE_API_BASE_URL=http://localhost:8000
```

7. **Start the frontend development server:**
```bash
pnpm run dev --host
```

8. **Verify frontend is running:**
   - Open http://localhost:5173 in your browser
   - You should see the SmartLedger Pro login page

### Step 4: Test the Complete Application

1. **Create your first account:**
   - Go to http://localhost:5173
   - Click "Sign up"
   - Fill in the registration form:
     - Email: your-email@example.com
     - Password: (choose a secure password)
     - Full Name: Your Name
     - Business Name: Your Business
     - Other fields are optional
   - Click "Create Account"

2. **Log in to the application:**
   - Use the email and password you just created
   - You should be redirected to the dashboard

3. **Test basic functionality:**
   - **Dashboard**: Should show summary cards and charts
   - **Customers**: Click to see customer management (placeholder)
   - **Ledger**: Click to see ledger management (placeholder)
   - **Payments**: Click to see payment management (placeholder)

## 🔧 Troubleshooting Common Issues

### Issue 1: Database Connection Error
**Error**: `sqlalchemy.exc.OperationalError`

**Solutions:**
1. Verify MySQL is running:
```bash
# Check MySQL status
sudo systemctl status mysql  # Linux
brew services list | grep mysql  # macOS
```

2. Test database connection:
```bash
mysql -u ledger_user -p ledger_db
```

3. Check .env file has correct credentials

### Issue 2: Python Module Not Found
**Error**: `ModuleNotFoundError: No module named 'xyz'`

**Solutions:**
1. Ensure virtual environment is activated:
```bash
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows
```

2. Reinstall requirements:
```bash
pip install -r requirements.txt
```

### Issue 3: Port Already in Use
**Error**: `Address already in use`

**Solutions:**
1. Find and kill the process using the port:
```bash
# Find process using port 8000
lsof -i :8000  # Linux/macOS
netstat -ano | findstr :8000  # Windows

# Kill the process
kill -9 <PID>  # Linux/macOS
taskkill /PID <PID> /F  # Windows
```

2. Use a different port:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

### Issue 4: Frontend Build Errors
**Error**: Package installation or build failures

**Solutions:**
1. Clear package cache:
```bash
pnpm store prune
rm -rf node_modules pnpm-lock.yaml
pnpm install
```

2. Check Node.js version:
```bash
node --version  # Should be 18+
```

### Issue 5: CORS Errors
**Error**: Cross-origin request blocked

**Solutions:**
1. Ensure both servers are running
2. Check frontend .env file has correct API URL
3. Verify backend CORS configuration in `app/main.py`

## 📱 Using the Application

### First-Time Setup
1. **Register**: Create your business owner account
2. **Login**: Access the dashboard
3. **Add Customers**: Start by adding your first customer
4. **Record Transactions**: Add credits/debits to customer accounts
5. **Track Payments**: Monitor payment status and due dates

### Key Features to Test
- **Customer Management**: Add, edit, view customer details
- **Ledger Entries**: Record financial transactions
- **Payment Tracking**: Monitor payment status
- **Dashboard Analytics**: View business financial summary
- **User Profile**: Update your business information

## 🛑 Stopping the Application

### Stop Development Servers
1. **Backend**: Press `Ctrl+C` in the backend terminal
2. **Frontend**: Press `Ctrl+C` in the frontend terminal

### Using the Deployment Script
```bash
./deploy.sh --stop
```

### Manual Process Termination
```bash
# Find and kill backend process
pkill -f "uvicorn app.main:app"

# Find and kill frontend process
pkill -f "vite"
```

## 📊 Monitoring and Logs

### View Application Logs
```bash
# Backend logs (if using deployment script)
tail -f backend.log

# Frontend logs (if using deployment script)
tail -f frontend.log

# Database logs
sudo tail -f /var/log/mysql/error.log
```

### Check System Resources
```bash
# Check memory usage
free -h

# Check disk space
df -h

# Check running processes
ps aux | grep -E "(uvicorn|vite|mysql)"
```

## 🔄 Restarting After Changes

### Backend Changes
1. Stop the backend server (`Ctrl+C`)
2. Make your changes
3. Restart: `uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload`

### Frontend Changes
1. Changes are automatically detected and reloaded
2. If issues occur, restart: `pnpm run dev --host`

### Database Schema Changes
1. Create migration: `alembic revision --autogenerate -m "Description"`
2. Apply migration: `alembic upgrade head`

## 📞 Getting Help

If you encounter issues not covered in this guide:

1. **Check the logs** for specific error messages
2. **Verify all prerequisites** are correctly installed
3. **Review the troubleshooting section** above
4. **Consult the detailed documentation**:
   - README.md - General overview
   - INSTALLATION.md - Detailed installation
   - API_DOCUMENTATION.md - API reference
   - DATABASE_SCHEMA.md - Database structure

## ✅ Success Checklist

Your installation is successful when:
- [ ] Backend health check returns "healthy" status
- [ ] Frontend loads without errors
- [ ] You can register a new user account
- [ ] You can log in and see the dashboard
- [ ] Navigation between pages works
- [ ] API documentation is accessible at /docs

**Congratulations! SmartLedger Pro is now running successfully on your machine.**

