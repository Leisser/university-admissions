#!/bin/bash

# University Management System - GitHub Deployment Script
# This script deploys the application from GitHub to a production server

set -e  # Exit immediately if a command exits with a non-zero status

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
    echo -e "${GREEN}[✓]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[⚠]${NC} $1"
}

print_error() {
    echo -e "${RED}[✗]${NC} $1"
}

# Configuration
GITHUB_REPO="https://github.com/Cloud-and-Pillar/university-monorepo.git"
DEPLOY_DIR="/opt/university-management"
BACKUP_DIR="/opt/university-management/backups"

print_status "🚀 Starting GitHub deployment process..."

# Check if running as root or with sudo
if [ "$EUID" -ne 0 ]; then
    print_error "This script must be run as root or with sudo"
    exit 1
fi

# Create deployment directory
print_status "Creating deployment directory..."
mkdir -p "$DEPLOY_DIR"
mkdir -p "$BACKUP_DIR"

# Navigate to deployment directory
cd "$DEPLOY_DIR"

# Check if this is a fresh deployment or update
if [ -d ".git" ]; then
    print_status "Updating existing deployment..."
    
    # Create backup before updating
    print_status "Creating backup before update..."
    if [ -f "backup.sh" ]; then
        ./backup.sh
    fi
    
    # Stop services
    print_status "Stopping services..."
    if [ -f "docker-compose.prod.yml" ]; then
        docker-compose -f docker-compose.prod.yml down --remove-orphans || true
    fi
    
    # Pull latest changes
    print_status "Pulling latest changes from GitHub..."
    git pull origin main
    
else
    print_status "Fresh deployment - cloning repository..."
    
    # Clone repository
    git clone "$GITHUB_REPO" .
    
    # Set proper permissions
    chown -R root:root .
    chmod +x *.sh
fi

# Check if production.env exists
if [ ! -f "production.env" ]; then
    print_error "production.env file not found!"
    print_status "Please create production.env with your configuration:"
    echo ""
    echo "DEBUG=False"
    echo "SECRET_KEY=your-super-secret-production-key"
    echo "DATABASE_URL=postgresql://postgres:your-secure-password@db:5432/university_management"
    echo "ALLOWED_HOSTS=your-domain.com,your-server-ip"
    echo "CORS_ALLOWED_ORIGINS=https://your-domain.com"
    echo ""
    exit 1
fi

# Check if Docker and Docker Compose are installed
print_status "Checking Docker installation..."
if ! command -v docker &> /dev/null; then
    print_error "Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    print_error "Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

print_success "Docker and Docker Compose are installed"

# Build and start services
print_status "Building and starting services..."
docker-compose -f docker-compose.prod.yml down --remove-orphans || true
docker-compose -f docker-compose.prod.yml build --no-cache
docker-compose -f docker-compose.prod.yml up -d

# Wait for services to be ready
print_status "Waiting for services to start..."
sleep 30

# Run database migrations
print_status "Running database migrations..."
docker-compose -f docker-compose.prod.yml exec -T web python manage.py migrate --noinput

# Collect static files
print_status "Collecting static files..."
docker-compose -f docker-compose.prod.yml exec -T web python manage.py collectstatic --noinput

# Create superuser if it doesn't exist
print_status "Checking for superuser..."
if ! docker-compose -f docker-compose.prod.yml exec -T web python manage.py shell -c "from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.filter(is_superuser=True).exists()" | grep -q "True"; then
    print_status "Creating superuser..."
    docker-compose -f docker-compose.prod.yml exec -T web python setup_superuser.py
else
    print_success "Superuser already exists"
fi

# Restart web service to load new static files and migrations
print_status "Restarting web service..."
docker-compose -f docker-compose.prod.yml restart web

# Wait for services to be ready
print_status "Waiting for services to restart..."
sleep 20

# Run health checks
print_status "Running health checks..."
if [ -f "health-check.sh" ]; then
    ./health-check.sh
else
    print_warning "Health check script not found, skipping health checks"
fi

# Show service status
print_status "Service status:"
docker-compose -f docker-compose.prod.yml ps

print_success "🎉 Deployment completed successfully!"
print_status "Services are now running:"
echo ""
echo "  📊 Admin Dashboard: http://admissions-admin.cloudandpillar.tech"
echo "  🎓 Student Portal: http://students.cloudandpillar.tech"
echo "  🔧 API Backend: http://admissions-api.cloudandpillar.tech"
echo "  🗄️  Database Admin: http://admissions-db.cloudandpillar.tech"
echo ""
print_status "To check logs: docker-compose -f docker-compose.prod.yml logs -f"
print_status "To stop services: docker-compose -f docker-compose.prod.yml down"
print_status "To update: Run this script again"
