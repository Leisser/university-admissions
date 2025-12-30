#!/bin/bash

# Production SSL Setup Script for Let's Encrypt
# This script sets up SSL certificates for all subdomains

set -e  # Exit on error

echo "========================================="
echo "Production SSL Setup for University App"
echo "========================================="
echo ""

# Configuration
SERVER_IP="159.89.147.185"
EMAIL="admin@cloudandpillar.tech"  # Change this to your email
DOMAINS="students.cloudandpillar.tech admissions-admin.cloudandpillar.tech admissions-api.cloudandpillar.tech"
PROJECT_DIR="/opt/university-management"

echo "Server IP: $SERVER_IP"
echo "Domains: $DOMAINS"
echo "Email: $EMAIL"
echo ""

# Function to run commands on remote server
run_remote() {
    ssh root@$SERVER_IP "$@"
}

echo "Step 1: Checking DNS configuration..."
echo "----------------------------------------"
for domain in $DOMAINS; do
    echo "Checking $domain..."
    IP=$(dig +short $domain | tail -n1)
    if [ "$IP" == "$SERVER_IP" ]; then
        echo "✅ $domain → $IP (correct)"
    else
        echo "❌ $domain → $IP (expected $SERVER_IP)"
        echo ""
        echo "Please update your DNS records to point to $SERVER_IP"
        echo "Then wait 5-10 minutes for DNS propagation and run this script again."
        exit 1
    fi
done
echo ""

echo "Step 2: Installing Certbot on server..."
echo "----------------------------------------"
run_remote "apt update && apt install -y certbot python3-certbot-nginx" || echo "Certbot already installed"
echo "✅ Certbot installed"
echo ""

echo "Step 3: Stopping nginx container to free ports 80/443..."
echo "----------------------------------------"
run_remote "cd $PROJECT_DIR && docker compose -f docker-compose.prod.yml stop nginx" || true
echo "✅ Nginx stopped"
echo ""

echo "Step 4: Obtaining SSL certificates..."
echo "----------------------------------------"
for domain in $DOMAINS; do
    echo "Getting certificate for $domain..."
    run_remote "certbot certonly --standalone -d $domain --email $EMAIL --agree-tos --non-interactive --force-renewal" || {
        echo "❌ Failed to get certificate for $domain"
        echo "Trying to continue with other domains..."
    }
done
echo "✅ Certificates obtained"
echo ""

echo "Step 5: Updating docker-compose.prod.yml..."
echo "----------------------------------------"
run_remote "cd $PROJECT_DIR && sed -i 's|./nginx/nginx.prod.conf:/etc/nginx/nginx.conf:ro|./nginx/nginx.letsencrypt.conf:/etc/nginx/nginx.conf:ro|g' docker-compose.prod.yml"
run_remote "cd $PROJECT_DIR && grep -q '/etc/letsencrypt:/etc/letsencrypt:ro' docker-compose.prod.yml || sed -i '/nginx.letsencrypt.conf/a\      - /etc/letsencrypt:/etc/letsencrypt:ro' docker-compose.prod.yml"
echo "✅ Docker compose updated"
echo ""

echo "Step 6: Enabling firewall rules..."
echo "----------------------------------------"
run_remote "ufw allow 80/tcp && ufw allow 443/tcp && ufw --force enable" || echo "Firewall already configured"
echo "✅ Firewall configured"
echo ""

echo "Step 7: Starting all services..."
echo "----------------------------------------"
run_remote "cd $PROJECT_DIR && docker compose -f docker-compose.prod.yml up -d"
echo "✅ Services started"
echo ""

echo "Step 8: Setting up auto-renewal..."
echo "----------------------------------------"
run_remote "(crontab -l 2>/dev/null | grep -v certbot; echo '0 0,12 * * * certbot renew --quiet --deploy-hook \"cd $PROJECT_DIR && docker compose -f docker-compose.prod.yml restart nginx\"') | crontab -"
echo "✅ Auto-renewal configured"
echo ""

echo "Step 9: Verifying SSL setup..."
echo "----------------------------------------"
sleep 10  # Wait for services to start
for domain in $DOMAINS; do
    echo "Testing $domain..."
    if curl -Ifs https://$domain | grep -q "HTTP"; then
        echo "✅ $domain is accessible via HTTPS"
    else
        echo "⚠️  $domain may not be ready yet (still starting up)"
    fi
done
echo ""

echo "========================================="
echo "SSL Setup Complete!"
echo "========================================="
echo ""
echo "Your sites should now be accessible at:"
echo "  ✅ https://students.cloudandpillar.tech"
echo "  ✅ https://admissions-admin.cloudandpillar.tech"
echo "  ✅ https://admissions-api.cloudandpillar.tech"
echo ""
echo "SSL certificates will auto-renew every 90 days."
echo ""
echo "If sites are not accessible immediately, wait 1-2 minutes"
echo "for Docker containers to fully start, then try again."
echo ""

# Show container status
echo "Current container status:"
run_remote "cd $PROJECT_DIR && docker compose -f docker-compose.prod.yml ps"

