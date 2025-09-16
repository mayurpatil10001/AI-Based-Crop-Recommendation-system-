# Development server startup script

#!/bin/bash

echo "Starting Agricultural AI Development Server..."

# Activate virtual environment
source agri_ai_env/bin/activate

# Set environment variables
export FLASK_ENV=development
export FLASK_DEBUG=True

# Start the Flask development server
python3 mobile_app_interface.py
