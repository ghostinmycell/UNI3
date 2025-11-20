#!/bin/bash
# SEO Unification Engine - Installation Script
# Make this executable: chmod +x install.command
# Then double-click on Mac or run: ./install.command

clear
echo "=========================================="
echo "  SEO UNIFICATION ENGINE - INSTALLER"
echo "=========================================="
echo ""

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

echo "📍 Working directory: $SCRIPT_DIR"
echo ""

# Check Python version
echo "🔍 Checking Python version..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
    echo "✅ Found Python $PYTHON_VERSION"
else
    echo "❌ Python 3 not found!"
    echo "Please install Python 3.10 or higher from https://python.org"
    read -p "Press Enter to exit..."
    exit 1
fi

# Create virtual environment
echo ""
echo "📦 Creating virtual environment..."
if [ -d "venv" ]; then
    echo "⚠️  Virtual environment already exists, skipping..."
else
    python3 -m venv venv
    echo "✅ Virtual environment created"
fi

# Activate virtual environment
echo ""
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install core dependencies
echo ""
echo "📥 Installing core dependencies..."
pip install beautifulsoup4==4.12.2
pip install lxml==4.9.3
pip install requests==2.31.0

# Install Flask for web UI
echo ""
echo "🌐 Installing Flask for web UI..."
pip install flask

echo ""
echo "=========================================="
echo "✅ INSTALLATION COMPLETE!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Double-click run.command (or run: ./run.command)"
echo "2. Choose your option:"
echo "   - Web UI (http://localhost:5000)"
echo "   - Batch analysis (domains.txt)"
echo "   - Single domain analysis"
echo ""
echo "📚 Read COMPLETE_README.md for full documentation"
echo ""

read -p "Press Enter to exit..."
