# Database Setup — macOS

> **REPO_DIR**: The directory where you cloned the git repository. Replace `$REPO_DIR` with your actual path (e.g., `/home/yourname/Documents/RPO/devrepo`) or export it: `export REPO_DIR=/path/to/devrepo`

This guide covers installing PostgreSQL and setting up the webshop database on macOS.

## 1. Install Homebrew (if not present)

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

## 2. Install PostgreSQL

```bash
brew install postgresql
brew services start postgresql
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

## Troubleshooting

### PostgreSQL not starting

```bash
brew services restart postgresql
```

### psql not found in PATH

```bash
export PATH="/opt/homebrew/opt/libpq/bin:$PATH"  # Apple Silicon
# or
export PATH="/usr/local/opt/libpq/bin:$PATH"     # Intel
```