#!/bin/bash

# University Management System - Auto Update Script
# This script automatically pulls updates from GitHub and redeploys the application

set -e  # Exit on any error

# Configuration
PROJECT_DIR="/opt/university-management"
LOG_FILE="/var/log/university-auto-update.log"
BACKUP_DIR="/opt/backups"
MAX_BACKUPS=7

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Logging function
log() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" | tee -a "$LOG_FILE"
}

# Error handling
error_exit() {
    log "ERROR: $1"
    exit 1
}

# Success message
success() {
    log "SUCCESS: $1"
}

# Info message
info() {
    log "INFO: $1"
}

# Check if running as root or with sudo
check_permissions() {
    if [[ $EUID -eq 0 ]]; then
        info "Running with root privileges"
    else
        info "Running with user privileges"
    fi
}

# Check if Docker is running
check_docker() {
    if ! docker info > /dev/null 2>&1; then
        error_exit "Docker is not running"
    fi
    info "Docker is running"
}

# Check if git repository exists
check_git_repo() {
    if [ ! -d "$PROJECT_DIR/.git" ]; then
        error_exit "Git repository not found at $PROJECT_DIR"
    fi
    info "Git repository found"
}

# Check for updates
check_updates() {
    cd "$PROJECT_DIR"
    
    # Fetch latest changes
    git fetch origin main
    
    # Compare local and remote commits
    LOCAL=$(git rev-parse HEAD)
    REMOTE=$(git rev-parse origin/main)
    
    if [ "$LOCAL" != "$REMOTE" ]; then
        info "New updates available"
        info "Local commit: $LOCAL"
        info "Remote commit: $REMOTE"
        return 0
    else
        info "No updates available"
        return 1
    fi
}

# Create database backup
create_backup() {
    info "Creating database backup..."
    
    # Create backup directory if it doesn't exist
    mkdir -p "$BACKUP_DIR"
    
    # Create backup filename with timestamp
    BACKUP_FILE="$BACKUP_DIR/university_backup_$(date +%Y%m%d_%H%M%S).sql"
    
    # Create database backup
    if docker-compose -f docker-compose.prod.yml exec -T db pg_dump -U postgres university_management > "$BACKUP_FILE" 2>/dev/null; then
        success "Database backup created: $BACKUP_FILE"
        
        # Compress backup
        gzip "$BACKUP_FILE"
        success "Backup compressed: ${BACKUP_FILE}.gz"
        
        # Clean up old backups
        cleanup_backups
    else
        error_exit "Failed to create database backup"
    fi
}

# Clean up old backups
cleanup_backups() {
    info "Cleaning up old backups..."
    
    # Keep only the last MAX_BACKUPS backup files
    ls -t "$BACKUP_DIR"/university_backup_*.sql.gz 2>/dev/null | tail -n +$((MAX_BACKUPS + 1)) | xargs -r rm
    
    info "Old backups cleaned up"
}

# Pull updates from GitHub
pull_updates() {
    info "Pulling updates from GitHub..."
    
    cd "$PROJECT_DIR"
    
    # Stash any local changes
    git stash
    
    # Pull latest changes
    if git pull origin main; then
        success "Updates pulled successfully"
    else
        error_exit "Failed to pull updates from GitHub"
    fi
}

# Deploy updates
deploy_updates() {
    info "Deploying updates..."
    
    cd "$PROJECT_DIR"
    
    # Stop existing containers
    info "Stopping existing containers..."
    docker-compose -f docker-compose.prod.yml down
    
    # Remove old images to free up space
    info "Cleaning up old Docker images..."
    docker image prune -f
    
    # Build and start new containers
    info "Building and starting new containers..."
    if docker-compose -f docker-compose.prod.yml up --build -d; then
        success "Containers started successfully"
    else
        error_exit "Failed to start containers"
    fi
    
    # Wait for services to be ready
    info "Waiting for services to be ready..."
    sleep 30
    
    # Run database migrations
    info "Running database migrations..."
    if docker-compose -f docker-compose.prod.yml exec -T web python manage.py migrate; then
        success "Database migrations completed"
    else
        error_exit "Database migrations failed"
    fi
    
    # Collect static files
    info "Collecting static files..."
    if docker-compose -f docker-compose.prod.yml exec -T web python manage.py collectstatic --noinput; then
        success "Static files collected"
    else
        error_exit "Failed to collect static files"
    fi
    
    # Restart services to ensure everything is running
    info "Restarting services..."
    docker-compose -f docker-compose.prod.yml restart
    
    success "Deployment completed successfully"
}

# Health check
health_check() {
    info "Performing health check..."
    
    # Wait a bit for services to fully start
    sleep 15
    
    # Check API health
    if curl -f http://localhost:8000/health/ > /dev/null 2>&1; then
        success "API health check passed"
    else
        error_exit "API health check failed"
    fi
    
    # Check if containers are running
    if docker-compose -f docker-compose.prod.yml ps | grep -q "Up"; then
        success "All containers are running"
    else
        error_exit "Some containers are not running"
    fi
}

# Send notification (optional)
send_notification() {
    local status=$1
    local message=$2
    
    # You can add notification logic here (email, Slack, etc.)
    # For now, just log the notification
    log "NOTIFICATION: $status - $message"
}

# Main execution
main() {
    log "Starting auto-update process..."
    
    # Check prerequisites
    check_permissions
    check_docker
    check_git_repo
    
    # Check for updates
    if check_updates; then
        info "Updates found, proceeding with deployment..."
        
        # Create backup before updating
        create_backup
        
        # Pull and deploy updates
        pull_updates
        deploy_updates
        
        # Perform health check
        health_check
        
        # Send success notification
        send_notification "SUCCESS" "Auto-update completed successfully"
        
        success "Auto-update process completed successfully"
    else
        info "No updates available, skipping deployment"
    fi
    
    log "Auto-update process finished"
}

# Run main function
main "$@"
