#!/usr/bin/env python3
"""
Bookstore Database Import Script
Imports generated book data into the PostgreSQL/SQLite database.
Run this after setup_db.sh has created the database and schema.
"""

import os
import sys
import csv
import subprocess
import tempfile
from pathlib import Path
from datetime import datetime

# Add script directory to path for imports
SCRIPT_DIR = Path(__file__).parent.absolute()
IMPORT_DIR = SCRIPT_DIR / "import_data"


def load_env():
    """Load configuration from .env file."""
    env_file = SCRIPT_DIR / ".env"
    config = {}

    if env_file.exists():
        with open(env_file) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, value = line.split("=", 1)
                    config[key.strip()] = value.strip()

    # Environment variables override .env
    for key in ["DB_TYPE", "PG_HOST", "PG_PORT", "PG_DBNAME", "PG_USER", "PG_PASSWORD", "SQLITE_DB_PATH"]:
        if key in os.environ:
            config[key] = os.environ[key]

    # Defaults
    config.setdefault("DB_TYPE", "postgresql")
    config.setdefault("PG_HOST", "localhost")
    config.setdefault("PG_PORT", "5432")
    config.setdefault("PG_DBNAME", "webshop")
    config.setdefault("PG_USER", "postgres")
    config.setdefault("PG_PASSWORD", "")
    config.setdefault("SQLITE_DB_PATH", str(SCRIPT_DIR / "webshop.sqlite"))

    return config


def run_sql_file_pg(config, sql_file):
    """Run SQL file against PostgreSQL."""
    env = os.environ.copy()
    env["PGPASSWORD"] = config.get("PG_PASSWORD", "")

    cmd = [
        "psql",
        "-h", config["PG_HOST"],
        "-p", config["PG_PORT"],
        "-U", config["PG_USER"],
        "-d", config["PG_DBNAME"],
        "-f", str(sql_file),
        "-v", "ON_ERROR_STOP=1"
    ]

    result = subprocess.run(cmd, env=env, capture_output=True, text=True)
    return result.returncode == 0, result.stdout, result.stderr


def run_sql_file_sqlite(config, sql_file):
    """Run SQL file against SQLite."""
    db_path = config["SQLITE_DB_PATH"]

    # Convert PostgreSQL SQL to SQLite-compatible
    with open(sql_file) as f:
        sql = f.read()

    # Basic conversions
    sql = sql.replace("BIGINT GENERATED ALWAYS AS IDENTITY", "INTEGER PRIMARY KEY AUTOINCREMENT")
    sql = sql.replace("BIGINT", "INTEGER")
    sql = sql.replace("TIMESTAMPTZ", "DATETIME")
    sql = sql.replace("NUMERIC(9,6)", "REAL")
    sql = sql.replace("BYTEA", "BLOB")
    sql = sql.replace("CHAR(3)", "VARCHAR(3)")
    sql = sql.replace("LOWER(email)", "email")
    sql = sql.replace("NOW()", "datetime('now')")
    sql = sql.replace("ON CONFLICT (id) DO NOTHING", "ON CONFLICT DO NOTHING")
    sql = sql.replace("ON CONFLICT (isbn) DO NOTHING", "ON CONFLICT DO NOTHING")
    sql = sql.replace("ON CONFLICT DO NOTHING;", "ON CONFLICT DO NOTHING;")

    # Remove PostgreSQL-specific statements
    lines = sql.split("\n")
    filtered = []
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("CREATE EXTENSION"):
            continue
        if stripped.startswith("CREATE ROLE"):
            continue
        if stripped.startswith("GRANT "):
            continue
        if stripped.startswith("COMMENT ON"):
            continue
        filtered.append(line)
    sql = "\n".join(filtered)

    # Write temporary SQLite file
    temp_sql = IMPORT_DIR / "import_books_sqlite.sql"
    with open(temp_sql, "w") as f:
        f.write(sql)

    cmd = ["sqlite3", db_path, f".read {temp_sql}"]
    result = subprocess.run(cmd, capture_output=True, text=True)

    # Clean up
    temp_sql.unlink(missing_ok=True)

    return result.returncode == 0, result.stdout, result.stderr


def truncate_tables_pg(config):
    """Truncate import tables in reverse dependency order for idempotent re-runs."""
    env = os.environ.copy()
    env["PGPASSWORD"] = config.get("PG_PASSWORD", "")
    # Reverse order: children first, then parents
    tables = [
        "book_image_translations", "book_images", "book_translations",
        "books", "categories", "suppliers", "publishers",
    ]
    table_list = ", ".join(tables)
    cmd = [
        "psql",
        "-h", config["PG_HOST"],
        "-p", config["PG_PORT"],
        "-U", config["PG_USER"],
        "-d", config["PG_DBNAME"],
        "-c", f"TRUNCATE TABLE {table_list} RESTART IDENTITY CASCADE;",
    ]
    result = subprocess.run(cmd, env=env, capture_output=True, text=True)
    return result.returncode == 0, result.stdout, result.stderr


def truncate_tables_sqlite(config):
    """Delete all rows from import tables in reverse dependency order."""
    db_path = config["SQLITE_DB_PATH"]
    tables = [
        "book_image_translations", "book_images", "book_translations",
        "books", "categories", "suppliers", "publishers",
    ]
    for table in tables:
        cmd = ["sqlite3", db_path, f"DELETE FROM {table};"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            return False, "", result.stderr
    return True, "", ""


def import_csv_pg(config, table, csv_file, columns):
    """Import CSV into PostgreSQL using COPY."""
    env = os.environ.copy()
    env["PGPASSWORD"] = config.get("PG_PASSWORD", "")

    # Special handling for tables with UUID FK to books.id where CSV uses book_isbn
    if table in ("book_translations", "book_images"):
        return _import_isbn_fk_table_pg(config, table, csv_file, columns)

    # Build COPY command
    col_list = ", ".join(columns)
    cmd = [
        "psql",
        "-h", config["PG_HOST"],
        "-p", config["PG_PORT"],
        "-U", config["PG_USER"],
        "-d", config["PG_DBNAME"],
        "-c", f"\\COPY {table} ({col_list}) FROM '{csv_file}' WITH CSV HEADER"
    ]

    result = subprocess.run(cmd, env=env, capture_output=True, text=True)
    return result.returncode == 0, result.stdout, result.stderr


def _import_isbn_fk_table_pg(config, table, csv_file, columns):
    """Import a table whose FK column is book_id (UUID) but CSV provides book_isbn.

    Strategy:
    1. Create a temp staging table with book_isbn as text
    2. COPY CSV into staging table
    3. INSERT INTO real table resolving book_isbn -> books.id via JOIN
    4. Drop staging table
    """
    env = os.environ.copy()
    env["PGPASSWORD"] = config.get("PG_PASSWORD", "")

    # Build column list excluding book_isbn (replace with resolved book_id)
    real_cols = [c for c in columns if c != "book_isbn"]

    sql_commands = []

    # 1. Create staging table
    staging_cols = ", ".join(f"{c} TEXT" for c in columns)
    sql_commands.append(f"CREATE TEMP TABLE stage_{table} ({staging_cols}) ON COMMIT DROP;")

    # 2. Copy CSV into staging
    col_list = ", ".join(columns)
    sql_commands.append(f"\\COPY stage_{table} ({col_list}) FROM '{csv_file}' WITH CSV HEADER")

    # 3. Insert into real table resolving ISBN->UUID
    if table == "book_translations":
        # book_translations: (book_id, language_code, title, description)
        # Unique constraint: (book_id, language_code)
        insert_cols = ", ".join(real_cols)
        sql_commands.append(f"""
            INSERT INTO {table} ({insert_cols})
            SELECT s.book_id, s.language_code, s.title, s.description
            FROM stage_{table} s
            JOIN books b ON b.isbn = s.book_isbn
            ON CONFLICT (book_id, language_code) DO NOTHING;
        """)
    elif table == "book_images":
        # book_images: (book_id, image_path, display_order, is_primary)
        # Unique constraint: (book_id) WHERE is_primary = TRUE
        insert_cols = ", ".join(real_cols)
        sql_commands.append(f"""
            INSERT INTO {table} ({insert_cols})
            SELECT s.book_id, s.image_path, s.display_order, s.is_primary
            FROM stage_{table} s
            JOIN books b ON b.isbn = s.book_isbn
            ON CONFLICT DO NOTHING;
        """)

    # Write SQL to a temp file and execute
    with tempfile.NamedTemporaryFile(mode="w", suffix=".sql", delete=False) as tf:
        tf.write("\n".join(sql_commands))
        tf_path = tf.name

    try:
        cmd = [
            "psql",
            "-h", config["PG_HOST"],
            "-p", config["PG_PORT"],
            "-U", config["PG_USER"],
            "-d", config["PG_DBNAME"],
            "-v", "ON_ERROR_STOP=1",
            "-f", tf_path,
        ]
        result = subprocess.run(cmd, env=env, capture_output=True, text=True)
        return result.returncode == 0, result.stdout, result.stderr
    finally:
        os.unlink(tf_path)


def import_csv_sqlite(config, table, csv_file, columns):
    """Import CSV into SQLite."""
    db_path = config["SQLITE_DB_PATH"]

    # Special handling for tables with UUID FK to books.id where CSV uses book_isbn
    if table in ("book_translations", "book_images"):
        return _import_isbn_fk_table_sqlite(config, table, csv_file, columns)

    # Use sqlite3 .import command
    cmd = [
        "sqlite3", db_path,
        "-cmd", ".mode csv",
        "-cmd", f".import {csv_file} {table}"
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.returncode == 0, result.stdout, result.stderr


def _import_isbn_fk_table_sqlite(config, table, csv_file, columns):
    """Import a table whose FK column is book_id (UUID) but CSV provides book_isbn."""
    db_path = config["SQLITE_DB_PATH"]

    # Build column list excluding book_isbn (replace with resolved book_id)
    real_cols = [c for c in columns if c != "book_isbn"]
    real_cols_list = ", ".join(real_cols)

    # Create staging table
    staging_cols = ", ".join(f"{c} TEXT" for c in columns)

    # Insert into real table resolving ISBN->UUID
    if table == "book_translations":
        insert_sql = f"""
            INSERT INTO {table} ({real_cols_list})
            SELECT s.book_id, s.language_code, s.title, s.description
            FROM stage_{table} s
            JOIN books b ON b.isbn = s.book_isbn;
        """
    elif table == "book_images":
        insert_sql = f"""
            INSERT INTO {table} ({real_cols_list})
            SELECT s.book_id, s.image_path, s.display_order, s.is_primary
            FROM stage_{table} s
            JOIN books b ON b.isbn = s.book_isbn;
        """

    # Combine all SQL into one script
    setup_sql = f"CREATE TEMP TABLE stage_{table} ({staging_cols});\n"
    full_sql = setup_sql + insert_sql + "\n"

    # Write to temp SQL file
    with tempfile.NamedTemporaryFile(mode="w", suffix=".sql", delete=False) as tf:
        tf.write(full_sql)
        tf_path = tf.name

    try:
        # Step 1: Create staging table and import CSV
        step1_cmd = [
            "sqlite3", db_path,
            "-cmd", setup_sql.strip(),
            "-cmd", ".mode csv",
            "-cmd", f".import {csv_file} stage_{table}",
        ]
        result = subprocess.run(step1_cmd, capture_output=True, text=True)
        if result.returncode != 0:
            return False, "", result.stderr

        # Step 2: Run the insert SQL
        step2_cmd = ["sqlite3", db_path, insert_sql]
        result = subprocess.run(step2_cmd, capture_output=True, text=True)
        return result.returncode == 0, result.stdout, result.stderr
    finally:
        os.unlink(tf_path)


def check_tables_exist_pg(config):
    """Check if tables already exist in PostgreSQL."""
    env = os.environ.copy()
    env["PGPASSWORD"] = config.get("PG_PASSWORD", "")

    cmd = [
        "psql",
        "-h", config["PG_HOST"],
        "-p", config["PG_PORT"],
        "-U", config["PG_USER"],
        "-d", config["PG_DBNAME"],
        "-t", "-c", "SELECT count(*) FROM information_schema.tables WHERE table_schema = 'public' AND table_name = 'books';"
    ]

    result = subprocess.run(cmd, env=env, capture_output=True, text=True)
    return result.returncode == 0 and result.stdout.strip() == "1"


def check_tables_exist_sqlite(config):
    """Check if tables already exist in SQLite."""
    db_path = config["SQLITE_DB_PATH"]

    cmd = ["sqlite3", db_path, "SELECT count(*) FROM sqlite_master WHERE type='table' AND name='books';"]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.returncode == 0 and result.stdout.strip() == "1"


def run_schema(config):
    """Run the schema.sql to create tables."""
    schema_file = SCRIPT_DIR / "schema.sql"

    if config["DB_TYPE"] == "postgresql":
        return run_sql_file_pg(config, schema_file)
    else:
        return run_sql_file_sqlite(config, schema_file)


def import_data(config):
    """Import all CSV data."""
    print("Importing data...")

    # Truncate tables first for idempotent re-runs
    if config["DB_TYPE"] == "postgresql":
        ok, stdout, stderr = truncate_tables_pg(config)
    else:
        ok, stdout, stderr = truncate_tables_sqlite(config)
    if not ok:
        print(f"  WARNING: Truncate failed: {stderr}")
    else:
        print("  Truncated existing data for clean re-import")

    # Define import order (respecting foreign keys)
    imports = [
        ("publishers", "publishers.csv", ["id", "name", "website", "created_at"]),
        ("suppliers", "suppliers.csv", ["id", "name", "website", "created_at"]),
        ("categories", "categories.csv", ["id", "name", "parent_id", "created_at"]),
        ("books", "books.csv", [
            "isbn", "sku", "title", "author", "edition",
            "publisher_id", "supplier_id", "category_id",
            "publication_year", "pages", "format", "language_code",
            "price_cents", "currency", "stock_quantity",
            "weight_grams", "dimensions", "description", "is_active"
        ]),
        # book_translations uses book_id (UUID FK to books.id); CSV has book_isbn
        # We resolve ISBN->UUID via SQL subquery in import_csv_pg
        ("book_translations", "book_translations.csv", ["book_isbn", "language_code", "title", "description"]),
        # book_images uses book_id (UUID FK to books.id); CSV has book_isbn
        ("book_images", "book_images.csv", ["book_isbn", "image_path", "display_order", "is_primary"]),
        # book_image_translations uses image_id (UUID FK to book_images.id)
        ("book_image_translations", "book_image_translations.csv", ["image_id", "language_code", "alt_text"]),
    ]

    success_count = 0
    for table, csv_file, columns in imports:
        csv_path = IMPORT_DIR / csv_file
        if not csv_path.exists():
            print(f"  SKIP {table}: {csv_file} not found")
            continue

        print(f"  Importing {table} from {csv_file}...")

        if config["DB_TYPE"] == "postgresql":
            ok, stdout, stderr = import_csv_pg(config, table, str(csv_path), columns)
        else:
            ok, stdout, stderr = import_csv_sqlite(config, table, str(csv_path), columns)

        if ok:
            print(f"    OK")
            success_count += 1
        else:
            print(f"    FAILED: {stderr}")

    return success_count == len(imports)


def main():
    print("=" * 60)
    print("Bookstore Database Import")
    print("=" * 60)

    # Load configuration
    config = load_env()
    print(f"Database type: {config['DB_TYPE']}")
    if config["DB_TYPE"] == "postgresql":
        print(f"Host: {config['PG_HOST']}:{config['PG_PORT']}")
        print(f"Database: {config['PG_DBNAME']}")
        print(f"User: {config['PG_USER']}")
    else:
        print(f"SQLite file: {config['SQLITE_DB_PATH']}")

    # Check if import data exists
    if not IMPORT_DIR.exists():
        print(f"\nERROR: Import directory not found: {IMPORT_DIR}")
        print("Run generate_import.py first to create the data files.")
        sys.exit(1)

    # Check if tables exist
    if config["DB_TYPE"] == "postgresql":
        tables_exist = check_tables_exist_pg(config)
    else:
        tables_exist = check_tables_exist_sqlite(config)

    if not tables_exist:
        print("\nTables not found. Running schema.sql first...")
        ok, stdout, stderr = run_schema(config)
        if not ok:
            print(f"Schema creation failed: {stderr}")
            sys.exit(1)
        print("Schema created successfully.")
    else:
        print("\nTables already exist. Skipping schema creation.")

    # Import data
    print("\nStarting data import...")
    if import_data(config):
        print("\n" + "=" * 60)
        print("Import completed successfully!")
        print("=" * 60)
    else:
        print("\n" + "=" * 60)
        print("Import completed with errors.")
        print("=" * 60)
        sys.exit(1)


if __name__ == "__main__":
    main()