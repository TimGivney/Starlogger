@echo off
setlocal enabledelayedexpansion

echo ======================================================
echo PartsBender Task Tracker - Mission Calendar (v11.3.7)
echo ======================================================

:: Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in your PATH.
    echo Please install Python from https://www.python.org/ and try again.
    pause
    exit /b 1
)

echo [1/4] Installing required tools (PyInstaller, Pillow, Matplotlib, Pandas, Openpyxl)...
python -m pip install --upgrade pip
python -m pip install pyinstaller pillow matplotlib pandas openpyxl

if %errorlevel% neq 0 (
    echo [ERROR] Failed to install required packages.
    pause
    exit /b 1
)

echo [2/4] Cleaning previous builds...
if exist build rd /s /q build
if exist dist rd /s /q dist
if exist *.spec del /q *.spec

echo [3/4] Building standalone BootLogCamp v11.3.7 executable...
:: --onefile: Bundle everything into a single .exe
:: --noconsole: Don't show a command prompt when running the app
:: --add-data: Include the logo, yoshi, and ibex files in the build
:: --name: Name of the final executable
python -m PyInstaller --onefile --noconsole --add-data "logo.png;." --add-data "yoshi.png;." --add-data "ibex.png;." --name "BootLogCamp" BootLogCamp.py

if %errorlevel% neq 0 (
    echo [ERROR] Build failed.
    pause
    exit /b 1
)

echo [4/4] Build complete!
echo.
echo Your executable is ready in the 'dist' folder:
echo dist\BootLogCamp.exe
echo.
echo NEW IN V11.3.7: Pre-loaded Projects, Interactive Analytics, and Ultra-Success Animation!
echo.
pause
