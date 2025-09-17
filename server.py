#!/usr/bin/env python
 
import sys
import os
from app import app, register_routes
""" Register BluePrint here"""

import threading

# Register all routes
register_routes()

if not os.path.exists(app.config.get('MODEL_TEMP_FOLDER')):
    os.makedirs(app.config.get('MODEL_TEMP_FOLDER')) 
path = os.path.dirname(os.path.abspath(__file__))
os.makedirs(path, exist_ok=True)
from app.config import CONFIG

# Security: Disable debug in production
debug_mode = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'

print("Starting ML server on port 5005...")
print(f"Debug mode: {debug_mode}")
app.run(host='0.0.0.0', debug=debug_mode, port=5005, threaded=True, use_reloader=False)
