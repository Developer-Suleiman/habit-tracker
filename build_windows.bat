@echo off
echo ========================================
echo   HabitFlow - Windows Build Script
echo ========================================
echo.

REM Check if virtual environment exists
if not exist ".venv\Scripts\activate.bat" (
    echo [!] Virtual environment not found. Creating...
    python -m venv .venv
    call .venv\Scripts\activate.bat
    pip install -r requirements.txt
    pip install pyinstaller
) else (
    call .venv\Scripts\activate.bat
)

echo.
echo [*] Installing/Updating PyInstaller...
pip install pyinstaller --quiet

echo.
echo [*] Building HabitFlow.exe...
pyinstaller HabitFlow.spec --noconfirm

echo.
if exist "dist\HabitFlow.exe" (
    echo ========================================
    echo   BUILD SUCCESSFUL!
    echo ========================================
    echo.
    echo Your executable is located at:
    echo   dist\HabitFlow.exe
    echo.
    echo You can distribute this single file.
    echo Users data will be saved in the same
    echo directory as the executable.
) else (
    echo ========================================
    echo   BUILD FAILED!
    echo ========================================
    echo Please check the error messages above.
)

echo.
pause
