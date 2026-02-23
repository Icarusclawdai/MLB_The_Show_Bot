#!/bin/bash

# MLB The Show 25 Bot - Quick Start Script

echo "========================================="
echo "MLB The Show 25 Automation Bot"
echo "========================================="
echo ""

# Check Python installation
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed!"
    exit 1
fi

echo "✓ Python 3 found: $(python3 --version)"
echo ""

# Check dependencies
echo "Checking dependencies..."
python3 -c "import mss" 2>/dev/null || { echo "⚠️  Missing: mss"; }
python3 -c "import cv2" 2>/dev/null || { echo "⚠️  Missing: opencv-python"; }
python3 -c "import numpy" 2>/dev/null || { echo "⚠️  Missing: numpy"; }
python3 -c "import vgamepad" 2>/dev/null || { echo "⚠️  Missing: vgamepad"; }
python3 -c "import PyQt5" 2>/dev/null || { echo "⚠️  Missing: PyQt5"; }
python3 -c "import PIL" 2>/dev/null || { echo "⚠️  Missing: Pillow"; }

echo ""
echo "Installing missing dependencies..."
pip install -r requirements.txt

echo ""
echo "========================================="
echo "Starting MLB The Show 25 Bot"
echo "========================================="
echo ""
echo "Settings GUI will open shortly..."
echo "Press Ctrl+C to stop the bot"
echo ""

# Run the bot
python3 mlb_bot.py

echo ""
echo "Bot stopped. Goodbye!"
