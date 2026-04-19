#!/bin/bash

# Install Python dependencies if needed
echo "Installing Python dependencies..."
cd "$(dirname "$0")"

# Create a virtual environment (optional but recommended)
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate 2>/dev/null || . venv/Scripts/activate 2>/dev/null

# Install dependencies
pip install -q fastapi uvicorn pandas numpy python-multipart scikit-learn

echo "Starting Digital War Room backend..."
echo "API will be available at http://localhost:8000"
echo "API docs at http://localhost:8000/docs"
echo ""

# Run the backend
python3 backend/main.py
