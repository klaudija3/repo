# Database Setup — Arch Linux

This guide covers installing PostgreSQL and setting up the webshop database on Arch Linux, Manjaro, and similar Arch-based distributions.

## 1. Install System Dependencies

```bash
sudo pacman -S --noconfirm \
    postgresql \
    python \
    python-pip \
    base-devel \
    postgresql-libs
```

## 2. Initialize and Start PostgreSQL

```bash
# Initialize the database cluster (if not already done)
sudo -u postgres initdb -D /var/lib/postgres/data 2>/dev/null || true

# Start and enable PostgreSQL
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

## 3. Create the Database

From the `devrepo/database` directory:

```bash
cd /home/kevin/Documents/RPO/devrepo/database
chmod +x setup_db.sh
./setup_db.sh --install-pg --non-interactive
```

## 4. Import Seed Data (Optional)

```bash
./setup_and_import.sh --non-interactive
```

## 5. Configure the Backend

```bash
cd /home/kevin/Documents/RPO/devrepo/backend
cp .env.example .env
# Edit .env with your database credentials

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-test.txt
```

## 6. Run

```bash
export FLASK_ENV=development
python3 app.py
```

Verify: `curl http://localhost:3000/health`