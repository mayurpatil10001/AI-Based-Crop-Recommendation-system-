# Installation script for the Agricultural AI System

#!/bin/bash

echo "Installing Agricultural AI Decision Support System..."

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv agri_ai_env
source agri_ai_env/bin/activate

# Install Python dependencies
echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create necessary directories
echo "Creating directories..."
mkdir -p uploads
mkdir -p models
mkdir -p logs
mkdir -p data

# Copy example environment file
if [ ! -f .env ]; then
    echo "Creating environment file..."
    cp .env.example .env
    echo "Please edit .env file with your API keys and configuration"
fi

# Initialize database
echo "Initializing database..."
python3 -c "from agri_ai_system import AgriAISystem; AgriAISystem()"

# Make scripts executable
chmod +x run.sh
chmod +x deploy.sh

echo "Installation completed!"
echo "Next steps:"
echo "1. Edit .env file with your API keys"
echo "2. Run './run.sh' to start the development server"
echo "3. Run './deploy.sh' for production deployment"
echo "4. Check logs in the logs/ directory"
echo "5. Upload data files to the uploads/ directory"