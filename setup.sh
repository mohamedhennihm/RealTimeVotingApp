#!/bin/bash

# Real-Time Voting App - Quick Start Script

echo "🗳️  Real-Time Voting App - Installation & Setup"
echo "================================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.7 or higher."
    exit 1
fi

echo "✓ Python 3 found: $(python3 --version)"
echo ""

# Check if pip is installed
if ! command -v pip &> /dev/null; then
    echo "❌ pip is not installed. Please install pip."
    exit 1
fi

echo "✓ pip found"
echo ""

# Install dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "✓ Dependencies installed successfully!"
echo ""

# Display startup instructions
echo "🚀 Starting the server..."
echo ""
echo "Run the following command to start the application:"
echo ""
echo "  uvicorn main:app --reload"
echo ""
echo "Then open your browser to:"
echo "  http://localhost:8000"
echo ""
echo "API Documentation will be available at:"
echo "  http://localhost:8000/docs"
echo ""
