# SmartLedger Pro - Complete Installation Guide

This comprehensive guide will walk you through the complete installation and setup process for SmartLedger Pro, ensuring you have a fully functional business finance management system.

## System Requirements

### Hardware Requirements
- **CPU**: Minimum 2 cores, 4 cores recommended
- **RAM**: Minimum 4GB, 8GB recommended for production
- **Storage**: Minimum 10GB free space
- **Network**: Stable internet connection for API communication

### Software Requirements
- **Operating System**: Windows 10+, macOS 10.15+, or Ubuntu 18.04+
- **Python**: Version 3.11 or higher
- **Node.js**: Version 18 or higher
- **MySQL**: Version 8.0 or higher
- **Git**: Latest version for repository management

## Pre-Installation Setup

### 1. Install Python 3.11+

#### Windows
1. Download Python from [python.org](https://www.python.org/downloads/)
2. Run the installer and check "Add Python to PATH"
3. Verify installation:
```cmd
python --version
```

#### macOS
```bash
# Using Homebrew
brew install python@3.11

# Verify installation
python3.11 --version
```

#### Ubuntu/Linux
```bash
# Update package list
sudo apt update

# Install Python 3.11
sudo apt install python3.11 python3.11-venv python3.11-dev

# Verify installation
python3.11 --version
```

### 2. Install Node.js 18+

#### Windows/macOS
1. Download from [nodejs.org](https://nodejs.org/)
2. Run the installer
3. Verify installation:
```bash
node --version
npm --version
```

#### Ubuntu/Linux
```bash
# Using NodeSource repository
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt-get install -y nodejs

# Verify installation
node --version
npm --version
```

### 3. Install MySQL 8.0+

#### Windows
1. Download MySQL Installer from [mysql.com](https://dev.mysql.com/downloads/installer/)
2. Run installer and choose "Developer Default"
3. Set root password during installation
4. Start MySQL service

#### macOS
```bash
# Using Homebrew
brew install mysql

# Start MySQL service
brew services start mysql

# Secure installation
mysql_secure_installation
```

#### Ubuntu/Linux
```bash
# Install MySQL server
sudo apt install mysql-server

# Start MySQL service
sudo systemctl start mysql
sudo systemctl enable mysql

# Secure installation
sudo mysql_secure_installation
```

### 4. Install Git
Follow the official Git installation guide at [git-scm.com](https://git-scm.com/book/en/v2/Getting-Started-Installing-Git)

## Database Setup

### 1. Create Database
```sql
# Connect to MySQL as root
mysql -u root -p

# Create database
CREATE DATABASE ledger_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

# Create user (optional, recommended for production)
CREATE USER 'ledger_user'@'localhost' IDENTIFIED BY 'secure_password';
GRANT ALL PRIVILEGES ON ledger_db.* TO 'ledger_user'@'localhost';
FLUSH PRIVILEGES;

# Exit MySQL
EXIT;
```

### 2. Verify Database Connection
```bash
# Test connection
mysql -u ledger_user -p ledger_db
```

## Backend Installation

### 1. Clone Repository and Setup
```bash
# Clone the repository
git clone <repository-url>
cd ledger-app/backend

# Create virtual environment
python3.11 -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip
```

### 2. Install Dependencies
```bash
# Install all required packages
pip install -r requirements.txt

# Verify installation
pip list
```

### 3. Environment Configuration
```bash
# Copy environment template
cp .env.example .env

# Edit environment file
# Windows:
notepad .env
# macOS/Linux:
nano .env
```

Update the `.env` file with your configuration:
```env
# Database Configuration
DATABASE_URL=mysql+pymysql://ledger_user:secure_password@localhost:3306/ledger_db

# Security Configuration
SECRET_KEY=your-super-secret-key-minimum-32-characters-long
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Email Configuration (Optional)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USERNAME=your-email@gmail.com
EMAIL_PASSWORD=your-app-password

# SMS Configuration (Optional)
SMS_API_KEY=your-sms-api-key

# Environment
ENVIRONMENT=development
```

### 4. Database Migration
```bash
# Initialize Alembic (if not already done)
alembic init alembic

# Create initial migration
alembic revision --autogenerate -m "Initial migration"

# Apply migration
alembic upgrade head

# Alternative: Create tables directly
python -c "from app.db.database import engine; from app.models import *; Base.metadata.create_all(bind=engine)"
```

### 5. Start Backend Server
```bash
# Development server with auto-reload
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Production server
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 6. Verify Backend Installation
Open your browser and navigate to:
- API Health Check: `http://localhost:8000/health`
- API Documentation: `http://localhost:8000/docs`
- Alternative Docs: `http://localhost:8000/redoc`

## Frontend Installation

### 1. Navigate to Frontend Directory
```bash
# Open new terminal/command prompt
cd ledger-app/frontend/smartledger-frontend
```

### 2. Install PNPM (Recommended)
```bash
# Install PNPM globally
npm install -g pnpm

# Verify installation
pnpm --version
```

### 3. Install Dependencies
```bash
# Install all packages
pnpm install

# Alternative with npm
npm install
```

### 4. Environment Configuration
```bash
# Copy environment template
cp .env.example .env

# Edit environment file
# Windows:
notepad .env
# macOS/Linux:
nano .env
```

Update the `.env` file:
```env
VITE_API_BASE_URL=http://localhost:8000
```

### 5. Start Frontend Development Server
```bash
# Start development server
pnpm run dev --host

# Alternative with npm
npm run dev -- --host
```

### 6. Verify Frontend Installation
Open your browser and navigate to:
- Frontend Application: `http://localhost:5173`

## Testing the Installation

### 1. Backend API Testing
```bash
# Test health endpoint
curl http://localhost:8000/health

# Expected response:
# {"status":"healthy","database":"connected","environment":"development"}
```

### 2. Frontend Testing
1. Open `http://localhost:5173` in your browser
2. Click "Sign up" to create a new account
3. Fill in the registration form
4. Verify you can log in with the created account

### 3. Full Integration Testing
1. Register a new user account
2. Log in to the dashboard
3. Create a test customer
4. Add a ledger entry
5. Verify data appears correctly

## Production Deployment

### Backend Production Setup

#### 1. Install Production Dependencies
```bash
# Install Gunicorn for production
pip install gunicorn

# Install additional production packages
pip install psycopg2-binary  # If using PostgreSQL
```

#### 2. Create Gunicorn Configuration
Create `gunicorn.conf.py`:
```python
bind = "0.0.0.0:8000"
workers = 4
worker_class = "uvicorn.workers.UvicornWorker"
max_requests = 1000
max_requests_jitter = 100
timeout = 30
keepalive = 2
```

#### 3. Start Production Server
```bash
# Using Gunicorn
gunicorn app.main:app -c gunicorn.conf.py

# Using systemd service (recommended)
sudo systemctl start smartledger-backend
sudo systemctl enable smartledger-backend
```

### Frontend Production Setup

#### 1. Build Production Version
```bash
# Build optimized production bundle
pnpm run build

# Verify build
ls -la dist/
```

#### 2. Serve Static Files
```bash
# Using serve package
npm install -g serve
serve -s dist -l 3000

# Using nginx (recommended)
sudo cp -r dist/* /var/www/smartledger/
```

### Nginx Configuration
Create `/etc/nginx/sites-available/smartledger`:
```nginx
server {
    listen 80;
    server_name your-domain.com;

    # Frontend
    location / {
        root /var/www/smartledger;
        index index.html;
        try_files $uri $uri/ /index.html;
    }

    # Backend API
    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable the site:
```bash
sudo ln -s /etc/nginx/sites-available/smartledger /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

## Troubleshooting

### Common Issues and Solutions

#### 1. Database Connection Issues
**Error**: `sqlalchemy.exc.OperationalError: (pymysql.err.OperationalError)`

**Solutions**:
- Verify MySQL service is running: `sudo systemctl status mysql`
- Check database credentials in `.env` file
- Ensure database exists: `mysql -u root -p -e "SHOW DATABASES;"`
- Test connection: `mysql -u ledger_user -p ledger_db`

#### 2. Python Virtual Environment Issues
**Error**: `ModuleNotFoundError` or package import errors

**Solutions**:
- Ensure virtual environment is activated
- Reinstall requirements: `pip install -r requirements.txt`
- Check Python version: `python --version`

#### 3. Node.js/PNPM Issues
**Error**: Package installation or build failures

**Solutions**:
- Clear package cache: `pnpm store prune`
- Delete node_modules: `rm -rf node_modules pnpm-lock.yaml`
- Reinstall: `pnpm install`
- Check Node.js version: `node --version`

#### 4. Port Already in Use
**Error**: `Address already in use`

**Solutions**:
- Find process using port: `lsof -i :8000` (macOS/Linux) or `netstat -ano | findstr :8000` (Windows)
- Kill process: `kill -9 <PID>` (macOS/Linux) or `taskkill /PID <PID> /F` (Windows)
- Use different port: `uvicorn app.main:app --port 8001`

#### 5. CORS Issues
**Error**: Cross-origin request blocked

**Solutions**:
- Verify CORS configuration in `app/main.py`
- Check frontend API base URL in `.env`
- Ensure both servers are running

### Performance Optimization

#### Database Optimization
```sql
# Add indexes for better performance
CREATE INDEX idx_customers_owner_id ON customers(owner_id);
CREATE INDEX idx_ledger_entries_customer_id ON ledger_entries(customer_id);
CREATE INDEX idx_payments_customer_id ON payments(customer_id);
CREATE INDEX idx_reminders_customer_id ON reminders(customer_id);
```

#### Backend Optimization
- Use connection pooling for database
- Implement caching with Redis
- Configure proper logging levels
- Monitor with APM tools

#### Frontend Optimization
- Enable gzip compression
- Use CDN for static assets
- Implement lazy loading
- Optimize bundle size

## Security Considerations

### Production Security Checklist
- [ ] Change default SECRET_KEY
- [ ] Use strong database passwords
- [ ] Enable HTTPS/SSL certificates
- [ ] Configure firewall rules
- [ ] Regular security updates
- [ ] Backup strategy implementation
- [ ] Monitor logs for suspicious activity
- [ ] Implement rate limiting
- [ ] Use environment variables for secrets
- [ ] Regular dependency updates

### Backup Strategy
```bash
# Database backup
mysqldump -u ledger_user -p ledger_db > backup_$(date +%Y%m%d_%H%M%S).sql

# Automated backup script
#!/bin/bash
BACKUP_DIR="/path/to/backups"
DATE=$(date +%Y%m%d_%H%M%S)
mysqldump -u ledger_user -p ledger_db > $BACKUP_DIR/ledger_backup_$DATE.sql
find $BACKUP_DIR -name "ledger_backup_*.sql" -mtime +7 -delete
```

## Support and Maintenance

### Regular Maintenance Tasks
1. **Weekly**:
   - Check application logs
   - Monitor disk space
   - Review security logs

2. **Monthly**:
   - Update dependencies
   - Database maintenance
   - Performance review

3. **Quarterly**:
   - Security audit
   - Backup testing
   - Disaster recovery testing

### Getting Help
- Check the troubleshooting section above
- Review application logs
- Consult the API documentation at `/docs`
- Create an issue in the project repository

---

This installation guide should provide you with a completely functional SmartLedger Pro system. If you encounter any issues not covered here, please refer to the main README.md file or seek support through the appropriate channels.

