#!/bin/bash
# HabitFlow - Android Build Script

echo "========================================"
echo "  HabitFlow - Android Build Script"
echo "========================================"
echo ""

# Check if buildozer is installed
if ! command -v buildozer &> /dev/null; then
    echo "[!] Buildozer not found. Installing..."
    pip install buildozer cython
fi

echo ""
echo "[*] Building Android Debug APK..."
echo "[*] This may take 10-30 minutes on first build..."
echo ""

buildozer android debug

if [ -f "bin/habitflow-*-debug.apk" ]; then
    echo ""
    echo "========================================"
    echo "  BUILD SUCCESSFUL!"
    echo "========================================"
    echo ""
    echo "Your APK is located in the bin/ folder"
    echo ""
    echo "To install on connected device:"
    echo "  buildozer android deploy"
    echo ""
else
    echo ""
    echo "========================================"
    echo "  BUILD FAILED!"
    echo "========================================"
    echo "Please check the error messages above."
fi
