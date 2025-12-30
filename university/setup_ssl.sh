#!/bin/bash

# SSL Certificate Setup Script for campusize.com domains
# This script uses Let's Encrypt to generate SSL certificates

set -e

DOMAINS=(
    "api.campusize.com"
    "student.campusize.com"
    "admin.campusize.com"
    "faculty.campusize.com"
    "db.campusize.com"
)

EMAIL="${SSL_EMAIL:-admin@campusize.com}"

echo "🔒 Setting up SSL certificates for campusize.com domains..."
echo "📧 Using email: $EMAIL"
echo ""

# Install certbot if not already installed
if ! command -v certbot &> /dev/null; then
    echo "📦 Installing certbot..."
    apt-get update
    apt-get install -y certbot python3-certbot-nginx
fi

# Create certbot webroot directory
mkdir -p /var/www/certbot

# Stop nginx temporarily to free port 80 for certbot
echo "🛑 Stopping nginx temporarily..."
docker stop university_nginx_prod 2>/dev/null || true

# Generate certificates for each domain
for domain in "${DOMAINS[@]}"; do
    echo ""
    echo "🔐 Generating certificate for $domain..."
    
    certbot certonly \
        --standalone \
        --preferred-challenges http \
        -d "$domain" \
        --email "$EMAIL" \
        --agree-tos \
        --non-interactive \
        --keep-until-expiring || {
        echo "❌ Failed to generate certificate for $domain"
        echo "⚠️  Make sure the domain points to this server's IP address"
        continue
    }
    
    echo "✅ Certificate generated for $domain"
done

# Start nginx again
echo ""
echo "🚀 Starting nginx..."
docker start university_nginx_prod || docker compose -f docker-compose.prod.yml up -d nginx

echo ""
echo "✅ SSL setup complete!"
echo ""
echo "📋 Certificates are located at:"
for domain in "${DOMAINS[@]}"; do
    echo "   - /etc/letsencrypt/live/$domain/"
done
echo ""
echo "🔄 To auto-renew certificates, add this to crontab:"
echo "   0 0 * * * certbot renew --quiet && docker restart university_nginx_prod"


