# SmartLedger Pro - Deployment Guide

This guide provides step-by-step instructions for deploying SmartLedger Pro in various environments, from local development to production servers.

## Quick Deployment Script

For rapid deployment, use the provided deployment script:

```bash
# Make the script executable
chmod +x deploy.sh

# Run deployment
./deploy.sh
```

## Manual Deployment Steps

### 1. System Requirements Check
```bash
# Check Python version
python3.11 --version || echo "Python 3.11+ required"

# Check Node.js version
node --version || echo "Node.js 18+ required"

# Check MySQL status
systemctl status mysql || echo "MySQL service not running"
```

### 2. Database Setup
```sql
-- Connect to MySQL
mysql -u root -p

-- Create database
CREATE DATABASE ledger_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Create user
CREATE USER 'ledger_user'@'localhost' IDENTIFIED BY 'secure_password_here';
GRANT ALL PRIVILEGES ON ledger_db.* TO 'ledger_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

### 3. Backend Deployment
```bash
cd backend

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env
# Edit .env with your configuration

# Initialize database
python -c "from app.db.database import engine; from app.models import *; Base.metadata.create_all(bind=engine)"

# Start server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 4. Frontend Deployment
```bash
cd frontend/smartledger-frontend

# Install dependencies
pnpm install

# Setup environment
cp .env.example .env
# Edit .env with API URL

# Start development server
pnpm run dev --host

# For production build
pnpm run build
```

## Production Deployment

### Using Docker

#### 1. Backend Docker Setup
Create `backend/Dockerfile`:
```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    default-libmysqlclient-dev \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port
EXPOSE 8000

# Run the application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### 2. Frontend Docker Setup
Create `frontend/smartledger-frontend/Dockerfile`:
```dockerfile
FROM node:18-alpine as builder

WORKDIR /app

# Copy package files
COPY package.json pnpm-lock.yaml ./
RUN npm install -g pnpm
RUN pnpm install

# Copy source code
COPY . .

# Build the application
RUN pnpm run build

# Production stage
FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/nginx.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

#### 3. Docker Compose Setup
Create `docker-compose.yml`:
```yaml
version: '3.8'

services:
  mysql:
    image: mysql:8.0
    environment:
      MYSQL_ROOT_PASSWORD: rootpassword
      MYSQL_DATABASE: ledger_db
      MYSQL_USER: ledger_user
      MYSQL_PASSWORD: secure_password
    volumes:
      - mysql_data:/var/lib/mysql
    ports:
      - "3306:3306"
    restart: unless-stopped

  backend:
    build: ./backend
    environment:
      DATABASE_URL: mysql+pymysql://ledger_user:secure_password@mysql:3306/ledger_db
      SECRET_KEY: your-super-secret-key-here
    depends_on:
      - mysql
    ports:
      - "8000:8000"
    restart: unless-stopped

  frontend:
    build: ./frontend/smartledger-frontend
    ports:
      - "80:80"
    depends_on:
      - backend
    restart: unless-stopped

volumes:
  mysql_data:
```

### Using Systemd Services

#### 1. Backend Service
Create `/etc/systemd/system/smartledger-backend.service`:
```ini
[Unit]
Description=SmartLedger Pro Backend
After=network.target mysql.service

[Service]
Type=exec
User=www-data
Group=www-data
WorkingDirectory=/var/www/smartledger/backend
Environment=PATH=/var/www/smartledger/backend/venv/bin
ExecStart=/var/www/smartledger/backend/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
```

#### 2. Enable and Start Service
```bash
sudo systemctl daemon-reload
sudo systemctl enable smartledger-backend
sudo systemctl start smartledger-backend
sudo systemctl status smartledger-backend
```

### Nginx Configuration
Create `/etc/nginx/sites-available/smartledger`:
```nginx
server {
    listen 80;
    server_name your-domain.com;

    # Frontend
    location / {
        root /var/www/smartledger/frontend/dist;
        index index.html;
        try_files $uri $uri/ /index.html;
        
        # Security headers
        add_header X-Frame-Options "SAMEORIGIN" always;
        add_header X-XSS-Protection "1; mode=block" always;
        add_header X-Content-Type-Options "nosniff" always;
    }

    # Backend API
    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # CORS headers
        add_header Access-Control-Allow-Origin *;
        add_header Access-Control-Allow-Methods "GET, POST, PUT, DELETE, OPTIONS";
        add_header Access-Control-Allow-Headers "Authorization, Content-Type";
    }

    # Static files caching
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
```

## Environment Configuration

### Backend Environment Variables
```env
# Database
DATABASE_URL=mysql+pymysql://ledger_user:secure_password@localhost:3306/ledger_db

# Security
SECRET_KEY=your-super-secret-key-minimum-32-characters-long
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Email Configuration
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USERNAME=your-email@gmail.com
EMAIL_PASSWORD=your-app-password

# SMS Configuration (optional)
SMS_API_KEY=your-sms-api-key

# Environment
ENVIRONMENT=production
DEBUG=false

# File uploads
UPLOAD_DIR=/var/www/smartledger/uploads
MAX_FILE_SIZE=10485760  # 10MB
```

### Frontend Environment Variables
```env
VITE_API_BASE_URL=https://your-domain.com
VITE_APP_NAME=SmartLedger Pro
VITE_APP_VERSION=1.0.0
```

## SSL/HTTPS Setup

### Using Let's Encrypt
```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Obtain SSL certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal
sudo crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

### Update Nginx for HTTPS
```nginx
server {
    listen 443 ssl http2;
    server_name your-domain.com;

    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;
    
    # SSL configuration
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512;
    ssl_prefer_server_ciphers off;
    
    # Rest of configuration...
}

# Redirect HTTP to HTTPS
server {
    listen 80;
    server_name your-domain.com;
    return 301 https://$server_name$request_uri;
}
```

## Monitoring and Logging

### Application Logging
Backend logs are configured in `app/core/config.py`:
```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("/var/log/smartledger/app.log"),
        logging.StreamHandler()
    ]
)
```

### System Monitoring
```bash
# Monitor application logs
tail -f /var/log/smartledger/app.log

# Monitor system resources
htop

# Monitor disk space
df -h

# Monitor database
mysql -u root -p -e "SHOW PROCESSLIST;"
```

## Backup Strategy

### Database Backup Script
Create `/usr/local/bin/backup-smartledger.sh`:
```bash
#!/bin/bash

BACKUP_DIR="/var/backups/smartledger"
DATE=$(date +%Y%m%d_%H%M%S)
DB_NAME="ledger_db"
DB_USER="ledger_user"
DB_PASS="secure_password"

# Create backup directory
mkdir -p $BACKUP_DIR

# Database backup
mysqldump -u $DB_USER -p$DB_PASS $DB_NAME > $BACKUP_DIR/db_backup_$DATE.sql

# Compress backup
gzip $BACKUP_DIR/db_backup_$DATE.sql

# Remove backups older than 30 days
find $BACKUP_DIR -name "db_backup_*.sql.gz" -mtime +30 -delete

# Application files backup
tar -czf $BACKUP_DIR/app_backup_$DATE.tar.gz /var/www/smartledger

echo "Backup completed: $DATE"
```

### Automated Backup
```bash
# Make script executable
chmod +x /usr/local/bin/backup-smartledger.sh

# Add to crontab for daily backups at 2 AM
sudo crontab -e
# Add: 0 2 * * * /usr/local/bin/backup-smartledger.sh
```

## Performance Optimization

### Database Optimization
```sql
-- Add indexes for better performance
CREATE INDEX idx_customers_owner_id ON customers(owner_id);
CREATE INDEX idx_ledger_entries_customer_id ON ledger_entries(customer_id);
CREATE INDEX idx_payments_customer_id ON payments(customer_id);
CREATE INDEX idx_reminders_customer_id ON reminders(customer_id);

-- Optimize MySQL configuration
-- Add to /etc/mysql/mysql.conf.d/mysqld.cnf:
-- innodb_buffer_pool_size = 1G
-- innodb_log_file_size = 256M
-- max_connections = 200
```

### Application Optimization
```python
# Add to backend requirements.txt for production
gunicorn==21.2.0
redis==5.0.1

# Use Redis for caching
# Add to app/core/config.py
REDIS_URL = "redis://localhost:6379/0"
```

### Frontend Optimization
```bash
# Build with optimizations
pnpm run build

# Serve with compression
# Add to nginx.conf:
# gzip on;
# gzip_types text/plain text/css application/json application/javascript;
```

## Security Checklist

### Production Security
- [ ] Change default SECRET_KEY
- [ ] Use strong database passwords
- [ ] Enable HTTPS/SSL certificates
- [ ] Configure firewall (ufw/iptables)
- [ ] Regular security updates
- [ ] Implement rate limiting
- [ ] Use environment variables for secrets
- [ ] Enable database SSL connections
- [ ] Configure fail2ban for SSH protection
- [ ] Regular security audits

### Application Security
- [ ] Input validation on all endpoints
- [ ] SQL injection prevention (using ORM)
- [ ] XSS protection headers
- [ ] CSRF protection
- [ ] Secure file upload handling
- [ ] Password complexity requirements
- [ ] Session timeout configuration
- [ ] API rate limiting
- [ ] Audit logging enabled

## Troubleshooting

### Common Deployment Issues

#### Database Connection Issues
```bash
# Test database connection
mysql -u ledger_user -p ledger_db -e "SELECT 1;"

# Check MySQL service
systemctl status mysql

# Check database logs
tail -f /var/log/mysql/error.log
```

#### Permission Issues
```bash
# Fix file permissions
sudo chown -R www-data:www-data /var/www/smartledger
sudo chmod -R 755 /var/www/smartledger

# Fix log permissions
sudo mkdir -p /var/log/smartledger
sudo chown www-data:www-data /var/log/smartledger
```

#### Service Issues
```bash
# Check service status
systemctl status smartledger-backend

# View service logs
journalctl -u smartledger-backend -f

# Restart services
systemctl restart smartledger-backend
systemctl restart nginx
```

## Scaling Considerations

### Horizontal Scaling
- Use load balancer (nginx/HAProxy)
- Database read replicas
- Redis cluster for caching
- CDN for static assets

### Vertical Scaling
- Increase server resources
- Optimize database queries
- Implement connection pooling
- Use async processing for heavy tasks

This deployment guide ensures a secure, scalable, and maintainable production deployment of SmartLedger Pro.

