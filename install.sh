#!/bin/bash

# Installation script for Private Browser Application
# This script helps set up the development environment

set -e

echo "=========================================="
echo "Private Browser Installation"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python3 --version

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "Error: pip3 is not installed. Please install pip3 first."
    exit 1
fi

# Create virtual environment (optional but recommended)
read -p "Do you want to create a virtual environment? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "Virtual environment created. Activate it with: source venv/bin/activate"
    echo ""
fi

# Install dependencies
echo "Installing dependencies..."
pip3 install -r requirements.txt

echo ""
echo "=========================================="
echo "Installation completed!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Copy config.example.json to config.json and configure it"
echo "2. Run the application with: python3 main.py"
echo ""
