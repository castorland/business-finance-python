#!/bin/bash

# Hungarian Business Finance Tracker - Startup Script

echo "=========================================="
echo "Hungarian Business Finance Tracker"
echo "=========================================="
echo ""

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python 3 is not installed"
    echo "Please install Python 3 to run this application"
    exit 1
fi

# Check if pip packages are installed
echo "Checking dependencies..."
python3 -c "import flask, pypdf" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "📦 Installing required packages..."
    python3 -m pip install -r requirements.txt --break-system-packages --quiet
    if [ $? -ne 0 ]; then
        echo "❌ Failed to install dependencies"
        echo "Please run: python3 -m pip install -r requirements.txt"
        exit 1
    fi
    echo "✅ Dependencies installed"
fi

# Start the application
echo ""
echo "🚀 Starting Business Finance Tracker..."
echo ""

python3 app.py
