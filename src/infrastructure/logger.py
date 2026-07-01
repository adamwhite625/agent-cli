import sys
from pathlib import Path
from loguru import logger
from src.infrastructure.config import config

def setup_logger():
    """
    Configures the logging system using loguru.
    Routes application logs to a file to keep the CLI output clean.
    """
    logger.remove()
    
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    log_level = config.LOG_LEVEL.upper()
    
    logger.add(
        str(log_dir / "app.log"),
        rotation="10 MB",
        retention="1 week",
        level=log_level,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}"
    )
    
    if log_level == "DEBUG":
        logger.add(
            sys.stderr,
            level="DEBUG",
            format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>"
        )
        
    logger.info("Logger successfully initialized.")
    return logger

app_logger = setup_logger()
