import logging
import sys

def setup_logger(level=logging.INFO):
    """
    Configures the global logging settings for HandsClaw.
    Ensures a standardized, high-detail format across all modules.
    """
    # Standard high-detail format for professional monitoring
    # Format: Time - Name - Level - [File:Line] - Function() - Message
    log_format = '%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(funcName)s() - %(message)s'
    
    # Configure root logger
    logging.basicConfig(
        level=level,
        format=log_format,
        handlers=[
            logging.StreamHandler(sys.stdout)
        ],
        force=True # Override any existing configurations
    )
    
    # Silence or tune third-party loggers if needed
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("telegram").setLevel(logging.WARNING)
    
    logging.info(f"HandsClaw Logger initialized at level {logging.getLevelName(level)}")
