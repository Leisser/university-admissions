#!/bin/bash

# Development script for University Management System Frontend Applications
# This script runs both the dashboard and student portal in development mode

set -e

echo "🚀 Starting University Management System Frontend Development Servers..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if we're in the right directory
if [ ! -d "dashboard" ] || [ ! -d "studentportal" ]; then
    print_error "Dashboard and/or studentportal directories not found!"
    print_error "Please run this script from the admission directory."
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    print_error "Node.js is not installed. Please install Node.js first."
    exit 1
fi

# Check if npm is installed
if ! command -v npm &> /dev/null; then
    print_error "npm is not installed. Please install npm first."
    exit 1
fi

print_status "Node.js version: $(node --version)"
print_status "npm version: $(npm --version)"

# Function to cleanup background processes
cleanup() {
    print_status "Shutting down development servers..."
    jobs -p | xargs -r kill
    exit 0
}

# Set up signal handlers
trap cleanup SIGINT SIGTERM

# Install dependencies for dashboard if needed
if [ ! -d "dashboard/node_modules" ]; then
    print_status "Installing dashboard dependencies..."
    cd dashboard
    npm install
    cd ..
fi

# Install dependencies for student portal if needed
if [ ! -d "studentportal/node_modules" ]; then
    print_status "Installing student portal dependencies..."
    cd studentportal
    npm install
    cd ..
fi

# Start dashboard development server
print_status "Starting Dashboard development server on port 5173..."
cd dashboard
npm run dev &
DASHBOARD_PID=$!
cd ..

# Wait a moment for the dashboard to start
sleep 3

# Start student portal development server
print_status "Starting Student Portal development server on port 5174..."
cd studentportal
npm run dev &
STUDENT_PORTAL_PID=$!
cd ..

# Wait a moment for the student portal to start
sleep 3

print_success "🎉 Development servers started successfully!"
print_status "Applications are now running at:"
print_status "  📊 Dashboard: http://localhost:5173"
print_status "  🎓 Student Portal: http://localhost:5174"
print_status ""
print_status "Backend API should be running at: http://localhost:8000"
print_status ""
print_status "Press Ctrl+C to stop all servers"

# Wait for background processes
wait
