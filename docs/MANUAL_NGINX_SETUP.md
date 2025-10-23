# Manual Nginx Setup Commands

Run these commands in your terminal with sudo access:

## Step 1: Install Nginx and Certbot
```bash
sudo apt-get update
sudo apt-get install -y nginx certbot python3-certbot-nginx
```

## Step 2: Copy Nginx Configuration
```bash
sudo cp /home/agourakis82/workspace/kec-biomaterials-scaffolds/nginx-darwin.conf /etc/nginx/sites-available/darwin
```

## Step 3: Enable the Site
```bash
sudo ln -sf /etc/nginx/sites-available/darwin /etc/nginx/sites-enabled/darwin
sudo rm -f /etc/nginx/sites-enabled/default
```

## Step 4: Test and Reload Nginx
```bash
sudo nginx -t
sudo systemctl reload nginx
```

## Step 5: Configure Firewall
```bash
sudo ufw allow 'Nginx Full'
sudo ufw allow OpenSSH
sudo ufw --force enable
```

## Step 6: Get SSL Certificates
```bash
sudo certbot --nginx --non-interactive --agree-tos \
  --email your-email@example.com \
  -d api.agourakis.med.br \
  -d darwin.agourakis.med.br
```

## Step 7: Create systemd Service for MCP Server
```bash
sudo tee /etc/systemd/system/darwin-mcp.service << EOF
[Unit]
Description=Darwin MCP Web Server
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=/home/agourakis82/workspace/kec-biomaterials-scaffolds/mcp-darwin-server
ExecStart=/usr/bin/npm run start:web
Restart=always
RestartSec=10
Environment="NODE_ENV=production"
Environment="PORT=3333"

[Install]
WantedBy=multi-user.target
EOF
```

## Step 8: Start the Service
```bash
sudo systemctl daemon-reload
sudo systemctl enable darwin-mcp
sudo systemctl start darwin-mcp
```

## Step 9: Check Status
```bash
sudo systemctl status nginx
sudo systemctl status darwin-mcp
```

## Step 10: Test Your Endpoints
```bash
# Local test
curl http://localhost:3333/health

# Public test (after DNS propagation)
curl https://api.agourakis.med.br/health
curl https://api.agourakis.med.br/tools
```

## Troubleshooting

### If Certbot fails:
- Make sure ports 80 and 443 are forwarded to your server
- Check that DNS is pointing to your public IP: `nslookup api.agourakis.med.br`

### If Nginx fails to start:
```bash
sudo nginx -t  # Check for config errors
sudo journalctl -xe  # Check system logs
```

### If MCP service fails:
```bash
sudo journalctl -u darwin-mcp -f  # View service logs
```

## Your Services Will Be Available At:
- **API**: https://api.agourakis.med.br
- **Frontend**: https://darwin.agourakis.med.br