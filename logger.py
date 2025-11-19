import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

# --- Configuration ---
LOG_FILE_PATH = Path("logs/app.log")
LOG_LEVEL = logging.INFO
LOG_FORMAT = (
    "%(levelname)s | %(asctime)s | %(name)s | %(funcName)s:%(lineno)d | %(message)s"
)

# Ensure the logs directory exists
LOG_FILE_PATH.parent.mkdir(parents=True, exist_ok=True)


def setup_logger(name: str) -> logging.Logger:
    """
    Sets up a structured logger that outputs to console (stdout) and a rotating file.

    Args:
        name: The name of the logger (typically __name__ of the module).

    Returns:
        A configured logging.Logger instance.
    """
    # 1. Create a logger instance
    logger = logging.getLogger(name)
    logger.setLevel(LOG_LEVEL)

    # Prevent logs from propagating to the root handler multiple times
    if not logger.handlers:
        # 2. Define the Formatter
        formatter = logging.Formatter(LOG_FORMAT)

        # 3. Console Handler (for real-time monitoring and development)
        stream_handler = logging.StreamHandler(sys.stdout)
        stream_handler.setFormatter(formatter)
        logger.addHandler(stream_handler)

        # 4. Rotating File Handler (for persistence and history)
        # Max file size 10MB, keep 5 backup files
        file_handler = RotatingFileHandler(
            LOG_FILE_PATH,
            maxBytes=10 * 1024 * 1024,
            backupCount=5,
            encoding='utf-8'
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


# --- Example Usage ---

# Global logger instance for general application events
app_logger = setup_logger("app.main")

# --- Integration with other modules ---

# To use this in another file (e.g., core/nodes.py):
# from ..services.logger import setup_logger
# log = setup_logger(__name__)
# log.info("Starting node execution...")