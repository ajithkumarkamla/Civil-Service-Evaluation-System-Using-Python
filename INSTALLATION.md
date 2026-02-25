# Installation Guide

## Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

## Installation Steps

### 1. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run Setup Script
```bash
python setup.py
```

This will:
- Create database tables
- Create an admin user (username: admin, password: admin123)
- Generate sample data for testing

### 3. Start Development Server
```bash
python manage.py runserver
```

The application will be available at: http://127.0.0.1:8000/

## Default Credentials

### Admin Access
- Username: `admin`
- Password: `admin123`
- URL: http://127.0.0.1:8000/admin/

### Employee Access
- Username: `employee1` to `employee10`
- Password: `password123`
- URL: http://127.0.0.1:8000/

## Database Configuration

By default, the system uses SQLite. To use MySQL:

1. Install MySQL client:
```bash
pip install mysqlclient
```

2. Update `civil_service/settings.py`:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'civil_service_db',
        'USER': 'your_mysql_user',
        'PASSWORD': 'your_mysql_password',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

3. Create the database:
```sql
CREATE DATABASE civil_service_db CHARACTER SET utf8mb4;
```

4. Run migrations:
```bash
python manage.py migrate
```

## Troubleshooting

### Issue: Module not found
Solution: Ensure all dependencies are installed:
```bash
pip install -r requirements.txt
```

### Issue: Database errors
Solution: Delete db.sqlite3 and run setup again:
```bash
del db.sqlite3
python setup.py
```

### Issue: Static files not loading
Solution: Collect static files:
```bash
python manage.py collectstatic
```

## Next Steps

After installation:
1. Login as admin to configure departments and evaluation criteria
2. Add civil servants through the admin panel
3. Record attendance and performance evaluations
4. View analytics and reports on the dashboard
