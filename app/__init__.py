from flask import Flask
import os

path = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__)
app.config.from_mapping(
	MODEL_TEMP_FOLDER = os.path.join(path,"model_temp")
)

# Import routes after app is created to avoid circular imports
def register_routes():
    # Import routes here to avoid circular imports
    from app import api_def
    # You can add more route imports here if needed

# This will be called from server.py