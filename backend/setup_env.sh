#!/usr/bin/env bash
# Bookstore Backend - Interactive .env Setup Script
# Guides user through creating .env file from .env.example

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENV_FILE="${SCRIPT_DIR}/.env"
ENV_EXAMPLE="${SCRIPT_DIR}/.env.example"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

log_info() { echo -e "${BLUE}[INFO]${NC} $*"; }
log_success() { echo -e "${GREEN}[SUCCESS]${NC} $*"; }
log_warn() { echo -e "${YELLOW}[WARN]${NC} $*"; }
log_error() { echo -e "${RED}[ERROR]${NC} $*"; }
log_prompt() { echo -e "${CYAN}[PROMPT]${NC} $*"; }

# Generate secure random key
generate_key() {
    openssl rand -base64 32 2>/dev/null || python3 -c "import secrets, base64; print(base64.b64encode(secrets.token_bytes(32)).decode())"
}

# Read value with default
read_with_default() {
    local prompt="$1"
    local default="$2"
    local var_name="$3"
    local is_secret="${4:-false}"
    
    if [[ -n "$default" ]]; then
        log_prompt "$prompt [$default]: "
    else
        log_prompt "$prompt: "
    fi
    
    if [[ "$is_secret" == "true" ]]; then
        read -rs input
        echo
    else
        read -r input
    fi
    
    input="${input:-$default}"
    eval "$var_name=\"\$input\""
}

# Yes/No prompt
ask_yes_no() {
    local prompt="$1"
    local default="$2"
    local var_name="$3"
    
    local default_text="Y/n"
    [[ "$default" == "false" ]] && default_text="y/N"
    
    log_prompt "$prompt [$default_text]: "
    read -r input
    input="${input:-$default}"
    
    if [[ "${input,,}" =~ ^(y|yes)$ ]]; then
        eval "$var_name=\"true\""
    else
        eval "$var_name=\"false\""
    fi
}

main() {
    echo
    log_info "========================================"
    log_info "  Bookstore Backend - .env Setup Wizard  "
    log_info "========================================"
    echo
    log_info "This wizard will create a .env file with your configuration."
    log_info "Press Enter to accept defaults shown in [brackets]."
    echo

    # Check if .env already exists
    if [[ -f "$ENV_FILE" ]]; then
        log_warn ".env file already exists!"
        ask_yes_no "Overwrite existing .env?" "false" OVERWRITE
        if [[ "$OVERWRITE" != "true" ]]; then
            log_info "Keeping existing .env file."
            exit 0
        fi
    fi

    # Load defaults from .env.example if available
    local DEFAULTS=()
    if [[ -f "$ENV_EXAMPLE" ]]; then
        while IFS='=' read -r key value; do
            # Skip comments and empty lines
            [[ -z "$key" || "$key" =~ ^# ]] && continue
            # Only uncommented lines with values
            if [[ "$value" != \#* && -n "$value" ]]; then
                DEFAULTS+=("$key=$value")
            fi
        done < "$ENV_EXAMPLE"
    fi

    # Helper to get default value
    get_default() {
        local key="$1"
        for entry in "${DEFAULTS[@]}"; do
            if [[ "$entry" == "$key="* ]]; then
                echo "${entry#*=}"
                return
            fi
        done
        echo ""
    }

    echo
    log_info "--- Application Settings ---"
    read_with_default "Flask environment (development/production/testing)" "$(get_default FLASK_ENV)" FLASK_ENV false
    read_with_default "Enable debug mode (true/false)" "$(get_default DEBUG)" DEBUG false

    echo
    log_info "--- Security Keys (press Enter to auto-generate) ---"
    local secret_key_default=$(get_default SECRET_KEY)
    if [[ "$secret_key_default" == "your-flask-secret-key-change-in-production" ]]; then
        secret_key_default=""
    fi
    read_with_default "Flask SECRET_KEY (auto-generate if empty)" "$secret_key_default" SECRET_KEY
    if [[ -z "$SECRET_KEY" ]]; then
        SECRET_KEY=$(generate_key)
        log_info "Generated SECRET_KEY: $SECRET_KEY"
    fi

    local jwt_secret_default=$(get_default JWT_SECRET_KEY)
    if [[ "$jwt_secret_default" == "your-jwt-secret-key-change-in-production" ]]; then
        jwt_secret_default=""
    fi
    read_with_default "JWT_SECRET_KEY (auto-generate if empty)" "$jwt_secret_default" JWT_SECRET_KEY
    if [[ -z "$JWT_SECRET_KEY" ]]; then
        JWT_SECRET_KEY=$(generate_key)
        log_info "Generated JWT_SECRET_KEY: $JWT_SECRET_KEY"
    fi

    local enc_key_default=$(get_default ENCRYPTION_KEY)
    if [[ "$enc_key_default" == "your-base64-encoded-32-byte-key" ]]; then
        enc_key_default=""
    fi
    read_with_default "ENCRYPTION_KEY for AES-256-GCM (auto-generate if empty)" "$enc_key_default" ENCRYPTION_KEY
    if [[ -z "$ENCRYPTION_KEY" ]]; then
        ENCRYPTION_KEY=$(generate_key)
        log_info "Generated ENCRYPTION_KEY: $ENCRYPTION_KEY"
    fi

    echo
    log_info "--- Database (PostgreSQL) ---"
    read_with_default "Database host" "$(get_default DB_HOST)" DB_HOST false
    read_with_default "Database port" "$(get_default DB_PORT)" DB_PORT false
    read_with_default "Database name" "$(get_default DB_NAME)" DB_NAME false
    read_with_default "Database user" "$(get_default DB_USER)" DB_USER false
    read_with_default "Database password" "$(get_default DB_PASSWORD)" DB_PASSWORD true

    echo
    log_info "--- Email (SMTP) ---"
    read_with_default "SMTP server" "$(get_default MAIL_SERVER)" MAIL_SERVER false
    read_with_default "SMTP port (587 for TLS, 465 for SSL)" "$(get_default MAIL_PORT)" MAIL_PORT false
    
    local mail_use_tls_default=$(get_default MAIL_USE_TLS)
    if [[ "$MAIL_PORT" == "465" ]]; then
        mail_use_tls_default="false"
    fi
    ask_yes_no "Use TLS (STARTTLS)? (false = use SSL on port 465)" "$mail_use_tls_default" MAIL_USE_TLS
    
    read_with_default "SMTP username (email)" "$(get_default MAIL_USERNAME)" MAIL_USERNAME false
    read_with_default "SMTP password (app password!)" "$(get_default MAIL_PASSWORD)" MAIL_PASSWORD true
    read_with_default "Default sender email" "$(get_default MAIL_DEFAULT_SENDER)" MAIL_DEFAULT_SENDER false

    echo
    log_info "--- Frontend & CORS ---"
    read_with_default "Frontend URL (for email links)" "$(get_default FRONTEND_URL)" FRONTEND_URL false
    read_with_default "Allowed CORS origins (comma-separated)" "$(get_default ALLOWED_ORIGINS)" ALLOWED_ORIGINS false

    echo
    log_info "--- Optional: Sentry Error Tracking ---"
    ask_yes_no "Configure Sentry DSN?" "false" CONFIGURE_SENTRY
    if [[ "$CONFIGURE_SENTRY" == "true" ]]; then
        read_with_default "Sentry DSN" "" SENTRY_DSN
    else
        SENTRY_DSN=""
    fi

    echo
    log_info "--- Optional: Redis for Rate Limiting ---"
    ask_yes_no "Configure Redis URL for distributed rate limiting?" "false" CONFIGURE_REDIS
    if [[ "$CONFIGURE_REDIS" == "true" ]]; then
        read_with_default "Redis URL (e.g., redis://localhost:6379/0)" "" RATE_LIMIT_STORAGE_URL
    else
        RATE_LIMIT_STORAGE_URL="memory://"
    fi

    echo
    log_info "--- Writing .env file ---"
    
    cat > "$ENV_FILE" <<EOF
# =============================================================================
# BOOKSTORE BACKEND - ENVIRONMENT CONFIGURATION
# Generated by setup_env.sh on $(date)
# =============================================================================

# -----------------------------------------------------------------------------
# APPLICATION SETTINGS
# -----------------------------------------------------------------------------
FLASK_ENV=$FLASK_ENV
DEBUG=$DEBUG
SECRET_KEY=$SECRET_KEY

# -----------------------------------------------------------------------------
# JWT AUTHENTICATION
# -----------------------------------------------------------------------------
JWT_SECRET_KEY=$JWT_SECRET_KEY
ACCESS_TOKEN_EXPIRES=1800
REFRESH_TOKEN_EXPIRES=604800

# -----------------------------------------------------------------------------
# DATABASE (PostgreSQL)
# -----------------------------------------------------------------------------
DB_HOST=$DB_HOST
DB_PORT=$DB_PORT
DB_NAME=$DB_NAME
DB_USER=$DB_USER
DB_PASSWORD=$DB_PASSWORD
DB_POOL_SIZE=20
DB_MAX_OVERFLOW=40

# -----------------------------------------------------------------------------
# ENCRYPTION (for private user data - AES-256-GCM)
# -----------------------------------------------------------------------------
ENCRYPTION_KEY=$ENCRYPTION_KEY
ENCRYPTION_KEY_VERSION=1

# -----------------------------------------------------------------------------
# SECURITY & CORS
# -----------------------------------------------------------------------------
ALLOWED_ORIGINS=$ALLOWED_ORIGINS

# Optional: Sentry DSN for error tracking
SENTRY_DSN=$SENTRY_DSN

# -----------------------------------------------------------------------------
# RATE LIMITING (Flask-Limiter syntax: "X per minute/hour/day")
# -----------------------------------------------------------------------------
RATE_LIMIT_LOGIN=5 per minute
RATE_LIMIT_REGISTER=3 per hour
RATE_LIMIT_API=100 per hour

# Rate limiter storage - use Redis in production for distributed rate limiting
RATE_LIMIT_STORAGE_URL=$RATE_LIMIT_STORAGE_URL

# -----------------------------------------------------------------------------
# ACCOUNT LOCKOUT
# -----------------------------------------------------------------------------
MAX_LOGIN_ATTEMPTS=5
LOCKOUT_DURATION=900

# -----------------------------------------------------------------------------
# PASSWORD REQUIREMENTS
# -----------------------------------------------------------------------------
MIN_PASSWORD_LENGTH=10
REQUIRE_UPPERCASE=true
REQUIRE_NUMBERS=true
REQUIRE_SPECIAL_CHARS=true

# -----------------------------------------------------------------------------
# LOGGING
# -----------------------------------------------------------------------------
LOG_LEVEL=INFO

# -----------------------------------------------------------------------------
# EMAIL CONFIGURATION (Flask-Mail)
# -----------------------------------------------------------------------------
MAIL_SERVER=$MAIL_SERVER
MAIL_PORT=$MAIL_PORT
MAIL_USE_TLS=$MAIL_USE_TLS
MAIL_USE_SSL=false
MAIL_USERNAME=$MAIL_USERNAME
MAIL_PASSWORD=$MAIL_PASSWORD
MAIL_DEFAULT_SENDER=$MAIL_DEFAULT_SENDER

# Email token expiration (seconds)
EMAIL_VERIFICATION_EXPIRES=86400
PASSWORD_RESET_EXPIRES=3600

# -----------------------------------------------------------------------------
# FRONTEND URL (for email links)
# -----------------------------------------------------------------------------
FRONTEND_URL=$FRONTEND_URL

# -----------------------------------------------------------------------------
# PAGINATION
# -----------------------------------------------------------------------------
DEFAULT_PAGE_SIZE=20
MAX_PAGE_SIZE=100
EOF

    chmod 600 "$ENV_FILE"
    log_success "Configuration saved to .env (permissions set to 600)"
    echo
    log_info "========================================"
    log_success "Setup complete!"
    log_info "========================================"
    echo
    log_info "Your .env file has been created at: $ENV_FILE"
    log_info "You can now run the backend with: flask run"
    echo
    log_warn "IMPORTANT: Keep your .env file secure and never commit it to version control!"
    log_warn "The .env file is already in .gitignore."
}

main "$@"