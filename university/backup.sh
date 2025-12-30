#!/bin/bash

# University Management System Backup Script
# This script creates backups of the database and media files

set -e  # Exit on any error

echo "💾 Starting University Management System Backup..."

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

# Create backup directory
BACKUP_DIR="backups/$(date +%Y%m%d_%H%M%S)"
mkdir -p "$BACKUP_DIR"

print_status "Creating backup in directory: $BACKUP_DIR"

# Check if containers are running
if ! docker-compose -f docker-compose.prod.yml ps | grep -q "university_db_prod.*Up"; then
    print_error "Database container is not running. Please start the services first."
    exit 1
fi

# Backup database
print_status "Backing up database..."
docker-compose -f docker-compose.prod.yml exec -T db pg_dump -U postgres university_management > "$BACKUP_DIR/database.sql"
print_success "Database backup completed: $BACKUP_DIR/database.sql"

# Backup media files
print_status "Backing up media files..."
if docker-compose -f docker-compose.prod.yml exec -T web test -d /app/media; then
    docker-compose -f docker-compose.prod.yml exec -T web tar -czf - -C /app media > "$BACKUP_DIR/media.tar.gz"
    print_success "Media files backup completed: $BACKUP_DIR/media.tar.gz"
else
    print_warning "No media files found to backup"
fi

# Backup static files
print_status "Backing up static files..."
if docker-compose -f docker-compose.prod.yml exec -T web test -d /app/staticfiles; then
    docker-compose -f docker-compose.prod.yml exec -T web tar -czf - -C /app staticfiles > "$BACKUP_DIR/staticfiles.tar.gz"
    print_success "Static files backup completed: $BACKUP_DIR/staticfiles.tar.gz"
else
    print_warning "No static files found to backup"
fi

# Create backup info file
cat > "$BACKUP_DIR/backup_info.txt" << EOF
Backup Information
==================
Date: $(date)
System: University Management System
Database: university_management
Backup Directory: $BACKUP_DIR

Files:
- database.sql: PostgreSQL database dump
- media.tar.gz: Media files (if any)
- staticfiles.tar.gz: Static files (if any)

To restore:
1. Stop services: docker-compose -f docker-compose.prod.yml down
2. Restore database: docker-compose -f docker-compose.prod.yml exec -T db psql -U postgres university_management < database.sql
3. Restore media: docker-compose -f docker-compose.prod.yml exec -T web tar -xzf media.tar.gz -C /app
4. Restore static: docker-compose -f docker-compose.prod.yml exec -T web tar -xzf staticfiles.tar.gz -C /app
5. Start services: docker-compose -f docker-compose.prod.yml up -d
EOF

print_success "Backup completed successfully! 🎉"
print_status "Backup location: $BACKUP_DIR"
print_status "Backup info: $BACKUP_DIR/backup_info.txt"

# Show backup size
BACKUP_SIZE=$(du -sh "$BACKUP_DIR" | cut -f1)
print_status "Backup size: $BACKUP_SIZE"
