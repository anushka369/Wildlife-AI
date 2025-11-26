#!/bin/bash

# WildGuard AI - Project Setup Script
# This script helps set up the development environment

set -e  # Exit on error

echo "======================================"
echo "WildGuard AI - Project Setup"
echo "======================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_info() {
    echo -e "${YELLOW}ℹ${NC} $1"
}

# Check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check prerequisites
echo "Checking prerequisites..."
echo ""

# Python
if command_exists python3; then
    PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
    print_success "Python 3 found: $PYTHON_VERSION"
else
    print_error "Python 3 not found. Please install Python 3.8+"
    exit 1
fi

# Node.js
if command_exists node; then
    NODE_VERSION=$(node --version)
    print_success "Node.js found: $NODE_VERSION"
else
    print_error "Node.js not found. Please install Node.js 16+"
    exit 1
fi

# npm
if command_exists npm; then
    NPM_VERSION=$(npm --version)
    print_success "npm found: $NPM_VERSION"
else
    print_error "npm not found. Please install npm"
    exit 1
fi

# Docker (optional)
if command_exists docker; then
    DOCKER_VERSION=$(docker --version | cut -d' ' -f3 | tr -d ',')
    print_success "Docker found: $DOCKER_VERSION"
    HAS_DOCKER=true
else
    print_info "Docker not found (optional)"
    HAS_DOCKER=false
fi

# Docker Compose (optional)
if command_exists docker-compose; then
    COMPOSE_VERSION=$(docker-compose --version | cut -d' ' -f4 | tr -d ',')
    print_success "Docker Compose found: $COMPOSE_VERSION"
    HAS_COMPOSE=true
else
    print_info "Docker Compose not found (optional)"
    HAS_COMPOSE=false
fi

echo ""
echo "======================================"
echo "Setting up Python environment..."
echo "======================================"
echo ""

# Create virtual environment
if [ ! -d "venv" ]; then
    print_info "Creating Python virtual environment..."
    python3 -m venv venv
    print_success "Virtual environment created"
else
    print_info "Virtual environment already exists"
fi

# Activate virtual environment
print_info "Activating virtual environment..."
source venv/bin/activate

# Install Python dependencies
print_info "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt
print_success "Python dependencies installed"

echo ""
echo "======================================"
echo "Setting up Backend..."
echo "======================================"
echo ""

cd backend

if [ ! -d "node_modules" ]; then
    print_info "Installing backend dependencies..."
    npm install
    print_success "Backend dependencies installed"
else
    print_info "Backend dependencies already installed"
fi

cd ..

echo ""
echo "======================================"
echo "Setting up Frontend..."
echo "======================================"
echo ""

cd frontend

if [ ! -d "node_modules" ]; then
    print_info "Installing frontend dependencies..."
    npm install
    print_success "Frontend dependencies installed"
else
    print_info "Frontend dependencies already installed"
fi

cd ..

echo ""
echo "======================================"
echo "Setting up Environment..."
echo "======================================"
echo ""

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    print_info "Creating .env file from template..."
    cp .env.example .env
    print_success ".env file created"
    print_info "Please edit .env file with your configuration"
else
    print_info ".env file already exists"
fi

# Create necessary directories
print_info "Creating data directories..."
mkdir -p data/raw/audio
mkdir -p data/raw/vision
mkdir -p data/processed/audio
mkdir -p data/processed/vision
mkdir -p edge-impulse/audio-model
mkdir -p edge-impulse/vision-model
mkdir -p logs
print_success "Directories created"

echo ""
echo "======================================"
echo "Docker Setup (Optional)"
echo "======================================"
echo ""

if [ "$HAS_DOCKER" = true ] && [ "$HAS_COMPOSE" = true ]; then
    read -p "Do you want to start Docker services? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        print_info "Starting Docker services..."
        docker-compose up -d postgres mqtt
        print_success "Docker services started"
        print_info "Waiting for services to be ready..."
        sleep 10
        print_success "Services should be ready"
    fi
else
    print_info "Docker not available. You'll need to install PostgreSQL and Mosquitto manually."
fi

echo ""
echo "======================================"
echo "Edge Impulse CLI (Optional)"
echo "======================================"
echo ""

if ! command_exists edge-impulse-uploader; then
    read -p "Do you want to install Edge Impulse CLI? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        print_info "Installing Edge Impulse CLI..."
        npm install -g edge-impulse-cli
        print_success "Edge Impulse CLI installed"
    fi
else
    print_success "Edge Impulse CLI already installed"
fi

echo ""
echo "======================================"
echo "Setup Complete!"
echo "======================================"
echo ""

print_success "WildGuard AI development environment is ready!"
echo ""
echo "Next steps:"
echo ""
echo "1. Configure your environment:"
echo "   nano .env"
echo ""
echo "2. Download and prepare datasets:"
echo "   cd data/audio && python3 download_audio_dataset.py"
echo "   cd data/vision && python3 download_vision_dataset.py"
echo ""
echo "3. Start backend services:"
if [ "$HAS_DOCKER" = true ]; then
    echo "   docker-compose up -d"
else
    echo "   cd backend && npm start"
fi
echo ""
echo "4. Start frontend (in another terminal):"
echo "   cd frontend && npm start"
echo ""
echo "5. Read the documentation:"
echo "   - README.md for overview"
echo "   - QUICKSTART.md for quick setup"
echo "   - docs/ for detailed guides"
echo ""
echo "For Edge Impulse integration:"
echo "   - Login: edge-impulse-login"
echo "   - Upload data: python3 edge-impulse/upload_to_edge_impulse.py"
echo ""
echo "For Raspberry Pi deployment:"
echo "   - See: docs/deployment-guide.md"
echo ""
echo "======================================"
echo "Happy coding! 🐾"
echo "======================================"
