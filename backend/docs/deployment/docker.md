# Docker Deployment

## Dockerfile

```dockerfile
# backend/Dockerfile
FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Create app user
RUN useradd -m -s /bin/bash appuser

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .
RUN chown -R appuser:appuser /app

USER appuser

EXPOSE 3000

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:3000", "app:create_app('production')"]
```

## Docker Compose

```yaml
# docker-compose.yml
version: '3.8'

services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: webshop
      POSTGRES_USER: bookstore
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U bookstore -d webshop"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    command: redis-server --requirepass ${REDIS_PASSWORD}
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  backend:
    build: ./backend
    environment:
      FLASK_ENV: production
      DB_HOST: postgres
      DB_PORT: 5432
      DB_NAME: webshop
      DB_USER: bookstore
      DB_PASSWORD: ${DB_PASSWORD}
      REDIS_URL: redis://:${REDIS_PASSWORD}@redis:6379/0
      JWT_SECRET_KEY: ${JWT_SECRET_KEY}
      ENCRYPTION_KEY: ${ENCRYPTION_KEY}
      SECRET_KEY: ${SECRET_KEY}
      MAIL_SERVER: ${MAIL_SERVER}
      MAIL_PORT: ${MAIL_PORT}
      MAIL_USE_TLS: ${MAIL_USE_TLS}
      MAIL_USERNAME: ${MAIL_USERNAME}
      MAIL_PASSWORD: ${MAIL_PASSWORD}
      MAIL_DEFAULT_SENDER: ${MAIL_DEFAULT_SENDER}
      FRONTEND_URL: ${FRONTEND_URL}
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    ports:
      - "3000:3000"
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./certs:/etc/letsencrypt:ro
    depends_on:
      - backend
    restart: unless-stopped

volumes:
  postgres_data:
  redis_data:
```

## Environment File (`.env`)

```bash
# Database
DB_PASSWORD=your-strong-db-password

# Redis
REDIS_PASSWORD=your-redis-password

# Security
SECRET_KEY=your-flask-secret
JWT_SECRET_KEY=your-jwt-secret
ENCRYPTION_KEY=your-base64-encryption-key

# Email
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=true
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
MAIL_DEFAULT_SENDER=noreply@bookstore.com

# Frontend
FRONTEND_URL=https://bookstore.com
```

## Build & Run

```bash
# Build
docker-compose build

# Start
docker-compose up -d

# Logs
docker-compose logs -f backend

# Migrate database
docker-compose exec backend python -c "from migrations import run_all_migrations; run_all_migrations()"

# Stop
docker-compose down

# Stop + remove volumes (DESTRUCTIVE)
docker-compose down -v
```

## Production Considerations

1. **Secrets**: Use Docker secrets or external vault (not `.env`)
2. **SSL**: Mount certs via volumes or use Traefik/Caddy
3. **Scaling**: Use `deploy.replicas` in swarm mode
4. **Backups**: Schedule `pg_dump` from postgres container
5. **Monitoring**: Add Prometheus exporter sidecar

## Quick Commands

```bash
# View logs
docker-compose logs -f --tail=100 backend

# Shell into backend
docker-compose exec backend bash

# Run migration
docker-compose exec backend python -c "from migrations import run_all_migrations; run_all_migrations()"

# Backup database
docker-compose exec postgres pg_dump -U bookstore webshop | gzip > backup_$(date +%F).sql.gz

# Restore database
gunzip -c backup_20240115.sql.gz | docker-compose exec -T postgres psql -U bookstore webshop
```