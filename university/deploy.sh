#!/bin/bash

# University Management System Deployment Script
# This script deploys the entire system to production

set -e  # Exit on any error

echo "🚀 Starting University Management System Deployment..."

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

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    print_error "Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    print_error "Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Check if production.env exists
if [ ! -f "production.env" ]; then
    print_error "production.env file not found. Please create it first."
    exit 1
fi

# Stop existing containers
print_status "Stopping existing containers..."
docker-compose -f docker-compose.prod.yml down || true

# Remove old images to force rebuild
print_status "Removing old images..."
docker-compose -f docker-compose.prod.yml down --rmi all || true

# Build and start services
print_status "Building and starting services..."
docker-compose -f docker-compose.prod.yml up -d --build

# Wait for services to be healthy
print_status "Waiting for services to be healthy..."
sleep 30

# Check service health
print_status "Checking service health..."
docker-compose -f docker-compose.prod.yml ps

# Run database migrations
print_status "Running database migrations..."
docker-compose -f docker-compose.prod.yml exec web python manage.py migrate

# Collect static files
print_status "Collecting static files..."
docker-compose -f docker-compose.prod.yml exec web python manage.py collectstatic --noinput

# Create superuser if it doesn't exist
print_status "Creating superuser..."
docker-compose -f docker-compose.prod.yml exec web python setup_superuser.py || print_warning "Superuser creation failed or user already exists"

# Test API endpoints
print_status "Testing API endpoints..."
sleep 10

# Test API
if curl -f http://localhost:8000/api/public/universities/ > /dev/null 2>&1; then
    print_success "API is responding"
else
    print_warning "API health check failed"
fi

# Test Dashboard
if curl -f http://localhost:3001/ > /dev/null 2>&1; then
    print_success "Dashboard is responding"
else
    print_warning "Dashboard health check failed"
fi

# Test Student Portal
if curl -f http://localhost:3002/ > /dev/null 2>&1; then
    print_success "Student Portal is responding"
else
    print_warning "Student Portal health check failed"
fi

# Show final status
print_status "Deployment completed!"
echo ""
echo "🌐 Access your services:"
echo "   API: http://admissions-api.cloudandpillar.tech/api/"
echo "   Admin Dashboard: http://admissions-admin.cloudandpillar.tech/"
echo "   Student Portal: http://students.cloudandpillar.tech/"
echo "   Database Admin: http://admissions-db.cloudandpillar.tech/"
echo ""
echo "📊 Service Status:"
docker-compose -f docker-compose.prod.yml ps --format "table {{.Name}}\t{{.Status}}\t{{.Ports}}"

print_success "Deployment completed successfully! 🎉"
