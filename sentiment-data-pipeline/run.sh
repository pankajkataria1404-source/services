#!/bin/bash

# Startup script for sentiment-data-pipeline service

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies if needed
if [ ! -f "venv/.installed" ]; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
    touch venv/.installed
fi

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "Warning: .env file not found. Using defaults."
    echo "Create .env file from .env.example and add your Kaggle credentials."
fi

# Run the service
echo "Starting sentiment-data-pipeline service..."
python main.py

