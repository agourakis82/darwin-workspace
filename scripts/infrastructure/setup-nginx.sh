#!/bin/bash

# Darwin Nginx Setup Script
# Run with: sudo bash setup-nginx.sh

set -e

echo "🚀 Setting up Nginx for Darwin..."

# Check if running as root
if [ "$EUID" -ne 0 ]; then
   echo "Please run as root (use sudo)"
   exit 1
fi

# Install dependencies
echo "📦 Installing Nginx and Certbot..."
apt-get update
apt-get install -y nginx certbot python3-certbot-nginx

# Copy configuration
echo "📝 Setting up Nginx configuration..."
cp nginx-darwin.conf /etc/nginx/sites-available/darwin

# Enable the site
ln -sf /etc/nginx/sites-available/darwin /etc/nginx/sites-enabled/darwin

# Remove default site if exists
rm -f /etc/nginx/sites-enabled/default

# Test configuration
echo "✅ Testing Nginx configuration..."
nginx -t

# Reload Nginx
echo "🔄 Reloading Nginx..."
systemctl reload nginx

# Configure firewall
echo "🔒 Configuring firewall..."
ufw allow 'Nginx Full'
ufw allow OpenSSH
ufw --force enable

# Get SSL certificates
echo "🔐 Obtaining SSL certificates..."
echo "Please ensure your DNS is pointing to this server's public IP"
echo ""
read -p "Enter your email for Let's Encrypt notifications: " EMAIL

certbot --nginx --non-interactive --agree-tos --email $EMAIL \
  -d api.agourakis.med.br \
  -d darwin.agourakis.med.br

# Setup auto-renewal
echo "⏰ Setting up auto-renewal..."
systemctl enable certbot.timer
systemctl start certbot.timer

# Create systemd service for MCP server
echo "🎯 Creating systemd service for Darwin MCP..."
cat > /etc/systemd/system/darwin-mcp.service << EOF
[Unit]
Description=Darwin MCP Web Server
After=network.target

[Service]
Type=simple
User=$SUDO_USER
WorkingDirectory=/home/$SUDO_USER/workspace/kec-biomaterials-scaffolds/mcp-darwin-server
ExecStart=/usr/bin/npm run start:web
Restart=always
RestartSec=10
Environment="NODE_ENV=production"
Environment="PORT=3333"

[Install]
WantedBy=multi-user.target
EOF

# Reload systemd and enable service
systemctl daemon-reload
systemctl enable darwin-mcp
systemctl start darwin-mcp

echo "✅ Setup complete!"
echo ""
echo "📊 Status:"
echo "- Nginx: $(systemctl is-active nginx)"
echo "- Darwin MCP: $(systemctl is-active darwin-mcp)"
echo "- SSL certificates: Installed"
echo ""
echo "🌐 Your services are now available at:"
echo "- API: https://api.agourakis.med.br"
echo "- Frontend: https://darwin.agourakis.med.br"
echo ""
echo "🧪 Test with:"
echo "curl https://api.agourakis.med.br/health"