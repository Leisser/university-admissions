#!/bin/bash

# Setup script for automatic updates from GitHub
# This script sets up the auto-update system on your production server

set -e

# Configuration
PROJECT_DIR="/opt/university-management"
SCRIPT_DIR="/usr/local/bin"
LOG_DIR="/var/log"
BACKUP_DIR="/opt/backups"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}Setting up automatic updates for University Management System${NC}"

# Check if running as root
if [[ $EUID -ne 0 ]]; then
   echo -e "${RED}This script must be run as root${NC}"
   exit 1
fi

# Create necessary directories
echo -e "${YELLOW}Creating directories...${NC}"
mkdir -p "$BACKUP_DIR"
mkdir -p "$LOG_DIR"
chmod 755 "$BACKUP_DIR"
chmod 755 "$LOG_DIR"

# Copy auto-update script
echo -e "${YELLOW}Installing auto-update script...${NC}"
cp scripts/auto-update.sh "$SCRIPT_DIR/university-auto-update"
chmod +x "$SCRIPT_DIR/university-auto-update"

# Create systemd service for auto-updates
echo -e "${YELLOW}Creating systemd service...${NC}"
cat > /etc/systemd/system/university-auto-update.service << EOF
[Unit]
Description=University Management System Auto Update
After=network.target

[Service]
Type=oneshot
ExecStart=$SCRIPT_DIR/university-auto-update
User=root
Group=root
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

# Create systemd timer for scheduled updates
echo -e "${YELLOW}Creating systemd timer...${NC}"
cat > /etc/systemd/system/university-auto-update.timer << EOF
[Unit]
Description=University Management System Auto Update Timer
Requires=university-auto-update.service

[Timer]
OnCalendar=daily
Persistent=true
RandomizedDelaySec=3600

[Install]
WantedBy=timers.target
EOF

# Create webhook endpoint script for GitHub webhooks
echo -e "${YELLOW}Setting up webhook endpoint...${NC}"
cat > "$SCRIPT_DIR/university-webhook" << 'EOF'
#!/bin/bash

# GitHub webhook handler for immediate deployments
PROJECT_DIR="/opt/university-management"
LOG_FILE="/var/log/university-webhook.log"

log() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" | tee -a "$LOG_FILE"
}

# Read the webhook payload
PAYLOAD=$(cat)

# Parse the payload to check if it's a push to main branch
if echo "$PAYLOAD" | grep -q '"ref":"refs/heads/main"'; then
    log "Webhook triggered: Push to main branch detected"
    
    # Run auto-update script
    /usr/local/bin/university-auto-update
    
    if [ $? -eq 0 ]; then
        log "Webhook deployment completed successfully"
        echo "HTTP/1.1 200 OK"
        echo "Content-Type: text/plain"
        echo ""
        echo "Deployment completed successfully"
    else
        log "Webhook deployment failed"
        echo "HTTP/1.1 500 Internal Server Error"
        echo "Content-Type: text/plain"
        echo ""
        echo "Deployment failed"
    fi
else
    log "Webhook received but not a push to main branch, ignoring"
    echo "HTTP/1.1 200 OK"
    echo "Content-Type: text/plain"
    echo ""
    echo "Webhook received but not a push to main branch"
fi
EOF

chmod +x "$SCRIPT_DIR/university-webhook"

# Create nginx configuration for webhook endpoint
echo -e "${YELLOW}Configuring webhook endpoint...${NC}"
cat > /etc/nginx/sites-available/university-webhook << EOF
server {
    listen 80;
    server_name your-server-ip;  # Replace with your server IP or domain
    
    location /webhook/deploy {
        # Only allow POST requests
        limit_except POST {
            deny all;
        }
        
        # Pass to webhook script
        fastcgi_pass unix:/var/run/fcgiwrap.socket;
        fastcgi_param SCRIPT_FILENAME $SCRIPT_DIR/university-webhook;
        include fastcgi_params;
    }
}
EOF

# Reload systemd and start services
echo -e "${YELLOW}Starting services...${NC}"
systemctl daemon-reload
systemctl enable university-auto-update.timer
systemctl start university-auto-update.timer

# Create manual update script
echo -e "${YELLOW}Creating manual update script...${NC}"
cat > "$SCRIPT_DIR/university-update-now" << EOF
#!/bin/bash
echo "Triggering immediate update..."
/usr/local/bin/university-auto-update
EOF

chmod +x "$SCRIPT_DIR/university-update-now"

# Create status check script
echo -e "${YELLOW}Creating status check script...${NC}"
cat > "$SCRIPT_DIR/university-status" << EOF
#!/bin/bash
echo "=== University Management System Status ==="
echo "Auto-update timer status:"
systemctl status university-auto-update.timer --no-pager -l
echo ""
echo "Recent auto-update logs:"
tail -n 20 /var/log/university-auto-update.log
echo ""
echo "Container status:"
cd $PROJECT_DIR && docker-compose -f docker-compose.prod.yml ps
echo ""
echo "Recent backups:"
ls -la $BACKUP_DIR/university_backup_*.sql.gz 2>/dev/null | tail -n 5
EOF

chmod +x "$SCRIPT_DIR/university-status"

# Set up log rotation
echo -e "${YELLOW}Setting up log rotation...${NC}"
cat > /etc/logrotate.d/university-auto-update << EOF
/var/log/university-auto-update.log {
    daily
    missingok
    rotate 30
    compress
    delaycompress
    notifempty
    copytruncate
}
EOF

echo -e "${GREEN}Setup completed successfully!${NC}"
echo ""
echo -e "${BLUE}Available commands:${NC}"
echo "  university-auto-update     - Run auto-update manually"
echo "  university-update-now      - Trigger immediate update"
echo "  university-status          - Check system status"
echo ""
echo -e "${BLUE}Systemd services:${NC}"
echo "  systemctl status university-auto-update.timer"
echo "  systemctl start university-auto-update.timer"
echo "  systemctl stop university-auto-update.timer"
echo ""
echo -e "${YELLOW}Next steps:${NC}"
echo "1. Configure GitHub repository secrets for GitHub Actions"
echo "2. Set up SSL certificates for webhook endpoint"
echo "3. Test the auto-update system"
echo ""
echo -e "${GREEN}Auto-updates will run daily at 2 AM UTC${NC}"
