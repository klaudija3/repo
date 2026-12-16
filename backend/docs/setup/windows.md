# Database Setup — Windows

> **REPO_DIR**: The directory where you cloned the git repository. Replace `$REPO_DIR` with your actual path (e.g., `C:\Users\yourname\Documents\RPO\devrepo`) or set it: `set REPO_DIR=C:\path\to\devrepo`

This guide covers installing PostgreSQL and setting up the webshop database on Windows.

## 1. Install PostgreSQL

### Option A: Using the installer (recommended)

1. Download PostgreSQL from https://www.postgresql.org/download/windows/
2. Run the installer and follow the wizard
3. Note the password you set for the `postgres` user
4. Note the port (default: 5432)

### Option B: Using Chocolatey

```powershell
choco install postgresql
```

### Option C: Using Scoop

```powershell
scoop install postgresql
```

## 2. Add PostgreSQL to PATH

Make sure `psql.exe` is in your PATH. Common locations:

```
C:\Program Files\PostgreSQL\<version>\bin\
```

Add it to your system PATH or use the full path when running commands.

## 3. Create the Database

From the `devrepo/database` directory:

```powershell
cd $REPO_DIR/database
setup_db.bat --non-interactive
```

Or interactively:

```powershell
setup_db.bat
```

## 4. Import Seed Data (Optional)

```powershell
setup_and_import.bat  # or setup_and_import.sh if using Git Bash/WSL
```

> Note: `setup_and_import.bat` may not exist. You can run the Python import script directly:
> ```powershell
> python import_books.py
> ```

## 5. Configure the Backend

```powershell
cd $REPO_DIR/backend
copy .env.example .env
# Edit .env with your database credentials

# Create virtual environment
python -m venv venv
venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-test.txt
```

## 6. Run

```powershell
$env:FLASK_ENV="development"
python app.py
```

Verify: `curl http://localhost:3000/health` (or use PowerShell `Invoke-RestMethod`)

## Troubleshooting

### psql not recognized

Make sure PostgreSQL's `bin` directory is in your PATH:

```powershell
$env:PATH += ";C:\Program Files\PostgreSQL\15\bin"
```

### Connection refused

Ensure the PostgreSQL service is running:

```powershell
Get-Service postgresql* | Start-Service
```

### pg_config.h not found

If building `psycopg2` from source fails, install the build tools or use `psycopg2-binary` (already in requirements.txt):

```powershell
pip install psycopg2-binary
```