#!/bin/bash
# FOUZANA ERP - Quick Start Script
# Run: ./start.sh

set -e

echo "╔══════════════════════════════════════════════════════════════════╗"
echo "║                  FOUZANA ERP - Quick Start                        ║"
echo "║        Premium ERP for Food Trading Business                      ║"
echo "╚══════════════════════════════════════════════════════════════════╝"

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Get script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

print_step() {
    echo -e "${BLUE}▶${NC} $1"
}

print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

# Check prerequisites
check_prerequisites() {
    print_step "Checking prerequisites..."

    # Python
    if command -v python3 &> /dev/null; then
        PY_VERSION=$(python3 --version)
        print_success "Python: $PY_VERSION"
    else
        print_error "Python 3.11+ not found"
        exit 1
    fi

    # Node.js
    if command -v node &> /dev/null; then
        NODE_VERSION=$(node --version)
        print_success "Node.js: $NODE_VERSION"
    else
        print_error "Node.js 18+ not found"
        exit 1
    fi

    # Package manager
    if command -v pnpm &> /dev/null; then
        PM="pnpm"
    elif command -v npm &> /dev/null; then
        PM="npm"
    elif command -v yarn &> /dev/null; then
        PM="yarn"
    else
        print_error "No package manager found (pnpm/npm/yarn)"
        exit 1
    fi
    print_success "Package manager: $PM"

    echo ""
}

# Setup backend
setup_backend() {
    print_step "Setting up backend..."

    cd "$SCRIPT_DIR/backend"

    # Create venv if not exists
    if [ ! -d "venv" ]; then
        print_step "Creating virtual environment..."
        python3 -m venv venv
        print_success "Virtual environment created"
    fi

    # Activate venv and install deps
    source venv/bin/activate

    # Try uv first
    if command -v uv &> /dev/null; then
        print_step "Installing dependencies with uv..."
        uv pip install -r requirements.txt -q
    else
        print_step "Installing dependencies with pip..."
        pip install -r requirements.txt -q
    fi
    print_success "Backend dependencies installed"

    # Create .env if not exists
    if [ ! -f ".env" ]; then
        print_step "Creating .env file..."
        cat > .env << 'ENVEOF'
# FOUZANA ERP Configuration
ENVIRONMENT=development
DEBUG=true

# Database (SQLite for dev)
DATABASE_URL=sqlite+aiosqlite:///./fouzana.db

# Security
SECRET_KEY=dev-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# CORS
CORS_ORIGINS=["http://localhost:5173", "http://127.0.0.1:5173"]

# Localization
DEFAULT_LANGUAGE=fr
DEFAULT_TIMEZONE=Africa/Casablanca
DEFAULT_CURRENCY=MAD
ENVEOF
        print_success ".env file created"
    fi

    # Run migrations
    print_step "Running database migrations..."
    alembic upgrade head
    print_success "Database migrated"

    cd "$SCRIPT_DIR"
    echo ""
}

# Setup frontend
setup_frontend() {
    print_step "Setting up frontend..."

    cd "$SCRIPT_DIR/frontend"

    # Install deps
    if [ ! -d "node_modules" ]; then
        print_step "Installing frontend dependencies with $PM..."
        $PM install
        print_success "Frontend dependencies installed"
    else
        print_success "Frontend dependencies already installed"
    fi

    # Create .env if not exists
    if [ ! -f ".env" ]; then
        print_step "Creating frontend .env..."
        cat > .env << 'ENVEOF'
VITE_API_URL=http://localhost:8000/api/v1
VITE_APP_TITLE=FOUZANA ERP
VITE_DEFAULT_LANGUAGE=fr
VITE_DEFAULT_CURRENCY=MAD
ENVEOF
        print_success "Frontend .env created"
    fi

    cd "$SCRIPT_DIR"
    echo ""
}

# Start services
start_services() {
    echo -e "${GREEN}══════════════════════════════════════════════════════════════════${NC}"
    echo -e "${GREEN}  Starting FOUZANA ERP Services${NC}"
    echo -e "${GREEN}══════════════════════════════════════════════════════════════════${NC}"
    echo ""
    echo -e "  ${BLUE}Backend:${NC}  http://localhost:8000"
    echo -e "  ${BLUE}API Docs:${NC} http://localhost:8000/docs"
    echo -e "  ${BLUE}Frontend:${NC} http://localhost:5173"
    echo -e "  ${BLUE}Health:${NC}   http://localhost:8000/health"
    echo ""
    echo -e "  ${YELLOW}Demo Login:${NC} admin / Admin123!"
    echo -e "  ${YELLOW}Press Ctrl+C to stop all services${NC}"
    echo ""

    # Start backend in background
    cd "$SCRIPT_DIR/backend"
    source venv/bin/activate
    python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload &
    BACKEND_PID=$!
    print_success "Backend started (PID: $BACKEND_PID)"

    # Wait a bit for backend to start
    sleep 3

    # Start frontend in background
    cd "$SCRIPT_DIR/frontend"
    $PM run dev &
    FRONTEND_PID=$!
    print_success "Frontend started (PID: $FRONTEND_PID)"

    # Trap Ctrl+C
    trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; echo ''; print_warning 'Services stopped'; exit 0" INT

    # Wait for processes
    wait $BACKEND_PID $FRONTEND_PID
}

# Main
main() {
    check_prerequisites
    setup_backend
    setup_frontend
    start_services
}

main "$@"