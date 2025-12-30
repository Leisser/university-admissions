#!/bin/bash

# Complete Server Deployment Script
# Cleans server and deploys University Management System

set -e

# Configuration
SERVER_IP="159.89.147.185"
SERVER_USER="root"
DEPLOY_DIR="/opt/university-management"
SSH_KEY_OPTIONS=""

# Try different SSH key options
if [ -f ~/.ssh/github_actions_key ]; then
    SSH_KEY_OPTIONS="-i ~/.ssh/github_actions_key"
elif [ -f ~/.ssh/id_ed25519 ]; then
    SSH_KEY_OPTIONS="-i ~/.ssh/id_ed25519"
fi

echo "🚀 Starting deployment to $SERVER_IP..."
echo "📡 Testing SSH connection..."

# Test SSH connection
if ! ssh $SSH_KEY_OPTIONS -o ConnectTimeout=10 -o StrictHostKeyChecking=no $SERVER_USER@$SERVER_IP "echo 'SSH connection successful'"; then
    echo "❌ SSH connection failed!"
    echo ""
    echo "Please ensure:"
    echo "1. SSH key is authorized on the server"
    echo "2. Server is accessible"
    echo "3. Firewall allows SSH connections"
    echo ""
    echo "You can manually run the deployment commands on the server."
    exit 1
fi

echo "✅ SSH connection successful!"
echo ""
echo "🧹 Step 1: Cleaning up server..."

# Clean up everything on the server
ssh $SSH_KEY_OPTIONS -o StrictHostKeyChecking=no $SERVER_USER@$SERVER_IP << 'CLEANUP_EOF'
set -e

echo "📦 Stopping all Docker containers..."
docker stop $(docker ps -aq) 2>/dev/null || true
docker rm $(docker ps -aq) 2>/dev/null || true

echo "🗑️  Removing all Docker images..."
docker rmi $(docker images -q) 2>/dev/null || true

echo "🧹 Cleaning Docker system..."
docker system prune -af --volumes || true

echo "📁 Removing old deployment directory..."
rm -rf /opt/university-management || true
rm -rf /opt/admission || true

echo "📁 Creating fresh deployment directory..."
mkdir -p /opt/university-management
cd /opt/university-management

echo "✅ Server cleaned successfully!"
CLEANUP_EOF

echo ""
echo "📤 Step 2: Uploading project files..."

# Create a tarball of the university directory
cd /Users/mc/flutterProjects/admission
echo "📦 Creating deployment package..."
tar --exclude='node_modules' \
    --exclude='__pycache__' \
    --exclude='*.pyc' \
    --exclude='.git' \
    --exclude='.env' \
    --exclude='media' \
    --exclude='staticfiles' \
    --exclude='*.log' \
    -czf /tmp/university-deploy.tar.gz university/

# Upload to server
echo "📤 Uploading files to server..."
scp $SSH_KEY_OPTIONS -o StrictHostKeyChecking=no /tmp/university-deploy.tar.gz $SERVER_USER@$SERVER_IP:/tmp/

# Extract and deploy
echo ""
echo "🏗️  Step 3: Deploying on server..."

ssh $SSH_KEY_OPTIONS -o StrictHostKeyChecking=no $SERVER_USER@$SERVER_IP << 'DEPLOY_EOF'
set -e

cd /opt/university-management

echo "📦 Extracting files..."
tar -xzf /tmp/university-deploy.tar.gz --strip-components=1
rm /tmp/university-deploy.tar.gz

echo "🔧 Setting up environment..."
cd university

# Ensure production.env exists
if [ ! -f production.env ]; then
    echo "⚠️  production.env not found, creating from template..."
    if [ -f env_example.txt ]; then
        cp env_example.txt production.env
        echo "⚠️  Please update production.env with correct values!"
    fi
fi

# Make scripts executable
chmod +x *.sh 2>/dev/null || true

echo "🐳 Checking Docker..."
if ! command -v docker &> /dev/null; then
    echo "📦 Installing Docker..."
    curl -fsSL https://get.docker.com -o get-docker.sh
    sh get-docker.sh
    systemctl start docker
    systemctl enable docker
fi

if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "📦 Installing Docker Compose..."
    if ! docker compose version &> /dev/null; then
        curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
        chmod +x /usr/local/bin/docker-compose
    fi
fi

echo "🏗️  Building and starting services..."
docker compose -f docker-compose.prod.yml down --remove-orphans || true
docker compose -f docker-compose.prod.yml up -d --build

echo "⏳ Waiting for services to start..."
sleep 60

echo "🗄️  Running database migrations..."
docker compose -f docker-compose.prod.yml exec -T web python manage.py migrate || true

echo "📁 Collecting static files..."
docker compose -f docker-compose.prod.yml exec -T web python manage.py collectstatic --noinput || true

echo "📊 Checking service status..."
docker compose -f docker-compose.prod.yml ps

echo "✅ Deployment completed!"
DEPLOY_EOF

echo ""
echo "🎉 Deployment finished!"
echo ""
echo "🌐 Your applications should be available at:"
echo "   📊 API: https://api.campusize.com"
echo "   🎓 Student Portal: https://student.campusize.com"
echo "   🔧 Admin Dashboard: https://admin.campusize.com"
echo "   👨‍🏫 Faculty Portal: https://faculty.campusize.com"
echo "   🗄️  Database Admin: https://db.campusize.com"
echo ""
echo "📊 To check status, run:"
echo "   ssh $SSH_KEY_OPTIONS $SERVER_USER@$SERVER_IP 'cd /opt/university-management/university && docker compose -f docker-compose.prod.yml ps'"


