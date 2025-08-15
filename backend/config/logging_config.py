from loguru import logger
import sys

# Remove default logger and add custom format
logger.remove()
logger.add(
    sys.stdout, 
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <cyan>{level}</cyan> | {message}",
    level="INFO"
)

# Export logger for other modules
__all__ = ["logger"]
