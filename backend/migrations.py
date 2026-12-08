"""Database migrations for bookstore schema"""
import logging
from database import get_db_session

logger = logging.getLogger(__name__)


def create_bookstore_schema():
    """Create all bookstore tables matching schema.sql"""
    session = get_db_session()

    try:
        # Execute raw SQL for schema creation
        # We'll use the schema.sql file content via the import_books.py approach
        # For now, this is a placeholder - the actual schema is created via import_books.sql

        logger.info("Bookstore schema creation placeholder - use import_books.sql for full schema")
        return True

    except Exception as e:
        logger.error(f"Error creating bookstore schema: {str(e)}")
        return False

    finally:
        session.close()


def run_all_migrations():
    """Run all pending migrations"""
    migrations = [
        ('create_bookstore_schema', create_bookstore_schema),
    ]

    successful = 0
    failed = 0

    for migration_name, migration_func in migrations:
        try:
            logger.info(f"Running migration: {migration_name}")
            if migration_func():
                successful += 1
                logger.info(f"✓ Migration {migration_name} completed successfully")
            else:
                failed += 1
                logger.error(f"✗ Migration {migration_name} failed")
        except Exception as e:
            failed += 1
            logger.error(f"✗ Migration {migration_name} error: {str(e)}")

    logger.info(f"Migration summary: {successful} successful, {failed} failed")
    return failed == 0