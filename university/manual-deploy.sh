#!/bin/bash

# Manual Deployment Script for University Management System
# Use this if GitHub Actions deployment fails

set -e

echo "🚀 Starting manual deployment..."

# Configuration
SERVER_IP="159.89.147.185"
SSH_KEY="~/.ssh/github_actions_key"

echo "📡 Connecting to server and cleaning up..."

# Step 1: Clean up existing containers
ssh -i $SSH_KEY root@$SERVER_IP << 'EOF'
cd /opt/university-management

echo "🧹 Cleaning up existing containers..."
docker compose -f docker-compose.prod.yml down --remove-orphans || true
docker ps -a --filter "name=university" --format "table {{.Names}}" | grep -v NAMES | xargs -r docker rm -f || true
docker container prune -f
docker system prune -f

echo "📥 Pulling latest changes..."
git fetch origin
git reset --hard origin/main
git clean -fd

echo "🏗️ Building and starting containers..."
docker compose -f docker-compose.prod.yml up --build -d

echo "⏳ Waiting for services to start..."
sleep 60

echo "🗄️ Checking database readiness..."
timeout 120 bash -c 'until docker compose -f docker-compose.prod.yml exec -T db pg_isready -U postgres; do sleep 5; done'

echo "🔄 Running migrations..."
docker compose -f docker-compose.prod.yml exec -T web python manage.py migrate

echo "📁 Collecting static files..."
docker compose -f docker-compose.prod.yml exec -T web python manage.py collectstatic --noinput

echo "⏳ Final wait for services..."
sleep 30

echo "🏥 Running health check..."
for i in {1..5}; do
  if curl -f http://localhost:8000/health/; then
    echo "✅ Health check passed!"
    break
  else
    echo "❌ Health check attempt $i failed, retrying..."
    sleep 10
  fi
done

echo "📊 Container status:"
docker compose -f docker-compose.prod.yml ps

echo "✅ Manual deployment completed!"
EOF

echo "🎉 Manual deployment finished!"
echo ""
echo "🌐 Your applications should now be available at:"
echo "   📊 Admin Dashboard: https://admissions-admin.cloudandpillar.tech"
echo "   🎓 Student Portal: https://students.cloudandpillar.tech"
echo "   🔧 API Backend: https://admissions-api.cloudandpillar.tech"
echo "   🗄️ Database Admin: https://admissions-db.cloudandpillar.tech"
