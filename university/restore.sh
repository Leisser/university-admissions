#!/bin/bash

# University Management System Restore Script
# This script restores the system from a backup

set -e  # Exit on any error

echo "🔄 Starting University Management System Restore..."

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

# Check if backup directory is provided
if [ $# -eq 0 ]; then
    print_error "Please provide the backup directory path."
    echo "Usage: $0 <backup_directory>"
    echo "Example: $0 backups/20241230_143022"
    exit 1
fi

BACKUP_DIR="$1"

# Check if backup directory exists
if [ ! -d "$BACKUP_DIR" ]; then
    print_error "Backup directory does not exist: $BACKUP_DIR"
    exit 1
fi

# Check if database.sql exists
if [ ! -f "$BACKUP_DIR/database.sql" ]; then
    print_error "Database backup file not found: $BACKUP_DIR/database.sql"
    exit 1
fi

print_status "Restoring from backup directory: $BACKUP_DIR"

# Stop services
print_status "Stopping services..."
docker-compose -f docker-compose.prod.yml down

# Start only database and redis
print_status "Starting database and redis..."
docker-compose -f docker-compose.prod.yml up -d db redis

# Wait for database to be ready
print_status "Waiting for database to be ready..."
sleep 10

# Restore database
print_status "Restoring database..."
docker-compose -f docker-compose.prod.yml exec -T db psql -U postgres -c "DROP DATABASE IF EXISTS university_management;"
docker-compose -f docker-compose.prod.yml exec -T db psql -U postgres -c "CREATE DATABASE university_management;"
docker-compose -f docker-compose.prod.yml exec -T db psql -U postgres university_management < "$BACKUP_DIR/database.sql"
print_success "Database restored successfully"

# Start all services
print_status "Starting all services..."
docker-compose -f docker-compose.prod.yml up -d

# Wait for services to be ready
print_status "Waiting for services to be ready..."
sleep 30

# Restore media files if they exist
if [ -f "$BACKUP_DIR/media.tar.gz" ]; then
    print_status "Restoring media files..."
    docker-compose -f docker-compose.prod.yml exec -T web tar -xzf - -C /app < "$BACKUP_DIR/media.tar.gz"
    print_success "Media files restored successfully"
else
    print_warning "No media files backup found"
fi

# Restore static files if they exist
if [ -f "$BACKUP_DIR/staticfiles.tar.gz" ]; then
    print_status "Restoring static files..."
    docker-compose -f docker-compose.prod.yml exec -T web tar -xzf - -C /app < "$BACKUP_DIR/staticfiles.tar.gz"
    print_success "Static files restored successfully"
else
    print_warning "No static files backup found"
fi

# Run migrations to ensure database is up to date
print_status "Running database migrations..."
docker-compose -f docker-compose.prod.yml exec web python manage.py migrate

# Collect static files
print_status "Collecting static files..."
docker-compose -f docker-compose.prod.yml exec web python manage.py collectstatic --noinput

# Test services
print_status "Testing services..."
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
print_status "Restore completed!"
echo ""
echo "🌐 Access your services:"
echo "   API: http://admissions-api.cloudandpillar.tech/api/"
echo "   Admin Dashboard: http://admissions-admin.cloudandpillar.tech/"
echo "   Student Portal: http://students.cloudandpillar.tech/"
echo "   Database Admin: http://admissions-db.cloudandpillar.tech/"
echo ""
echo "📊 Service Status:"
docker-compose -f docker-compose.prod.yml ps --format "table {{.Name}}\t{{.Status}}\t{{.Ports}}"

print_success "Restore completed successfully! 🎉"
