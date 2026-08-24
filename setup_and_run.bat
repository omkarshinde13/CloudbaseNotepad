@echo off
setlocal EnableExtensions EnableDelayedExpansion

title CloudbaseNotepad - Setup and Run

cd /d "%~dp0"

echo.
echo ============================================================
echo                 CLOUDBASE NOTEPAD
echo              SETUP AND RUNNER
echo ============================================================
echo.

REM ============================================================
REM FUNCTIONS
REM ============================================================

:CHECK_PYTHON

echo [1/8] Checking Python...

where python >nul 2>&1

if errorlevel 1 (
    echo.
    echo ============================================================
    echo Python was NOT found.
    echo ============================================================
    echo.
    echo CloudbaseNotepad requires Python 3.10 or newer.
    echo.
    echo Official Python website:
    echo https://www.python.org/downloads/windows/
    echo.
    choice /C YN /N /M "Open the official Python download page? [Y/N]: "

    if errorlevel 2 (
        echo.
        echo Python installation skipped.
        echo Please install Python manually and run this file again.
        pause
        exit /b 1
    )

    start "" "https://www.python.org/downloads/windows/"

    echo.
    echo Please install Python.
    echo.
    echo IMPORTANT:
    echo During installation, enable:
    echo.
    echo     [x] Add python.exe to PATH
    echo.
    echo After installation, close and reopen this BAT file.
    echo.
    pause
    exit /b 1
)

python --version

echo.
echo Python found.
echo.

REM ============================================================
REM CHECK PIP
REM ============================================================

echo [2/8] Checking pip...

python -m pip --version >nul 2>&1

if errorlevel 1 (
    echo.
    echo pip was not found.
    echo.
    choice /C YN /N /M "Try to install/repair pip automatically? [Y/N]: "

    if errorlevel 2 (
        echo.
        echo pip installation skipped.
        pause
        exit /b 1
    )

    echo.
    echo Installing pip...
    python -m ensurepip --upgrade

    if errorlevel 1 (
        echo.
        echo ERROR: Could not install pip.
        echo Please repair/reinstall Python from:
        echo https://www.python.org/downloads/windows/
        pause
        exit /b 1
    )
)

python -m pip --version

echo.
echo pip OK.
echo.

REM ============================================================
REM CHECK REQUIREMENTS.TXT
REM ============================================================

echo [3/8] Checking project files...

if not exist "requirements.txt" (
    echo.
    echo ERROR: requirements.txt was not found.
    echo.
    echo Current folder:
    echo %CD%
    echo.
    echo Please make sure this BAT file is inside:
    echo CloudbaseNotepad
    echo.
    pause
    exit /b 1
)

if not exist "main.py" (
    echo.
    echo ERROR: main.py was not found.
    echo.
    pause
    exit /b 1
)

echo requirements.txt found.
echo main.py found.
echo.

REM ============================================================
REM CHECK VIRTUAL ENVIRONMENT
REM ============================================================

echo [4/8] Checking virtual environment...

if not exist ".venv\Scripts\python.exe" (

    echo.
    echo Virtual environment does not exist.
    echo.

    choice /C YN /N /M "Create .venv now? [Y/N]: "

    if errorlevel 2 (
        echo.
        echo Virtual environment creation skipped.
        echo Cannot safely continue.
        pause
        exit /b 1
    )

    echo.
    echo Creating virtual environment...
    python -m venv .venv

    if errorlevel 1 (
        echo.
        echo ERROR: Failed to create .venv.
        pause
        exit /b 1
    )

    echo.
    echo .venv created successfully.
)

call ".venv\Scripts\activate.bat"

if errorlevel 1 (
    echo.
    echo ERROR: Could not activate .venv.
    pause
    exit /b 1
)

echo.
echo Virtual environment active.
echo.

REM ============================================================
REM INSTALL REQUIREMENTS
REM ============================================================

echo [5/8] Checking Python requirements...

echo.
echo The following command will check/install packages from:
echo requirements.txt
echo.

choice /C YN /N /M "Install/update required Python packages? [Y/N]: "

if errorlevel 2 (
    echo.
    echo Package installation skipped.
    echo The application may fail if dependencies are missing.
    echo.
    choice /C YN /N /M "Continue anyway? [Y/N]: "

    if errorlevel 2 (
        echo.
        echo Setup cancelled.
        pause
        exit /b 1
    )
) else (
    echo.
    echo Installing Python packages...
    echo.

    python -m pip install -r requirements.txt

    if errorlevel 1 (
        echo.
        echo ============================================================
        echo ERROR: Package installation failed.
        echo ============================================================
        echo.
        echo Possible causes:
        echo - No internet connection
        echo - Invalid requirements.txt
        echo - Python package installation problem
        echo.
        pause
        exit /b 1
    )

    echo.
    echo Python packages installed successfully.
)

echo.

REM ============================================================
REM FIND FIREBASE JSON
REM ============================================================

echo [6/8] Checking Firebase credentials...

set "FIREBASE_FILE="

for %%F in (*-firebase-adminsdk-*.json) do (
    set "FIREBASE_FILE=%%F"
    goto FIREBASE_FOUND
)

:FIREBASE_NOT_FOUND

echo.
echo ============================================================
echo Firebase service-account JSON was NOT found.
echo ============================================================
echo.
echo Your Firebase project requires a service-account JSON file.
echo.
echo To get one:
echo.
echo 1. Open:
echo    https://console.firebase.google.com/
echo.
echo 2. Select your Firebase project.
echo.
echo 3. Open:
echo    Project Settings
echo.
echo 4. Open:
echo    Service Accounts
echo.
echo 5. Select:
echo    Firebase Admin SDK
echo.
echo 6. Click:
echo    Generate new private key
echo.
echo 7. Download the JSON file.
echo.
echo 8. Put that JSON file into:
echo.
echo    %CD%
echo.
echo ============================================================
echo.

choice /C YN /N /M "Open Firebase Console? [Y/N]: "

if errorlevel 2 (
    echo.
    echo Firebase setup skipped.
    echo Please add the JSON file and run this BAT again.
    pause
    exit /b 1
)

start "" "https://console.firebase.google.com/"

echo.
echo After downloading the Firebase JSON file:
echo.
echo Put it inside:
echo %CD%
echo.
pause

REM Recheck
set "FIREBASE_FILE="

for %%F in (*-firebase-adminsdk-*.json) do (
    set "FIREBASE_FILE=%%F"
)

if not defined FIREBASE_FILE (
    echo.
    echo Firebase JSON still not found.
    echo Please add it and run the BAT file again.
    pause
    exit /b 1
)

:FIREBASE_FOUND

echo.
echo Firebase credentials found:
echo %FIREBASE_FILE%
echo.

REM ============================================================
REM CREATE .ENV
REM ============================================================

echo [7/8] Checking .env...

if not exist ".env" (

    echo.
    echo .env file does not exist.
    echo.

    choice /C YN /N /M "Create .env automatically? [Y/N]: "

    if errorlevel 2 (
        echo.
        echo .env creation skipped.
        echo.
        echo Please create .env manually with:
        echo.
        echo FIREBASE_CREDENTIALS=%FIREBASE_FILE%
        echo.
        pause
        exit /b 1
    )

    REM Generate random Flask secret using Python
    for /f "delims=" %%S in ('python -c "import secrets; print(secrets.token_hex(32))"') do set "FLASK_SECRET=%%S"

    (
        echo # CloudbaseNotepad Firebase Configuration
        echo FIREBASE_CREDENTIALS=%FIREBASE_FILE%
        echo.
        echo # Flask Configuration
        echo FLASK_SECRET_KEY=%FLASK_SECRET%
    ) > ".env"

    echo.
    echo .env created successfully.
) else (
    echo .env already exists.
)

echo.

REM ============================================================
REM TEST ENVIRONMENT
REM ============================================================

echo Checking Firebase configuration...

python -c "from dotenv import load_dotenv; import os; load_dotenv(); x=os.getenv('FIREBASE_CREDENTIALS'); print('FIREBASE_CREDENTIALS =', x if x else 'MISSING')" 

if errorlevel 1 (
    echo.
    echo WARNING: Could not read .env.
    echo.
)

echo.

REM ============================================================
REM FINAL CHECK
REM ============================================================

echo [8/8] Final project check...
echo.

if not exist "%FIREBASE_FILE%" (
    echo ERROR: Firebase JSON file cannot be found.
    pause
    exit /b 1
)

if not exist ".env" (
    echo ERROR: .env file cannot be found.
    pause
    exit /b 1
)

if not exist "main.py" (
    echo ERROR: main.py cannot be found.
    pause
    exit /b 1
)

echo.
echo ============================================================
echo                  ALL CHECKS PASSED
echo ============================================================
echo.
echo Python              : OK
echo Virtual environment : OK
echo Requirements        : OK
echo Firebase JSON       : OK
echo .env                : OK
echo main.py             : OK
echo.
echo Firebase file:
echo %FIREBASE_FILE%
echo.
echo ============================================================
echo.

choice /C YN /N /M "Start CloudbaseNotepad now? [Y/N]: "

if errorlevel 2 (
    echo.
    echo Setup completed.
    echo Application was not started.
    pause
    exit /b 0
)

echo.
echo ============================================================
echo              STARTING CLOUDBASE NOTEPAD
echo ============================================================
echo.
echo Local URL:
echo http://127.0.0.1:5000
echo.
echo Press CTRL+C to stop the application.
echo.

python main.py

echo.
echo ============================================================
echo              CLOUDBASE NOTEPAD STOPPED
echo ============================================================
echo.

pause