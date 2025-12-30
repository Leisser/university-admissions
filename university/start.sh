#!/bin/bash

# University Management System Startup Script
echo "🚀 Starting University Management System..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Check if docker-compose is available
if ! command -v docker-compose &> /dev/null; then
    echo "❌ docker-compose is not installed. Please install docker-compose first."
    exit 1
fi

echo "📦 Building and starting all services..."

# Build and start all services
docker-compose up --build -d

echo "⏳ Waiting for services to be ready..."

# Wait for database to be ready
echo "🗄️  Waiting for database..."
until docker-compose exec db pg_isready -U university_user -d university_management > /dev/null 2>&1; do
    sleep 2
done

# Wait for Redis to be ready
echo "🔴 Waiting for Redis..."
until docker-compose exec redis redis-cli ping > /dev/null 2>&1; do
    sleep 2
done

# Wait for Django to be ready
echo "🐍 Waiting for Django..."
until docker-compose exec web python manage.py check > /dev/null 2>&1; do
    sleep 2
done

# Run migrations
echo "🔄 Running database migrations..."
docker-compose exec web python manage.py migrate

# Create superuser
echo "👤 Creating superuser..."
docker-compose exec web python manage.py create_superuser --force

echo "✅ All services are ready!"
echo ""
echo "🌐 Access your applications:"
echo "   📊 Dashboard:        http://localhost:3001"
echo "   🎓 Student Portal:   http://localhost:3002"
echo "   🔧 Django Admin:     http://localhost:8000/admin"
echo "   📚 API Docs:         http://localhost:8000/api/docs"
echo "   🌸 Celery Flower:    http://localhost:5555"
echo "   🗄️  pgAdmin:          http://localhost:8080"
echo "   🔴 Redis Commander:  http://localhost:8081"
echo ""
echo "📋 Default credentials:"
echo "   Django Admin: enoch.mbuga@gmail.com / poppush123"
echo "   pgAdmin: admin@university.com / admin123"
echo ""
echo "📝 To view logs: docker-compose logs -f [service_name]"
echo "🛑 To stop: docker-compose down"
echo "🔄 To restart: docker-compose restart [service_name]"
