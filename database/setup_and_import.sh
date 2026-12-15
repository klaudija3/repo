#!/usr/bin/env bash
# Full Bookstore Database Setup + Import
# Runs setup_db.sh then imports all book data
# Usage: ./setup_and_import.sh [setup_db.sh options]
#
# Examples:
#   ./setup_and_import.sh                                  # Interactive setup + import
#   ./setup_and_import.sh --non-interactive                # Non-interactive setup + import
#   ./setup_and_import.sh --install-pg --non-interactive   # Install PG + setup + import
#   ./setup_and_import.sh --force --non-interactive        # Force recreate + import

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
BLUE='\033[0;34m'
NC='\033[0m'

log_info() { echo -e "${BLUE}[INFO]${NC} $*"; }
log_success() { echo -e "${GREEN}[SUCCESS]${NC} $*"; }
log_warn() { echo -e "${YELLOW}[WARN]${NC} $*"; }
log_error() { echo -e "${RED}[ERROR]${NC} $*"; }

main() {
    log_info "========================================"
    log_info "  Bookstore Full Setup + Import"
    log_info "========================================"
    echo

    # Step 1: Run database setup
    log_info "Step 1: Setting up database..."
    if ! "$SCRIPT_DIR/setup_db.sh" "$@"; then
        log_error "Database setup failed"
        exit 1
    fi
    log_success "Database setup complete"
    echo

    # Step 2: Generate import data if not exists
    if [[ ! -d "$SCRIPT_DIR/import_data" ]]; then
        log_info "Step 2: Generating import data..."
        if ! python3 "$SCRIPT_DIR/generate_import.py"; then
            log_error "Import data generation failed"
            exit 1
        fi
        log_success "Import data generated"
    else
        log_info "Step 2: Import data already exists, skipping generation"
    fi
    echo

    # Step 3: Import data
    log_info "Step 3: Importing book data..."
    if ! python3 "$SCRIPT_DIR/import_books.py"; then
        log_error "Data import failed"
        exit 1
    fi
    log_success "Data import complete"
    echo

    log_info "========================================"
    log_success "Full setup + import completed!"
    log_info "========================================"
    echo
    log_info "Your bookstore database is ready with 1000+ books."
    log_info "Check the database:"
    if [[ -f "$SCRIPT_DIR/.db_config" ]]; then
        source "$SCRIPT_DIR/.db_config"
        if [[ "$DB_TYPE" == "postgresql" ]]; then
            log_info "  psql -h \$PG_HOST -p \$PG_PORT -U \$PG_USER -d \$PG_DBNAME -c \"SELECT count(*) FROM books;\""
        else
            log_info "  sqlite3 \$SQLITE_DB_PATH \"SELECT count(*) FROM books;\""
        fi
    fi
}

main "$@"