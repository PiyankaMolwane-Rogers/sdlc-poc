#!/usr/bin/env python
 
import sys
import os
from app import app, register_routes
from app.logger_config import app_logger, log_function_entry, log_function_exit, log_error
""" Register BluePrint here"""

import threading

try:
    app_logger.info("=" * 60)
    app_logger.info("MGMT AI SDLC SERVER STARTUP")
    app_logger.info("=" * 60)
    
    # Register all routes
    app_logger.info("Registering application routes...")
    register_routes()
    app_logger.info("Routes registered successfully")
    
    model_temp_folder = app.config.get('MODEL_TEMP_FOLDER')
    if not os.path.exists(model_temp_folder):
        app_logger.info(f"Creating model temp folder: {model_temp_folder}")
        os.makedirs(model_temp_folder)
        app_logger.info("Model temp folder created")
    else:
        app_logger.info(f"Model temp folder exists: {model_temp_folder}")
        
    path = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(path, exist_ok=True)
    app_logger.info(f"Application path: {path}")
    
    from app.config import CONFIG
    app_logger.info("Configuration loaded")
    
    # Security: Disable debug in production
    debug_mode = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    app_logger.info(f"Debug mode: {debug_mode}")
    
    if debug_mode:
        app_logger.warning("DEBUG MODE ENABLED - Not for production!")
    
    app_logger.info("Starting Flask server on port 5005...")
    app_logger.info("Host: 0.0.0.0, Threaded: True")
    app_logger.info("SERVER READY")
    
    app.run(host='0.0.0.0', debug=debug_mode, port=5005, threaded=True, use_reloader=False)
    
except Exception as e:
    log_error("server_startup", e)
    app_logger.critical(f"Server startup failed: {e}")
    sys.exit(1)
