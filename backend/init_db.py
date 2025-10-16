"""
Database initialization script.

This script is kept for backward compatibility but it's recommended
to use Flask-Migrate for database migrations instead:

    flask db init
    flask db migrate -m "Initial migration"
    flask db upgrade

For development/testing purposes, this script can still be used.
"""

from database import engine, init_db
from models import Base, User, Dooh, Campaign, campaign_dooh_association


def initialize_database():
    """Initialize database by creating all tables"""
    print("Creating database tables...")
    init_db()
    print("Database tables created successfully!")


def drop_database():
    """Drop all tables (use with caution!)"""
    print("Dropping all database tables...")
    Base.metadata.drop_all(bind=engine)
    print("Database tables dropped successfully!")


def reset_database():
    """Reset database by dropping and recreating all tables"""
    drop_database()
    initialize_database()


if __name__ == '__main__':
    import sys

    if len(sys.argv) > 1:
        command = sys.argv[1]
        if command == 'init':
            initialize_database()
        elif command == 'drop':
            drop_database()
        elif command == 'reset':
            reset_database()
        else:
            print(f"Unknown command: {command}")
            print("Available commands: init, drop, reset")
            print("\nNote: It's recommended to use Flask-Migrate instead:")
            print("  flask db init")
            print("  flask db migrate -m 'Initial migration'")
            print("  flask db upgrade")
    else:
        # Default action is to initialize
        initialize_database()
