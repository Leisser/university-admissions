#!/bin/bash

# University Management System Health Check Script
# This script checks the health of all services

set -e  # Exit on any error

echo "🏥 University Management System Health Check"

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

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    print_error "Docker is not running"
    exit 1
fi

print_status "Checking Docker containers..."

# Check container status
CONTAINERS=$(docker-compose -f docker-compose.prod.yml ps --format "table {{.Name}}\t{{.Status}}")

echo "$CONTAINERS"

# Check individual services
print_status "Checking service endpoints..."

# Check API
if curl -f -s http://localhost:8000/api/public/universities/ > /dev/null; then
    print_success "API (port 8000) is responding"
else
    print_error "API (port 8000) is not responding"
fi

# Check Dashboard
if curl -f -s http://localhost:3001/ > /dev/null; then
    print_success "Dashboard (port 3001) is responding"
else
    print_error "Dashboard (port 3001) is not responding"
fi

# Check Student Portal
if curl -f -s http://localhost:3002/ > /dev/null; then
    print_success "Student Portal (port 3002) is responding"
else
    print_error "Student Portal (port 3002) is not responding"
fi

# Check pgAdmin
if curl -f -s http://localhost:8080/ > /dev/null; then
    print_success "pgAdmin (port 8080) is responding"
else
    print_error "pgAdmin (port 8080) is not responding"
fi

# Check Database
if docker-compose -f docker-compose.prod.yml exec -T db pg_isready -U postgres > /dev/null 2>&1; then
    print_success "Database is responding"
else
    print_error "Database is not responding"
fi

# Check Redis
if docker-compose -f docker-compose.prod.yml exec -T redis redis-cli ping > /dev/null 2>&1; then
    print_success "Redis is responding"
else
    print_error "Redis is not responding"
fi

# Check subdomain routing
print_status "Checking subdomain routing..."

# Check API subdomain
if curl -f -s -H 'Host: admissions-api.cloudandpillar.tech' http://localhost/api/public/universities/ > /dev/null; then
    print_success "API subdomain routing is working"
else
    print_error "API subdomain routing is not working"
fi

# Check Admin Dashboard subdomain
if curl -f -s -H 'Host: admissions-admin.cloudandpillar.tech' http://localhost/ | grep -q "University Management Dashboard"; then
    print_success "Admin Dashboard subdomain routing is working"
else
    print_error "Admin Dashboard subdomain routing is not working"
fi

# Check Student Portal subdomain
if curl -f -s -H 'Host: students.cloudandpillar.tech' http://localhost/ > /dev/null; then
    print_success "Student Portal subdomain routing is working"
else
    print_error "Student Portal subdomain routing is not working"
fi

# Check Database subdomain (pgAdmin)
if curl -f -s -H 'Host: admissions-db.cloudandpillar.tech' http://localhost/ > /dev/null; then
    print_success "Database subdomain (pgAdmin) is working"
else
    print_error "Database subdomain (pgAdmin) is not working"
fi

# Check disk space
print_status "Checking disk space..."
DISK_USAGE=$(df -h / | awk 'NR==2 {print $5}' | sed 's/%//')
if [ "$DISK_USAGE" -lt 80 ]; then
    print_success "Disk usage is healthy ($DISK_USAGE%)"
else
    print_warning "Disk usage is high ($DISK_USAGE%)"
fi

# Check memory usage
print_status "Checking memory usage..."
MEMORY_USAGE=$(free | awk 'NR==2{printf "%.0f", $3*100/$2}')
if [ "$MEMORY_USAGE" -lt 80 ]; then
    print_success "Memory usage is healthy ($MEMORY_USAGE%)"
else
    print_warning "Memory usage is high ($MEMORY_USAGE%)"
fi

# Check logs for errors
print_status "Checking for recent errors in logs..."
ERROR_COUNT=$(docker-compose -f docker-compose.prod.yml logs --since=1h 2>&1 | grep -i error | wc -l)
if [ "$ERROR_COUNT" -eq 0 ]; then
    print_success "No recent errors found in logs"
else
    print_warning "Found $ERROR_COUNT recent errors in logs"
fi

print_status "Health check completed!"
