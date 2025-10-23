# Direct Web Deployment (No Tunnel Needed)

## 🎯 Since You Have a Fixed Public IP

You can expose Darwin directly without Cloudflare Tunnel. Here's how:

## Option 1: Direct Port Forwarding (Simplest)

### 1. Configure Your Router/Firewall
Forward these ports to your server:
- **Port 443 → 3333** (HTTPS to MCP API)
- **Port 80 → 3333** (HTTP to MCP API, optional)
- **Port 3001 → 3001** (Darwin Frontend, optional)

### 2. Update Cloudflare DNS
In Cloudflare dashboard, set:
```
Type: A
Name: api
Content: YOUR_PUBLIC_WAN_IP
Proxy: ✅ ON (for HTTPS/CDN)

Type: A
Name: darwin
Content: YOUR_PUBLIC_WAN_IP
Proxy: ✅ ON (for HTTPS/CDN)
```

### 3. Run Services
```bash
# Start MCP web server
npm run start:web

# Or use Docker
docker compose -f docker-compose.web-exposed.yml up -d
```

## Option 2: Nginx Reverse Proxy (Recommended)

### 1. Install Nginx
```bash
sudo apt-get update
sudo apt-get install nginx certbot python3-certbot-nginx
```

### 2. Create Nginx Configuration
```bash
sudo nano /etc/nginx/sites-available/darwin
```

```nginx
# API Server
server {
    listen 80;
    server_name api.agourakis.med.br;

    location / {
        proxy_pass http://localhost:3333;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}

# Frontend
server {
    listen 80;
    server_name darwin.agourakis.med.br;

    location / {
        proxy_pass http://localhost:3001;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### 3. Enable Site & Get SSL Certificate
```bash
# Enable the site
sudo ln -s /etc/nginx/sites-available/darwin /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx

# Get free SSL certificates from Let's Encrypt
sudo certbot --nginx -d api.agourakis.med.br -d darwin.agourakis.med.br
```

### 4. Configure Firewall
```bash
# Open necessary ports
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

## Option 3: Docker with Traefik (Auto-SSL)

Create `docker-compose.traefik.yml`:
```yaml
version: '3.8'

services:
  traefik:
    image: traefik:v2.10
    container_name: traefik
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock:ro
      - ./letsencrypt:/letsencrypt
    command:
      - --api.insecure=true
      - --providers.docker=true
      - --entrypoints.web.address=:80
      - --entrypoints.websecure.address=:443
      - --certificatesresolvers.letsencrypt.acme.email=your-email@example.com
      - --certificatesresolvers.letsencrypt.acme.storage=/letsencrypt/acme.json
      - --certificatesresolvers.letsencrypt.acme.httpchallenge.entrypoint=web
    networks:
      - darwin-network

  darwin-mcp-web:
    build:
      context: ./mcp-darwin-server
      dockerfile: Dockerfile
    container_name: darwin-mcp-web
    environment:
      - PORT=3333
      - DARWIN_API_BASE=http://localhost:8091
      - OLLAMA_API_BASE=http://ollama:11434
    labels:
      - traefik.enable=true
      - traefik.http.routers.api.rule=Host(`api.agourakis.med.br`)
      - traefik.http.routers.api.entrypoints=websecure
      - traefik.http.routers.api.tls.certresolver=letsencrypt
      - traefik.http.services.api.loadbalancer.server.port=3333
    networks:
      - darwin-network

  darwin-frontend:
    image: darwin-frontend:latest
    container_name: darwin-frontend
    labels:
      - traefik.enable=true
      - traefik.http.routers.frontend.rule=Host(`darwin.agourakis.med.br`)
      - traefik.http.routers.frontend.entrypoints=websecure
      - traefik.http.routers.frontend.tls.certresolver=letsencrypt
      - traefik.http.services.frontend.loadbalancer.server.port=3001
    networks:
      - darwin-network

networks:
  darwin-network:
    driver: bridge
```

Run with:
```bash
docker compose -f docker-compose.traefik.yml up -d
```

## 🔒 Security Recommendations

### 1. Use HTTPS (Required)
- Option 2 (Nginx) or Option 3 (Traefik) handle this automatically
- If using Option 1, configure Cloudflare's SSL/TLS mode to "Full"

### 2. Firewall Rules
```bash
# Only allow specific ports
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow ssh
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

### 3. Rate Limiting
Add to Nginx config:
```nginx
limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;

server {
    location /execute/ {
        limit_req zone=api burst=20 nodelay;
        proxy_pass http://localhost:3333;
    }
}
```

## 🧪 Testing

### Local Test
```bash
curl http://localhost:3333/health
```

### Remote Test (after setup)
```bash
curl https://api.agourakis.med.br/health
curl https://api.agourakis.med.br/tools
```

## 📝 DNS Settings at Cloudflare

Since you have a fixed IP, your Cloudflare DNS should be:

```
api.agourakis.med.br    →  A Record  →  YOUR_PUBLIC_IP  (Proxied)
darwin.agourakis.med.br →  A Record  →  YOUR_PUBLIC_IP  (Proxied)
```

With Cloudflare proxy ON, you get:
- Free SSL certificates
- DDoS protection
- CDN caching
- Hide your real IP

## 🎯 Which Option to Choose?

- **Option 1**: Quick testing, not for production
- **Option 2**: Best for production, manual SSL renewal
- **Option 3**: Best for Docker environments, automatic everything

## 🚀 Quick Start Commands

```bash
# Option 2 - Nginx (Recommended)
sudo apt-get install nginx certbot python3-certbot-nginx
# Copy nginx config from above
sudo certbot --nginx -d api.agourakis.med.br -d darwin.agourakis.med.br
npm run start:web

# Option 3 - Docker with Traefik
docker compose -f docker-compose.traefik.yml up -d
```

Your Darwin is ready for the web! 🌐