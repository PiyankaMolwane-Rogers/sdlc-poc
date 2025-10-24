import logging
import os
import sys
from datetime import datetime
from logging.handlers import RotatingFileHandler

def setup_logger(name=None, log_level=None):
    """Setup centralized logger for the application"""
    
    # Create logs directory if it doesn't exist
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    # Get logger name
    logger_name = name or __name__
    logger = logging.getLogger(logger_name)
    
    # Set log level from environment or default to INFO
    level = log_level or os.getenv('LOG_LEVEL', 'INFO').upper()
    logger.setLevel(getattr(logging, level, logging.INFO))
    
    # Avoid duplicate handlers
    if logger.handlers:
        return logger
    
    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s | %(name)s | %(levelname)s | %(filename)s:%(lineno)d | %(funcName)s() | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    simple_formatter = logging.Formatter(
        '%(asctime)s | %(levelname)s | %(message)s',
        datefmt='%H:%M:%S'
    )
    
    # File handler with rotation (UTF-8 encoding)
    file_handler = RotatingFileHandler(
        os.path.join(log_dir, f'mgmt_ai_sdlc_{datetime.now().strftime("%Y%m%d")}.log'),
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setFormatter(detailed_formatter)
    file_handler.setLevel(logging.DEBUG)
    
    # Console handler with UTF-8 encoding
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(simple_formatter)
    console_handler.setLevel(logging.INFO)
    
    # Set UTF-8 encoding for console on Windows
    if sys.platform == 'win32':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except:
            pass
    
    # Add handlers
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger

# Create main application logger
app_logger = setup_logger('mgmt_ai_sdlc')

def log_function_entry(func_name, **kwargs):
    """Log function entry with parameters"""
    params = ', '.join([f"{k}={v}" for k, v in kwargs.items()])
    app_logger.info(f"ENTRY: {func_name}({params})")

def log_function_exit(func_name, result=None, duration=None):
    """Log function exit with result"""
    msg = f"EXIT: {func_name}()"
    if duration:
        msg += f" - Duration: {duration:.2f}s"
    if result is not None:
        msg += f" - Result: {type(result).__name__}"
    app_logger.info(msg)

def log_error(func_name, error, **context):
    """Log error with context"""
    app_logger.error(f"ERROR in {func_name}: {type(error).__name__}: {str(error)}")
    if context:
        app_logger.error(f"Context: {context}")

def log_api_request(endpoint, method, params=None):
    """Log API request"""
    msg = f"API REQUEST: {method} {endpoint}"
    if params:
        msg += f" - Params: {len(params)} items"
    app_logger.info(msg)

def log_api_response(endpoint, status_code, duration=None):
    """Log API response"""
    msg = f"API RESPONSE: {endpoint} - Status: {status_code}"
    if duration:
        msg += f" - Duration: {duration:.2f}s"
    app_logger.info(msg)