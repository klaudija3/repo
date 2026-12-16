# Bookstore Database Setup — Debian / Ubuntu

> **REPO_DIR**: The directory where you cloned the git repository. Replace `$REPO_DIR` with your actual path (e.g., `/home/yourname/Documents/RPO/devrepo`) or export it: `export REPO_DIR=/path/to/devrepo`

This guide covers installing PostgreSQL and setting up the webshop database on Debian, Ubuntu, Linux Mint, Pop!_OS, and similar Debian-based distributions.

## 1. Install System Dependencies

```bash
sudo apt update
sudo apt install -y \
    postgresql \
    postgresql-contrib \
    libpq-dev \
    python3-dev \
    build-essential \
    python3-pip \
    python3-venv
```

## 2. Create the Database

From the `devrepo/database` directory:

```bash
cd $REPO_DIR/database
chmod +x setup_db.sh
./setup_db.sh --install-pg --non-interactive
```

This script:
- Installs PostgreSQL if not present
- Creates the `webshop` database
- Runs `schema.sql` to create all 27 tables + 25+ languages
- Saves connection info to `.db_config`

## 3. Import Seed Data (Optional)

```bash
./setup_and_import.sh --non-interactive
```

This generates 1000+ books with Slovenian and English translations, then imports them into the database.

## 4. Configure the Backend

From `devrepo/backend`:

```bash
cd $REPO_DIR/backend

# Copy database config from database setup
# The .db_config file contains PG_HOST, PG_PORT, PG_DBNAME, PG_USER, PG_PASSWORD

# Create .env
cp .env.example .env

# Edit .env with your values:
#   DB_HOST=localhost
#   DB_PORT=5432
#   DB_NAME=webshop
#   DB_USER=postgres
#   DB_PASSWORD=<from .db_config or empty for peer auth>

# Generate encryption keys
openssl rand -base64 32  # ENCRYPTION_KEY
openssl rand -base64 32  # SECRET_KEY
openssl rand -base64 32  # JWT_SECRET_KEY
```

Or run the interactive wizard:

```bash
chmod +x setup_env.sh
./setup_env.sh
```

## 5. Install Python Dependencies

```bash
# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-test.txt  # for testing
```

## 6. Run the Backend

```bash
# Development
export FLASK_ENV=development
python3 app.py

# Production
export FLASK_ENV=production
gunicorn -w 4 -b 0.0.0.0:3000 "app:create_app('production')"
```

## 7. Verify

```bash
curl http://localhost:3000/health
# {"status": "healthy"}
```

## Troubleshooting

### pg_config.h not found

```bash
sudo apt install -y libpq-dev
```

### Peer authentication failed

If you get `Peer authentication failed for user "postgres"`, either:
- Set a password for the postgres user in PostgreSQL, or
- Use `sudo -u postgres psql` to connect, or
- Change `pg_hba.conf` to use `trust` or `md5` authentication

### Database already exists

The setup script handles this gracefully. Use `--force` to drop and recreate:

```bash
./setup_db.sh --force --non-interactive
```

---

## Re-running the Setup

The setup script is idempotent:

```bash
# Safe to re-run - won't fail if database exists
./setup_db.sh --non-interactive

# Force clean re-import of seed data
./setup_and_import.sh --non-interactive
```