# Database Setup — openSUSE / SUSE Linux Enterprise

> **REPO_DIR**: The directory where you cloned the git repository. Replace `$REPO_DIR` with your actual path (e.g., `/home/yourname/Documents/RPO/devrepo`) or export it: `export REPO_DIR=/path/to/devrepo`

This guide covers installing PostgreSQL and setting up the webshop database on openSUSE Leap, Tumbleweed, and SUSE Linux Enterprise.

## 1. Install System Dependencies

```bash
sudo zypper install -y \
    postgresql \
    postgresql-devel \
    python3 \
    python3-pip \
    python3-devel \
    gcc \
    make
```

## 2. Initialize and Start PostgreSQL

```bash
# Start and enable PostgreSQL
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

## 3. Create the Database

From the `devrepo/database` directory:

```bash
cd $REPO_DIR/database
chmod +x setup_db.sh
./setup_db.sh --install-pg --non-interactive
```

## 4. Import Seed Data (Optional)

```bash
./setup_and_import.sh --non-interactive
```

## 5. Configure the Backend

```bash
cd $REPO_DIR/backend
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