#!/bin/bash

echo "🔧 Fixing Docker containers..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "⚠️  Docker daemon is not running. Please start Docker Desktop."
    echo "   On macOS: Open Docker Desktop application"
    exit 1
fi

echo "✅ Docker is running"
echo ""

# Start missing containers
echo "🚀 Starting missing containers..."

# Start web container first (others depend on it)
docker-compose up -d web

# Wait for web to be ready
echo "⏳ Waiting for web container to start..."
sleep 5

# Start nginx and faculty_portal (they depend on web)
docker-compose up -d nginx faculty_portal

# Restart unhealthy containers
echo "🔄 Restarting unhealthy containers..."
docker-compose restart celery_beat celery_flower

# Wait a bit for containers to initialize
sleep 3

echo ""
echo "📊 Container Status:"
docker-compose ps --format "table {{.Service}}\t{{.Status}}\t{{.Ports}}"

echo ""
echo "✅ Done! Check the status above."
echo ""
echo "If some containers are still not running, check logs with:"
echo "  docker-compose logs web"
echo "  docker-compose logs nginx"
echo "  docker-compose logs faculty_portal"

