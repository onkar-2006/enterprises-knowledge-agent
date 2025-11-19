from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from backend.config import settings
from logger import setup_logger


log = setup_logger(__name__)

# Create the SQLAlchemy engine using the DATABASE_URL from config
try:
    engine = create_engine(
        settings.database.database_url.get_secret_value(),
        pool_pre_ping=True
    )
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    log.info("SQLAlchemy Engine initialized successfully.")
except Exception as e:
    log.error(f"Failed to initialize SQLAlchemy Engine: {e}")
    # In a real app, you might crash or enter a degraded state


# --- Dependency Injection for FastAPI ---

def get_db():
    """
    Dependency to provide a new database session for each request.
    This pattern ensures the session is closed automatically, even if errors occur.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# --- Tool Execution Logic (Called by the Agent Handler) ---

def execute_read_query(db: Session, sql_query: str) -> str:
    """
    Executes a read-only SQL query and returns the results as a formatted string.

    NOTE: In a production system, this function must employ EXTREME security measures
    like query whitelisting or PII masking.
    """
    log.info(f"Executing SQL: {sql_query}")
    try:
        # Use text() to safely execute raw SQL
        result = db.execute(text(sql_query)).fetchall()

        # Format results into a readable string for the LLM
        if not result:
            return "Query executed successfully, but no records were found."

        # Get column names (keys)
        columns = list(result[0].keys())

        # Simple formatting: Headers + Rows
        output = "Query Results:\n"
        output += "| " + " | ".join(columns) + " |\n"
        output += "| " + " | ".join(["---"] * len(columns)) + " |\n"
        for row in result:
            output += "| " + " | ".join(map(str, row)) + " |\n"

        return output

    except Exception as e:
        log.error(f"Database query failed: {e}")
        return f"Database Error: The query could not be executed due to an internal SQL error. Error details: {e}"