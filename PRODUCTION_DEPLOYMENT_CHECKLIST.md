# Production Deployment Checklist

## Pre-Deployment Checklist

### 1. Security Settings

#### Update settings.py
```python
# CRITICAL: Change these before deployment

# Set to False in production
DEBUG = False

# Add your domain
ALLOWED_HOSTS = ['yourdomain.com', 'www.yourdomain.com']

# Use environment variable for secret key
SECRET_KEY = os.environ.get('SECRET_KEY', 'your-secret-key-here')

# Enable HTTPS security
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
```

### 2. Database Configuration

#### For Production (PostgreSQL recommended)
```python
# settings.py
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'civil_service_db',
        'USER': 'your_db_user',
        'PASSWORD': os.environ.get('DB_PASSWORD'),
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

### 3. Static Files

#### Collect static files
```bash
python manage.py collectstatic --noinput
```

#### Configure web server (nginx example)
```nginx
location /static/ {
    alias /path/to/your/project/staticfiles/;
    expires 30d;
}

location /media/ {
    alias /path/to/your/project/media/;
    expires 30d;
}
```

### 4. Email Configuration

```python
# settings.py
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.environ.get('EMAIL_USER')
EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_PASSWORD')
DEFAULT_FROM_EMAIL = 'noreply@yourdomain.com'
```

### 5. Logging Configuration

```python
# settings.py
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'ERROR',
            'class': 'logging.FileHandler',
            'filename': '/path/to/logs/django_errors.log',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file'],
            'level': 'ERROR',
            'propagate': True,
        },
    },
}
```

---

## Deployment Steps

### Step 1: Prepare Server
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python 3.13
sudo apt install python3.13 python3.13-venv python3-pip -y

# Install PostgreSQL
sudo apt install postgresql postgresql-contrib -y

# Install nginx
sudo apt install nginx -y
```

### Step 2: Setup Project
```bash
# Create project directory
sudo mkdir -p /var/www/civil_service
cd /var/www/civil_service

# Clone or upload your project
# git clone your-repo-url .

# Create virtual environment
python3.13 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install gunicorn psycopg2-binary
```

### Step 3: Configure Database
```bash
# Create database
sudo -u postgres psql
CREATE DATABASE civil_service_db;
CREATE USER civil_service_user WITH PASSWORD 'your_password';
ALTER ROLE civil_service_user SET client_encoding TO 'utf8';
ALTER ROLE civil_service_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE civil_service_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE civil_service_db TO civil_service_user;
\q

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Collect static files
python manage.py collectstatic --noinput
```

### Step 4: Configure Gunicorn
```bash
# Create gunicorn config
sudo nano /etc/systemd/system/gunicorn.service
```

```ini
[Unit]
Description=gunicorn daemon for Civil Service Evaluation System
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/civil_service
ExecStart=/var/www/civil_service/venv/bin/gunicorn \
    --workers 3 \
    --bind unix:/var/www/civil_service/gunicorn.sock \
    civil_service.wsgi:application

[Install]
WantedBy=multi-user.target
```

```bash
# Start gunicorn
sudo systemctl start gunicorn
sudo systemctl enable gunicorn
```

### Step 5: Configure Nginx
```bash
sudo nano /etc/nginx/sites-available/civil_service
```

```nginx
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;

    location = /favicon.ico { access_log off; log_not_found off; }
    
    location /static/ {
        alias /var/www/civil_service/staticfiles/;
    }
    
    location /media/ {
        alias /var/www/civil_service/media/;
    }

    location / {
        include proxy_params;
        proxy_pass http://unix:/var/www/civil_service/gunicorn.sock;
    }
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/civil_service /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Step 6: Setup SSL (Let's Encrypt)
```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx -y

# Get SSL certificate
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com

# Auto-renewal
sudo certbot renew --dry-run
```

---

## Post-Deployment Checklist

### Verify Everything Works
- [ ] Website loads at https://yourdomain.com
- [ ] Login page works
- [ ] Admin can login
- [ ] Employee can login
- [ ] Static files load correctly
- [ ] Media files (images) display
- [ ] All pages accessible
- [ ] Forms submit correctly
- [ ] Export functions work
- [ ] Charts display properly

### Security Checks
- [ ] HTTPS enabled and working
- [ ] HTTP redirects to HTTPS
- [ ] DEBUG = False
- [ ] SECRET_KEY is secure and from environment
- [ ] Database password is secure
- [ ] File permissions are correct
- [ ] Firewall configured (UFW)

### Performance Checks
- [ ] Static files cached properly
- [ ] Gzip compression enabled
- [ ] Database queries optimized
- [ ] Page load times acceptable

### Monitoring Setup
- [ ] Error logging configured
- [ ] Uptime monitoring (optional)
- [ ] Performance monitoring (optional)
- [ ] Database backups scheduled

---

## Maintenance Tasks

### Daily
- Monitor error logs
- Check system resources

### Weekly
- Review user activity
- Check for security updates
- Backup database

### Monthly
- Update dependencies
- Review performance metrics
- Clean up old logs

---

## Backup Strategy

### Database Backup
```bash
# Create backup script
sudo nano /usr/local/bin/backup_db.sh
```

```bash
#!/bin/bash
BACKUP_DIR="/var/backups/civil_service"
DATE=$(date +%Y%m%d_%H%M%S)
mkdir -p $BACKUP_DIR
pg_dump civil_service_db > $BACKUP_DIR/db_backup_$DATE.sql
# Keep only last 7 days
find $BACKUP_DIR -name "db_backup_*.sql" -mtime +7 -delete
```

```bash
# Make executable
sudo chmod +x /usr/local/bin/backup_db.sh

# Add to crontab (daily at 2 AM)
sudo crontab -e
0 2 * * * /usr/local/bin/backup_db.sh
```

### Media Files Backup
```bash
# Backup media files
rsync -av /var/www/civil_service/media/ /var/backups/civil_service/media/
```

---

## Troubleshooting

### Issue: 502 Bad Gateway
**Solution**: Check gunicorn status
```bash
sudo systemctl status gunicorn
sudo systemctl restart gunicorn
```

### Issue: Static files not loading
**Solution**: Collect static files and check nginx config
```bash
python manage.py collectstatic --noinput
sudo nginx -t
sudo systemctl restart nginx
```

### Issue: Database connection error
**Solution**: Check database credentials and service
```bash
sudo systemctl status postgresql
# Verify credentials in settings.py
```

### Issue: Permission denied
**Solution**: Fix file permissions
```bash
sudo chown -R www-data:www-data /var/www/civil_service
sudo chmod -R 755 /var/www/civil_service
```

---

## Environment Variables

### Create .env file
```bash
# /var/www/civil_service/.env
SECRET_KEY=your-very-long-secret-key-here
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
DB_NAME=civil_service_db
DB_USER=civil_service_user
DB_PASSWORD=your-db-password
DB_HOST=localhost
DB_PORT=5432
EMAIL_USER=your-email@gmail.com
EMAIL_PASSWORD=your-app-password
```

### Update settings.py to use .env
```python
from decouple import config

SECRET_KEY = config('SECRET_KEY')
DEBUG = config('DEBUG', default=False, cast=bool)
ALLOWED_HOSTS = config('ALLOWED_HOSTS').split(',')
```

---

## Quick Commands

### Restart Services
```bash
sudo systemctl restart gunicorn
sudo systemctl restart nginx
```

### View Logs
```bash
# Gunicorn logs
sudo journalctl -u gunicorn -f

# Nginx logs
sudo tail -f /var/log/nginx/error.log
sudo tail -f /var/log/nginx/access.log

# Django logs
tail -f /path/to/logs/django_errors.log
```

### Update Application
```bash
cd /var/www/civil_service
source venv/bin/activate
git pull  # or upload new files
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
sudo systemctl restart gunicorn
```

---

## Status

**Checklist Status**: Ready to Use  
**Deployment Difficulty**: Medium  
**Estimated Time**: 2-3 hours  

---

**Your project is ready for production deployment!** 🚀
