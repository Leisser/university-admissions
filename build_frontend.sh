#!/bin/bash

# Build script for University Management System Frontend Applications
# This script builds both the dashboard and student portal applications

set -e

echo "🏗️  Building University Management System Frontend Applications..."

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

# Build Dashboard
print_status "Building Dashboard application..."
cd dashboard

if [ ! -f "package.json" ]; then
    print_error "package.json not found in dashboard directory!"
    exit 1
fi

# Install dependencies if node_modules doesn't exist
if [ ! -d "node_modules" ]; then
    print_status "Installing dashboard dependencies..."
    npm install
fi

# Build the dashboard
print_status "Building dashboard for production..."
npm run build

if [ $? -eq 0 ]; then
    print_success "Dashboard built successfully!"
else
    print_error "Dashboard build failed!"
    exit 1
fi

cd ..

# Build Student Portal
print_status "Building Student Portal application..."
cd studentportal

if [ ! -f "package.json" ]; then
    print_error "package.json not found in studentportal directory!"
    exit 1
fi

# Install dependencies if node_modules doesn't exist
if [ ! -d "node_modules" ]; then
    print_status "Installing student portal dependencies..."
    npm install
fi

# Build the student portal
print_status "Building student portal for production..."
npm run build

if [ $? -eq 0 ]; then
    print_success "Student Portal built successfully!"
else
    print_error "Student Portal build failed!"
    exit 1
fi

cd ..

# Copy built files to Django static directory
print_status "Copying built files to Django static directory..."

# Create static directories if they don't exist
mkdir -p university/static/dashboard
mkdir -p university/static/studentportal

# Copy dashboard build
if [ -d "dashboard/dist" ]; then
    print_status "Copying dashboard build files..."
    cp -r dashboard/dist/* university/static/dashboard/
    print_success "Dashboard files copied to university/static/dashboard/"
else
    print_warning "Dashboard dist directory not found. Skipping copy."
fi

# Copy student portal build
if [ -d "studentportal/dist" ]; then
    print_status "Copying student portal build files..."
    cp -r studentportal/dist/* university/static/studentportal/
    print_success "Student portal files copied to university/static/studentportal/"
else
    print_warning "Student portal dist directory not found. Skipping copy."
fi

# Collect Django static files
print_status "Collecting Django static files..."
cd university

if [ -f "manage.py" ]; then
    python manage.py collectstatic --noinput
    print_success "Django static files collected!"
else
    print_warning "manage.py not found. Skipping Django static collection."
fi

cd ..

print_success "🎉 Frontend build process completed successfully!"
print_status "You can now:"
print_status "  1. Run the Django development server: cd university && python manage.py runserver"
print_status "  2. Or use Docker: cd university && docker-compose up"
print_status "  3. Access the applications at:"
print_status "     - Dashboard: http://localhost:8000/dashboard/"
print_status "     - Student Portal: http://localhost:8000/studentportal/"
print_status "     - Admin: http://localhost:8000/admin/"
