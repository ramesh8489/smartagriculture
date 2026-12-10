# Smart Agriculture Management System — Production Deployment & Operations Guide

This document outlines the production architecture, security hardening, database backup and recovery procedures, and deployment runbooks for the **Smart Agriculture Management System**.

---

## 1. System Architecture Overview

```
 [Clients / Farmers / Agronomists]
                 │
                 ▼  (HTTPS Port 443)
       ┌──────────────────┐
       │   Nginx Proxy    │ ◄── SSL/TLS Termination (Certbot / Let's Encrypt)
       │  (Reverse Proxy) │ ◄── Serves Static Files (`/static/`) directly
       └────────┬─────────┘ ◄── Serves Protected Media (`/media/`)
                │
                ▼  (Unix Domain Socket / HTTP 8000)
       ┌──────────────────┐
       │ Gunicorn / ASGI  │  (Django WSGI/ASGI Worker Processes)
       └────────┬─────────┘
                │
       ┌────────┴─────────┐
       ▼                  ▼
┌──────────────┐   ┌──────────────┐
│  PostgreSQL  │   │ Redis Cache  │ (Optional session/cache tier)
│  (or SQLite) │   └──────────────┘
└──────────────┘
```

---

## 2. Server Setup (Ubuntu / Debian Linux)

### Step 2.1: System Packages & Python Setup
```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3-venv python3-pip python3-dev libpq-dev nginx curl git

# Create dedicated application service user
sudo useradd -m -d /home/farmmgmt -s /bin/bash farmmgmt
sudo su - farmmgmt
```

### Step 2.2: Clone Project & Virtual Environment
```bash
git clone <your-repository-url> /home/farmmgmt/app
cd /home/farmmgmt/app

python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn psycopg2-binary
```

### Step 2.3: Production Environment File Configuration
Copy the template and set strong credentials:
```bash
cp .env.example .env
nano .env
```
Generate a cryptographically secure key:
```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

In `.env`:
```ini
DJANGO_SECRET_KEY="<your-generated-50+-character-key>"
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS="yourdomain.com,www.yourdomain.com"
DJANGO_SECURE_SSL_REDIRECT=True
DJANGO_SESSION_COOKIE_SECURE=True
DJANGO_CSRF_COOKIE_SECURE=True
DJANGO_SECURE_HSTS_SECONDS=31536000
```

---

## 3. Database Migration & Static Files

### Step 3.1: Run Migrations & Collect Static Files
```bash
source venv/bin/activate

# Execute all pending migrations
python manage.py migrate

# Collect all CSS, JS, and font assets into staticfiles
python manage.py collectstatic --noinput

# Ensure admin account exists
python manage.py createsuperuser
```

### Step 3.2: Permissions on Media and Storage Directories
```bash
mkdir -p media/profile_photos media/disease_images/scans media/crop_images
chmod -R 755 media staticfiles
```

---

## 4. Gunicorn Systemd Service Configuration

Create `/etc/systemd/system/farmmgmt.service`:
```ini
[Unit]
Description=Gunicorn daemon for Smart Agriculture Management System
After=network.target

[Service]
User=farmmgmt
Group=www-data
WorkingDirectory=/home/farmmgmt/app
EnvironmentFile=/home/farmmgmt/app/.env
ExecStart=/home/farmmgmt/app/venv/bin/gunicorn \
          --workers 3 \
          --bind unix:/home/farmmgmt/app/farmmgmt.sock \
          --timeout 120 \
          farmmgmt.wsgi:application

[Install]
WantedBy=multi-user.target
```

Enable and start Gunicorn:
```bash
sudo systemctl daemon-reload
sudo systemctl start farmmgmt
sudo systemctl enable farmmgmt
```

---

## 5. Nginx Web Server Configuration

Create `/etc/nginx/sites-available/farmmgmt`:
```nginx
server {
    server_name yourdomain.com www.yourdomain.com;

    client_max_body_size 10M;

    # Static assets served directly with caching
    location /static/ {
        alias /home/farmmgmt/app/staticfiles/;
        expires 30d;
        add_header Cache-Control "public, no-transform";
    }

    # Uploaded media assets
    location /media/ {
        alias /home/farmmgmt/app/media/;
        expires 7d;
        add_header Cache-Control "public";
    }

    # Reverse proxy to Gunicorn WSGI socket
    location / {
        include proxy_params;
        proxy_pass http://unix:/home/farmmgmt/app/farmmgmt.sock;
    }
}
```

Enable site and restart Nginx:
```bash
sudo ln -s /etc/nginx/sites-available/farmmgmt /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Step 5.1: Enable Free SSL/TLS via Let's Encrypt
```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
```

---

## 6. Database Backup & Disaster Recovery Runbook

### Option A: SQLite Backups (Default Setup)
SQLite supports non-blocking live atomic backups using the SQLite online backup API:

#### 1. Daily Backup Command:
```bash
# Create timestamped backup snapshot
sqlite3 db.sqlite3 ".backup 'backups/db_backup_$(date +%Y%m%d_%H%M%S).sqlite3'"

# Compress snapshot
gzip backups/db_backup_*.sqlite3
```

#### 2. Automated Daily Cron Job:
Add to `crontab -e`:
```bash
0 2 * * * cd /home/farmmgmt/app && sqlite3 db.sqlite3 ".backup 'backups/db_backup_$(date +\%Y\%m\%d).sqlite3'" && gzip -f backups/db_backup_$(date +\%Y\%m\%d).sqlite3
```

#### 3. Disaster Restore Procedure:
```bash
# Stop application service
sudo systemctl stop farmmgmt

# Decompress and restore
gunzip -c backups/db_backup_20261009.sqlite3.gz > db.sqlite3

# Verify and restart
python manage.py check
sudo systemctl start farmmgmt
```

---

### Option B: PostgreSQL Backups (Production Scaling)

#### 1. Backup Command:
```bash
pg_dump -U postgres -h localhost -d farmmgmt | gzip > backups/postgres_$(date +%Y%m%d_%H%M%S).sql.gz
```

#### 2. Restore Command:
```bash
sudo systemctl stop farmmgmt
dropdb -U postgres -h localhost farmmgmt
createdb -U postgres -h localhost farmmgmt
gunzip -c backups/postgres_20261009.sql.gz | psql -U postgres -h localhost -d farmmgmt
sudo systemctl start farmmgmt
```

---

## 7. Production Verification & Smoke Testing Checklist

1. [ ] **Django System Checks**: Run `python manage.py check --deploy`.
2. [ ] **Automated Test Suite**: Run `python manage.py test` to ensure 100% pass rate.
3. [ ] **Static Assets**: Verify styles, icons, and Bootstrap scripts render correctly.
4. [ ] **Media Uploads**: Test uploading a plant leaf scan and profile photo (verify max 5 MB and valid image validation).
5. [ ] **In-App Alerts**: Verify notification badges render with unread count.
6. [ ] **Role Permissions**: Verify that non-admin farmers cannot access `/farmers/audit-logs/` or `/farmers/directory/` (HTTP 403 Forbidden).
7. [ ] **Audit Trail**: Confirm mutations and logins write records to the Activity Audit Ledger.
8. [ ] **PDF & Excel Exports**: Download Operations Master PDF and P&L Excel to confirm formatting and byte stream integrity.
