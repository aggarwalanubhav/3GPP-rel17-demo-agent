#!/bin/bash

set -e

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

print_green() { echo -e "${GREEN}✅ $1${NC}"; }
print_blue() { echo -e "${BLUE}🔧 $1${NC}"; }
print_red() { echo -e "${RED}❌ $1${NC}"; }
print_yellow() { echo -e "${YELLOW}⚠️  $1${NC}"; }

echo -e "${BLUE}"
echo "╔═══════════════════════════════════════════════════════╗"
echo "║         3GPP Rel17 AI Assistant Setup Script        ║"
echo "║       Modern React + FastAPI Full-Stack Setup       ║"
echo "╚═══════════════════════════════════════════════════════╝"
echo -e "${NC}"

# Check prerequisites
print_blue "Checking prerequisites..."

# Check Python
if command -v python3 &> /dev/null; then
    python_version=$(python3 --version 2>&1)
    print_green "Python found: $python_version"
elif command -v python &> /dev/null; then
    python_version=$(python --version 2>&1)
    print_green "Python found: $python_version"
else
    print_red "Python not found! Please install Python 3.9+ first"
    exit 1
fi

# Check Node.js
if command -v node &> /dev/null; then
    node_version=$(node --version)
    print_green "Node.js found: $node_version"
else
    print_red "Node.js not found! Please install Node.js 18+ first"
    exit 1
fi

# Check npm
if command -v npm &> /dev/null; then
    npm_version=$(npm --version)
    print_green "npm found: v$npm_version"
else
    print_red "npm not found! Please install npm first"
    exit 1
fi

# Backend Setup
print_blue "Setting up Python backend..."
cd backend

# Create virtual environment
if [ ! -d "venv" ]; then
    print_blue "Creating Python virtual environment..."
    if command -v python3 &> /dev/null; then
        python3 -m venv venv
    else
        python -m venv venv
    fi
    print_green "Virtual environment created"
else
    print_yellow "Virtual environment already exists"
fi

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
print_blue "Upgrading pip..."
pip install --upgrade pip

# Install Python dependencies
print_blue "Installing Python dependencies..."
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt
    print_green "Python dependencies installed"
else
    print_red "requirements.txt not found in backend directory!"
    exit 1
fi

# Setup environment file
if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        cp .env.example .env
        print_green "Copied .env.example to .env"
        print_yellow "Please edit .env file with your API keys"
    else
        print_yellow ".env.example not found. Creating basic .env file..."
        cat > .env << EOL
# OpenAI Configuration
OPENAI_API_KEY=your-openai-key-here

# Google Search Configuration  
SEARCH_API_KEY=your-google-api-key
SEARCH_ENGINE_ID=your-search-engine-id

# Backend Configuration
DEBUG_MODE=True
LOG_LEVEL=INFO
EOL
        print_yellow "Please edit .env file with your actual API keys"
    fi
else
    print_green ".env file already exists"
fi

# Create necessary directories
print_blue "Creating backend directories..."
mkdir -p uploads logs cache exports knowledge/specs knowledge/vector_db
print_green "Backend directories created"

cd ..

# Frontend Setup
print_blue "Setting up React frontend..."
cd frontend

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    print_blue "Installing Node.js dependencies..."
    npm install
    print_green "Frontend dependencies installed"
else
    print_yellow "node_modules exists. Run 'npm install' manually if needed"
fi

# Check if build exists and offer to build
if [ ! -d "build" ] && [ ! -d ".next" ]; then
    print_blue "Would you like to build the frontend now? (y/N)"
    read -r response
    if [[ "$response" =~ ^[Yy]$ ]]; then
        npm run build
        print_green "Frontend built successfully"
    fi
fi

cd ..

# Final validation
print_blue "Validating setup..."

# Check if backend can be imported
cd backend
source venv/bin/activate
python -c "
try:
    import fastapi, uvicorn, openai
    print('✅ Backend dependencies verified')
except ImportError as e:
    print(f'❌ Backend dependency missing: {e}')
    exit(1)
" || exit 1
cd ..

# Check frontend packages
cd frontend
if npm list react react-dom next typescript > /dev/null 2>&1; then
    print_green "Frontend dependencies verified"
else
    print_yellow "Some frontend dependencies may be missing"
fi
cd ..

# Success message
echo ""
print_green "🎉 Setup completed successfully!"
echo ""
echo -e "${BLUE}📋 Next Steps:${NC}"
echo "1. Edit backend/.env with your actual API keys"
echo "2. Start the backend: ${GREEN}cd backend && source venv/bin/activate && python run_backend.py${NC}"
echo "3. Start the frontend: ${GREEN}cd frontend && npm run dev${NC}"
echo "4. Access the application: ${GREEN}http://localhost:3000${NC}"
echo ""
echo -e "${YELLOW}🔧 Development Commands:${NC}"
echo "• Backend API docs: http://localhost:8000/docs"
echo "• Backend logs: tail -f backend/logs/app_$(date +%Y-%m-%d).log"
echo "• Clear cache: rm -rf backend/cache/* backend/uploads/*"
echo ""
print_blue "Happy coding! 🚀"
