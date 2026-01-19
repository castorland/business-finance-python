#!/bin/bash

# Business Finance Tracker - Startup Script
# Now with virtual environment support

set -e

echo "=================================================="
echo "  Hungarian Business Finance Tracker"
echo "=================================================="
echo ""

# Get the directory where the script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python 3 is not installed."
    echo "Please install Python 3 and try again."
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo ""
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
fi

# Activate virtual environment
echo ""
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Check if dependencies are installed
if ! python3 -c "import flask" 2>/dev/null; then
    echo ""
    echo "📦 Installing dependencies..."
    pip install -r requirements.txt
    echo "✅ Dependencies installed"
else
    echo "✅ Dependencies already installed"
fi

# Check if database exists
if [ ! -f "finance.db" ]; then
    echo ""
    echo "⚠️  WARNING: Database not found!"
    echo ""
    echo "You need to run the migration first to import your PDF data:"
    echo "  source venv/bin/activate"
    echo "  python3 migrate_to_db.py"
    echo ""
    read -p "Do you want to run the migration now? (y/n) " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        python3 migrate_to_db.py
    else
        echo ""
        echo "Skipping migration. The app will start but you'll need to migrate later."
        echo ""
    fi
fi

# Start the application
echo ""
echo "🚀 Starting application..."
echo ""
python3 app.py
