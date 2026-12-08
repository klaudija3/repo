"""
Main Flask application entry point
Organizes app initialization, middleware, and blueprint registration
"""
import logging
import os
from flask import Flask, jsonify
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_jwt_extended import JWTManager

from config import config_dict, get_sqlalchemy_uri
from database import DatabaseManager
from routes import auth_bp, books_bp, cart_bp, checkout_bp, stores_bp
from email_service import init_mail
from services.encryption import init_encryption

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_app(config_name='default'):
    """Application factory function"""

    # Get configuration
    config = config_dict.get(config_name, config_dict['default'])

    # Create Flask app
    app = Flask(__name__)
    app.config['DEBUG'] = config.DEBUG
    app.config['TESTING'] = getattr(config, 'TESTING', False)
    app.config['SQLALCHEMY_DATABASE_URI'] = get_sqlalchemy_uri(config)
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SQLALCHEMY_ENGINE_OPTIONS'] = config.SQLALCHEMY_ENGINE_OPTIONS

    # JWT configuration
    app.config['JWT_SECRET_KEY'] = config.JWT_SECRET_KEY
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = config.JWT_ACCESS_TOKEN_EXPIRES
    app.config['JWT_REFRESH_TOKEN_EXPIRES'] = config.JWT_REFRESH_TOKEN_EXPIRES

    # Initialize JWT
    jwt = JWTManager(app)

    # Initialize CORS with allowed origins
    CORS(app, origins=config.CORS_ORIGINS, supports_credentials=True)

    # Initialize database
    DatabaseManager.init_db(config)

    # Initialize encryption
    init_encryption(config)

    # Run database migrations via Alembic
    logger.info("Running database migrations via Alembic...")
    try:
        from alembic import command
        from alembic.config import Config
        alembic_cfg = Config("alembic.ini")
        # Override sqlalchemy.url with the app's database URI
        alembic_cfg.set_main_option("sqlalchemy.url", app.config['SQLALCHEMY_DATABASE_URI'])
        command.upgrade(alembic_cfg, "head")
        logger.info("✓ All migrations completed successfully")
    except Exception as e:
        logger.warning(f"⚠ Migration error: {str(e)}")

    # Initialize email service
    init_mail(app)
    logger.info("✓ Email service initialized")

    # Initialize rate limiter
    limiter = Limiter(
        app=app,
        key_func=get_remote_address,
        default_limits=["200 per day", "50 per hour"],
        storage_uri="memory://"
    )

    # Register request/response middleware
    register_middleware(app, config)

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(books_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(checkout_bp)
    app.register_blueprint(stores_bp)

    # Register error handlers
    register_error_handlers(app)

    # Register utility routes
    register_utility_routes(app)

    # Cleanup on shutdown
    @app.teardown_appcontext
    def shutdown_session(exception=None):
        """Close database connections on app shutdown"""
        pass  # Connection pooling handles this automatically

    logger.info(f"Flask app created with config: {config_name}")
    return app


def register_middleware(app, config):
    """Register request/response middleware"""

    @app.before_request
    def log_request():
        """Log incoming requests"""
        from flask import request
        from flask_limiter.util import get_remote_address
        logger.info(f"Incoming request: {request.method} {request.path} from {get_remote_address()}")

    @app.after_request
    def security_headers(response):
        """Add security headers"""
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        return response


def register_error_handlers(app):
    """Register error handlers"""

    @app.errorhandler(400)
    def handle_bad_request(e):
        return jsonify({'error': 'Bad request'}), 400

    @app.errorhandler(401)
    def handle_auth_error(e):
        return jsonify({'error': 'Invalid or expired token'}), 401

    @app.errorhandler(403)
    def handle_forbidden_error(e):
        return jsonify({'error': 'Insufficient permissions'}), 403

    @app.errorhandler(404)
    def handle_not_found(e):
        return jsonify({'error': 'Endpoint not found'}), 404

    @app.errorhandler(429)
    def handle_rate_limit(e):
        logger.warning(f"Rate limit exceeded: {get_remote_address()}")
        return jsonify({'error': 'Too many requests. Please try again later'}), 429

    @app.errorhandler(500)
    def handle_internal_error(e):
        logger.error(f"Internal server error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500


def register_utility_routes(app):
    """Register utility routes"""

    @app.route('/health', methods=['GET'])
    def health_check():
        """Health check endpoint"""
        return jsonify({'status': 'healthy'}), 200

    @app.route('/', methods=['GET'])
    def index():
        """API root endpoint"""
        return jsonify({
            'name': 'Bookstore API',
            'version': '1.0.0',
            'endpoints': {
                'auth': '/auth',
                'books': '/api/books',
                'stores': '/api/stores',
                'health': '/health'
            }
        }), 200


if __name__ == '__main__':
    # Create app with environment config
    config_env = os.getenv('FLASK_ENV', 'development')
    app = create_app(config_env)

    # Run app
    app.run(host="0.0.0.0", port=3000, debug=app.config['DEBUG'])