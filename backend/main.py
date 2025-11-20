from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import sys
# Import necessary components from your backend structure
from  config import settings
from ..logger import setup_logger
from .api import chat_router
from .services.database import engine  # Ensure the engine is initialized early

# Initialize the logger
log = setup_logger("app.main")

# --- FastAPI Application Initialization ---

app = FastAPI(
    title=settings.app.project_name,
    version=settings.app.version,
    description="Enterprise Knowledge Agent powered by LangGraph, GROQ, and Qdrant.",
    # Optional: Set root_path if deploying behind a reverse proxy
    # root_path=settings.app.root_path
)

# --- Middleware Configuration (CORS) ---

# CORS is essential for allowing your frontend application (e.g., React/Vue)
# running on a different port/domain to communicate with this backend API.

origins = [
    # Allow the frontend development server
    "http://localhost:3000",
    "http://localhost:8080",
    # Add your production frontend domain here (e.g., "https://app.yourcompany.com")
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Include Routers ---

# The /chat endpoint where the Agent logic is exposed
app.include_router(chat_router.router)


# --- Application Lifecycle Events ---

@app.on_event("startup")
async def startup_event():
    """
    Runs code when the application starts up.
    """
    log.info(f"--- {settings.app.project_name} STARTING UP ---")
    log.info(f"Running in environment: {settings.app.environment}")

    # 1. Database Initialization Check (Optional but recommended)
    try:
        # A simple check to ensure the engine is ready
        conn = engine.connect()
        conn.close()
        log.info("Database connection pool initialized successfully.")
    except Exception as e:
        log.error(f"FATAL: Database connection failed on startup. {e}")
        # In a production app, you might want to stop startup here:
        # sys.exit(1)


@app.on_event("shutdown")
def shutdown_event():
    """
    Runs code when the application shuts down.
    """
    log.info(f"--- {settings.app.project_name} SHUTTING DOWN ---")
    # Clean up resources if necessary (e.g., closing custom connections)


# --- Root Endpoint (Health Check) ---

@app.get("/", tags=["Health"])
async def root():
    """Simple health check endpoint."""
    return {
        "message": "Enterprise Knowledge Agent API is running!",
        "version": settings.app.version,
        "environment": settings.app.environment,
        "status": "Healthy"
    }


# --- Uvicorn Server Execution ---

if __name__ == "__main__":
    # Ensure this script is executed from the project root
    # to maintain correct path context for imports and settings loading.

    # The `reload=True` option is excellent for development
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"  # Uvicorn's log level
    )