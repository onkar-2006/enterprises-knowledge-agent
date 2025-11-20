import sys
from sqlalchemy import text

# Adjust imports based on your relative path from the 'services' directory
# Assuming 'config' is one level up and 'database' is in the same directory
try:
    import os
    from pathlib import Path

    sys.path.append(str(Path(__file__).resolve().parents[2]))

    from backend.services.database import engine
    from backend.config import settings

except ImportError as e:
    print(
        f"ERROR: Failed to import necessary modules. Ensure you are running this from the project root or adjust the path hack. Error: {e}")
    sys.exit(1)


def test_database_connection():
    """
    Attempts to connect to the MySQL database and executes a simple, safe query.
    """
    print("--- Starting Minimal Database Connection Test ---")

    # Access the sensitive connection string
    db_url = settings.database.database_url.get_secret_value()
    print(f"Attempting to connect to: {settings.database.database_url.get_secret_value().split('@')[-1]}")

    try:
        # 1. Establish a connection
        with engine.connect() as connection:
            # 2. Execute a simple, safe query (checks connectivity and database state)
            result = connection.execute(text("SELECT VERSION()")).scalar()

            print("\n✅ Connection SUCCESSFUL!")
            print(f"   Database Name: {db_url.split('/')[-1]}")
            print(f"   MySQL Version: {result}")
            return True

    except Exception as e:
        print("\n❌ Connection FAILED!")
        print(f"   Error Type: {e.__class__.__name__}")
        print(f"   Details: {e}")
        print("\nCommon reasons for failure:")
        print("   - MySQL server is not running.")
        print("   - Incorrect hostname ('localhost' vs. Docker service name).")
        print("   - Firewall blocking port 3306.")
        print("   - Incorrect password or username.")
        return False

if __name__ == "__main__":
    if test_database_connection():
        sys.exit(0)
    else:
        sys.exit(1)