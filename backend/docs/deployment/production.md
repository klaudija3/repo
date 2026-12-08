# Production Deployment

## Overview

This guide covers deploying the Bookstore backend to production.

## Prerequisites

- Linux server (Ubuntu 22.04+ recommended)
- PostgreSQL 15+
- Redis 7+ (for rate limiting)
- Nginx (reverse proxy)
- SSL certificates (Let's Encrypt or purchased)
- Domain name

## Architecture

```
Client → Nginx (SSL, static) → Gunicorn (Flask) → PostgreSQL + Redis
```

---

## Server Setup

### 1. System Packages
```bash
sudo apt update && sudo apt install -y \
    python3.11 python3.11-venv python3.11-dev \
    postgresql-15 postgresql-client-15 \
    redis-server nginx certbot python3-certbot-nginx \
    build-essential libpq-dev
```

### 2. PostgreSQL
```bash
sudo -u postgres createuser --pwprompt bookstore
sudo -u postgres createdb -O bookstore webshop
# Configure /etc/postgresql/15/main/pg_hba.conf for md5 auth
sudo systemctl restart postgresql
```

### 3. Redis
```bash
sudo systemctl enable redis-server
sudo systemctl start redis-server
# Configure /etc/redis/redis.conf: requirepass yourpassword
sudo systemctl restart redis
```

### 4. Application User
```bash
sudo useradd -m -s /bin/bash bookstore
sudo usermod -aG www-data bookstore
```

---

## Application Deployment

### 1. Clone & Setup
```bash
sudo -u bookstore -i
cd /home/bookstore
git clone https://github.com/yourorg/bookstore.git
cd bookstore/backend

# Create virtualenv
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install gunicorn

# Production .env
cp .env.example .env
# Edit with production values (see env-config.md)
```

### 2. Database Migration
```bash
# Run migrations
python -c "from migrations import run_all_migrations; run_all_migrations()"

# Or use Flask-Migrate (if configured)
flask db upgrade
```

### 3. Gunicorn Service
```bash
sudo tee /etc/systemd/system/bookstore.service <<EOF
[Unit]
Description=Bookstore Flask App
After=network.target postgresql.service redis.service

[Service]
Type=notify
User=bookstore
Group=www-data
WorkingDirectory=/home/bookstore/bookstore/backend
Environment=PATH=/home/bookstore/bookstore/backend/.venv/bin
Environment=FLASK_ENV=production
ExecStart=/home/bookstore/bookstore/backend/.venv/bin/gunicorn \
    -w 4 \
    -b 127.0.0.1:3000 \
    --access-logfile /var/log/bookstore/access.log \
    --error-logfile /var/log/bookstore/error.log \
    --timeout 120 \
    --keep-alive 5 \
    "app:create_app('production')"
ExecReload=/bin/kill -s HUP \$MAINPID
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

sudo mkdir -p /var/log/bookstore
sudo chown bookstore:www-data /var/log/bookstore

sudo systemctl daemon-reload
sudo systemctl enable bookstore
sudo systemctl start bookstore
```

---

## Nginx Configuration

```bash
sudo tee /etc/nginx/sites-available/bookstore <<EOF
server {
    listen 80;
    server_name api.bookstore.com;

    # Redirect HTTP to HTTPS
    return 301 https://\$server_name\$request_uri;
}

server {
    listen 443 ssl http2;
    server_name api.bookstore.com;

    ssl_certificate /etc/letsencrypt/live/api.bookstore.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/api.bookstore.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    # Security headers
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;

    # Rate limiting
    limit_req_zone \$binary_remote_addr zone=api:10m rate=100r/s;
    limit_req zone=api burst=200 nodelay;

    # Proxy to Gunicorn
    location / {
        proxy_pass http://127.0.0.1:3000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_set_header X-Forwarded-Host \$host;
        proxy_set_header X-Forwarded-Port \$server_port;
        proxy_read_timeout 120s;
        proxy_send_timeout 120s;
    }

    # Health check (no rate limit)
    location /health {
        limit_req zone=off;
        proxy_pass http://127.0.0.1:3000;
        proxy_set_header Host \$host;
    }
}
EOF

sudo ln -s /etc/nginx/sites-available/bookstore /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### SSL Certificate
```bash
sudo certbot --nginx -d api.bookstore.com
# Auto-renewal: certbot renew --dry-run
```

---

## Monitoring & Logging

### Log Rotation
```bash
sudo tee /etc/logrotate.d/bookstore <<EOF
/var/log/bookstore/*.log {
    daily
    missingok
    rotate 30
    compress
    delaycompress
    notifempty
    create 0640 bookstore www-data
    sharedscripts
    postrotate
        systemctl reload bookstore > /dev/null 2>&1 || true
    endscript
}
EOF
```

### Health Check Endpoint
```bash
# Add to monitoring (Prometheus, Datadog, etc.)
curl -f https://api.bookstore.com/health || exit 1
```

---

## Backup Strategy

### Database
```bash
# Daily backup script
sudo tee /usr/local/bin/backup-bookstore.sh <<EOF
#!/bin/bash
DATE=\$(date +%F_%H-%M)
pg_dump -h localhost -U bookstore webshop | gzip > /backups/webshop_\$DATE.sql.gz
# Keep 30 days
find /backups -name "webshop_*.sql.gz" -mtime +30 -delete
EOF

chmod +x /usr/local/bin/backup-bookstore.sh
# Add to cron: 0 2 * * * /usr/local/bin/backup-bookstore.sh
```

### Application Files
```bash
# Backup .env and uploads (if any)
tar -czf /backups/bookstore_app_\$DATE.tar.gz /home/bookstore/bookstore/backend/.env
```

---

## Security Hardening

### Firewall
```bash
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw enable
```

### Fail2Ban
```bash
sudo apt install fail2ban
sudo tee /etc/fail2ban/jail.local <<EOF
[DEFAULT]
bantime = 3600
findtime = 600
maxretry = 5

[nginx-http-auth]
enabled = true

[nginx-limit-req]
enabled = true
filter = nginx-limit-req
action = iptables[name=nginx-limit-req, port="http,https", protocol=tcp]
logpath = /var/log/nginx/error.log
maxretry = 10
EOF
sudo systemctl restart fail2ban
```

---

## Deployment Checklist

- [ ] PostgreSQL configured with strong passwords
- [ ] Redis password set
- [ ] SSL certificates valid and auto-renewing
- [ ] Nginx rate limiting configured
- [ ] Gunicorn workers = CPU cores × 2
- [ ] Log rotation configured
- [ ] Daily DB backups scheduled
- [ ] Monitoring/alerting on health endpoint
- [ ] Firewall rules minimal
- [ ] Fail2Ban active
- [ ] `.env` file permissions 600
- [ ] Secrets not in code/repo
- [ ] Health check returns 200

---

## Rollback Procedure

```bash
# 1. Stop service
sudo systemctl stop bookstore

# 2. Restore database
gunzip -c /backups/webshop_20240115_02-00.sql.gz | psql -h localhost -U bookstore webshop

# 3. Restore .env if needed
cp /backups/bookstore_app_20240115_02-00.tar.gz /home/bookstore/bookstore/backend/.env

# 4. Start service
sudo systemctl start bookstore

# 5. Verify
curl https://api.bookstore.com/health
```