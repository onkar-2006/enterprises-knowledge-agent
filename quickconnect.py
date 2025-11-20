import sys
from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError

# --- CORRECTED Hardcoded Database URL (using %40 for @ in the password) ---
DB_URL = "mysql+pymysql://root:Onkar%408625@localhost:3306/EmployeeManagement"


def test_direct_database_connection(url: str):
    """
    Attempts a direct connection to the database using the corrected URL.
    """
    print("--- Starting Direct Database Connection Test ---")

    # ... (rest of the function remains the same, using the new DB_URL) ...
    # ... (Your connection logic will now parse the host correctly) ...

    # [Rest of the function code as provided previously]
    display_url = url.split("root:")[0] + "root:***@" + url.split("@")[-1]
    print(f"Attempting connection to: {display_url}")

    try:
        engine = create_engine(url, pool_pre_ping=True)

        with engine.connect() as connection:
            result = connection.execute(text("SELECT VERSION()")).scalar()

            print("\n✅ Connection SUCCESSFUL!")
            print(f"   Database: {url.split('/')[-1]}")
            print(f"   MySQL Version: {result}")
            return True

    except OperationalError as e:
        print("\n❌ Connection FAILED! (Operational Error)")
        print(f"   Details: {e}")
        print("\nPossible Solutions:")
        print("   1. **MySQL Server Status:** Ensure your MySQL server is running.")
        print("   2. **Host/Port:** Verify 'localhost:3306' is correct.")
        print("   3. **Credentials:** If the error persists, the password itself might still be wrong.")
        return False

    except Exception as e:
        print("\n❌ Connection FAILED! (General Error)")
        print(f"   Details: {e}")
        return False


if __name__ == "__main__":
    if test_direct_database_connection(DB_URL):
        sys.exit(0)
    else:
        sys.exit(1)