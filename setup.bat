@echo off
setlocal

echo.
echo ╔═══════════════════════════════════════════════════════╗
echo ║         3GPP Rel17 AI Assistant Setup Script        ║
echo ║       Modern React + FastAPI Full-Stack Setup       ║
echo ╚═══════════════════════════════════════════════════════╝
echo.

echo 🔧 Checking prerequisites...

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    python3 --version >nul 2>&1
    if errorlevel 1 (
        echo ❌ Python not found! Please install Python 3.9+ first
        pause
        exit /b 1
    ) else (
        for /f "tokens=*" %%i in ('python3 --version') do echo ✅ Python3 found: %%i
        set PYTHON_CMD=python3
    )
) else (
    for /f "tokens=*" %%i in ('python --version') do echo ✅ Python found: %%i
    set PYTHON_CMD=python
)

REM Check Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js not found! Please install Node.js 18+ first
    pause
    exit /b 1
) else (
    for /f "tokens=*" %%i in ('node --version') do echo ✅ Node.js found: %%i
)

REM Check npm
npm --version >nul 2>&1
if errorlevel 1 (
    echo ❌ npm not found! Please install npm first
    pause
    exit /b 1
) else (
    for /f "tokens=*" %%i in ('npm --version') do echo ✅ npm found: v%%i
)

echo.
echo 🔧 Setting up Python backend...
if not exist backend (
    echo ❌ Backend directory not found! Please ensure you're in the correct project directory.
    pause
    exit /b 1
)

cd backend

REM Create virtual environment
if not exist venv (
    echo 🔧 Creating Python virtual environment...
    %PYTHON_CMD% -m venv venv
    if errorlevel 1 (
        echo ❌ Failed to create virtual environment
        pause
        exit /b 1
    )
    echo ✅ Virtual environment created
) else (
    echo ⚠️  Virtual environment already exists
)

REM Activate virtual environment
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
) else (
    echo ❌ Virtual environment activation script not found
    pause
    exit /b 1
)

REM Upgrade pip
echo 🔧 Upgrading pip...
python -m pip install --upgrade pip --quiet

REM Install Python dependencies
echo 🔧 Installing Python dependencies...
if exist requirements.txt (
    pip install -r requirements.txt --quiet
    if errorlevel 1 (
        echo ❌ Failed to install Python dependencies
        pause
        exit /b 1
    )
    echo ✅ Python dependencies installed
) else (
    echo ❌ requirements.txt not found in backend directory!
    pause
    exit /b 1
)

REM Setup environment file
if not exist .env (
    echo 🔧 Creating .env file...
    (
        echo # OpenAI Configuration
        echo OPENAI_API_KEY=your-openai-key-here
        echo.
        echo # Google Search Configuration
        echo SEARCH_API_KEY=your-google-api-key
        echo SEARCH_ENGINE_ID=your-search-engine-id
        echo.
        echo # Backend Configuration
        echo DEBUG_MODE=True
        echo LOG_LEVEL=INFO
    ) > .env
    echo ✅ .env file created
    echo ⚠️  Please edit .env file with your actual API keys
) else (
    echo ✅ .env file already exists
)

REM Create necessary directories
echo 🔧 Creating backend directories...
if not exist uploads mkdir uploads
if not exist logs mkdir logs
if not exist cache mkdir cache
if not exist exports mkdir exports
if not exist knowledge mkdir knowledge
if not exist knowledge\specs mkdir knowledge\specs
if not exist knowledge\vector_db mkdir knowledge\vector_db
echo ✅ Backend directories created

cd ..

echo 🔧 Setting up React frontend...
if not exist frontend (
    echo ❌ Frontend directory not found! Please ensure you're in the correct project directory.
    pause
    exit /b 1
)

cd frontend

REM Install Node.js dependencies
if not exist node_modules (
    echo 🔧 Installing Node.js dependencies (this may take a few minutes)...
    call npm install
    if errorlevel 1 (
        echo ❌ Failed to install frontend dependencies
        pause
        exit /b 1
    )
    echo ✅ Frontend dependencies installed
) else (
    echo ⚠️  node_modules exists. Dependencies may already be installed.
)

cd ..

echo 🔧 Validating setup...

REM Quick validation
cd backend
call venv\Scripts\activate.bat
python -c "import sys; print('✅ Python environment ready')" 2>nul
if errorlevel 1 (
    echo ❌ Python environment validation failed
) else (
    echo ✅ Backend environment validated
)
cd ..

echo.
echo ✅ 🎉 Setup completed successfully!
echo.
echo 📋 Next Steps:
echo 1. Edit backend\.env with your actual API keys
echo 2. Start the backend:
echo    cd backend
echo    venv\Scripts\activate
echo    python run_backend.py
echo.
echo 3. In a new terminal, start the frontend:
echo    cd frontend
echo    npm run dev
echo.
echo 4. Access the application: http://localhost:3000
echo.
echo 🔧 Useful Commands:
echo • Backend API docs: http://localhost:8000/docs
echo • View logs: type backend\logs\app_*.log
echo.
pause
