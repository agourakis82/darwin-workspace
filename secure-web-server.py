#!/usr/bin/env python3
"""
Secure HTTP server for DARWIN Web Interface with authentication
"""

import http.server
import socketserver
import os
import sys
import hashlib
import secrets
import time
import json
from urllib.parse import urlparse, parse_qs
from http.cookies import SimpleCookie

# Security Configuration
SECRET_KEY = os.environ.get('DARWIN_SECRET_KEY', secrets.token_hex(32))
ADMIN_USER = os.environ.get('DARWIN_ADMIN_USER', 'admin')
ADMIN_PASS = os.environ.get('DARWIN_ADMIN_PASS', 'darwin2024!')
SESSION_TIMEOUT = int(os.environ.get('DARWIN_SESSION_TIMEOUT', '3600'))  # 1 hour

# API Key for Custom GPT access
API_KEY = os.environ.get('DARWIN_API_KEY', 'darwin-gpt-2024-secure-key')

# Rate limiting (simple in-memory)
RATE_LIMIT = {}  # IP -> {count, last_reset}
RATE_LIMIT_MAX = 100  # requests per hour
RATE_LIMIT_WINDOW = 3600  # seconds

def hash_password(password):
    """Hash password with salt"""
    salt = secrets.token_hex(16)
    hash_obj = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
    return f"{salt}:{hash_obj.hex()}"

def verify_password(password, stored_hash):
    """Verify password against stored hash"""
    try:
        salt, hash_hex = stored_hash.split(':')
        hash_obj = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
        return hash_obj.hex() == hash_hex
    except:
        return False

def check_rate_limit(client_ip):
    """Simple rate limiting"""
    now = time.time()
    if client_ip not in RATE_LIMIT:
        RATE_LIMIT[client_ip] = {'count': 0, 'last_reset': now}
    
    client_data = RATE_LIMIT[client_ip]
    
    # Reset if window expired
    if now - client_data['last_reset'] > RATE_LIMIT_WINDOW:
        client_data['count'] = 0
        client_data['last_reset'] = now
    
    client_data['count'] += 1
    
    return client_data['count'] <= RATE_LIMIT_MAX

def generate_session_token():
    """Generate secure session token"""
    return secrets.token_urlsafe(32)

# Simple session storage (in production, use Redis/Database)
SESSIONS = {}  # token -> {user, expires}

def create_session(username):
    """Create new session"""
    token = generate_session_token()
    expires = time.time() + SESSION_TIMEOUT
    SESSIONS[token] = {'user': username, 'expires': expires}
    return token

def validate_session(token):
    """Validate session token"""
    if token not in SESSIONS:
        return False
    
    session = SESSIONS[token]
    if time.time() > session['expires']:
        del SESSIONS[token]
        return False
    
    return session['user']

def get_client_ip(request_handler):
    """Get client IP address"""
    # Check for Cloudflare headers first
    cf_ip = request_handler.headers.get('CF-Connecting-IP')
    if cf_ip:
        return cf_ip
    
    x_forwarded = request_handler.headers.get('X-Forwarded-For')
    if x_forwarded:
        return x_forwarded.split(',')[0].strip()
    
    return request_handler.client_address[0]

class SecureDARWINHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        client_ip = get_client_ip(self)
        
        # Rate limiting
        if not check_rate_limit(client_ip):
            self.send_error(429, "Rate limit exceeded")
            return
        
        parsed_path = urlparse(self.path)
        
        # API endpoints - handle first
        if parsed_path.path.startswith('/api/'):
            if not self.check_authentication():
                self.send_error(401, "Authentication required")
                return
            self.serve_api_proxy(method='GET')
        # Public endpoints (no auth required)
        elif parsed_path.path in ['/', '/login', '/favicon.ico', '/extension', '/darwin-custom-gpt-schema.json']:
            if parsed_path.path == '/login':
                self.serve_login_page()
            elif parsed_path.path == '/extension':
                self.serve_extension()
            elif parsed_path.path == '/darwin-custom-gpt-schema.json':
                self.serve_schema_json()
            else:
                self.serve_secure_interface()
        else:
            # Protected endpoints
            if not self.check_authentication():
                self.redirect_to_login()
                return
            self.serve_secure_interface()
    
    def do_POST(self):
        client_ip = get_client_ip(self)
        
        # Rate limiting
        if not check_rate_limit(client_ip):
            self.send_error(429, "Rate limit exceeded")
            return
        
        parsed_path = urlparse(self.path)
        
        if parsed_path.path == '/login':
            self.handle_login()
        elif parsed_path.path == '/logout':
            self.handle_logout()
        elif parsed_path.path.startswith('/api/'):
            # API calls - require authentication
            if not self.check_authentication():
                self.send_error(401, "Authentication required")
                return
            self.serve_api_proxy(method='POST')
        else:
            self.send_error(404, "Not found")
    
    def do_OPTIONS(self):
        """Handle CORS preflight requests"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization, X-API-Key')
        self.end_headers()
    
    def check_api_key(self):
        """Check if request has valid API key (for Custom GPT)"""
        auth_header = self.headers.get('Authorization', '')
        if auth_header.startswith('Bearer '):
            provided_key = auth_header[7:]  # Remove 'Bearer '
            return provided_key == API_KEY
        
        # Also check X-API-Key header
        api_key_header = self.headers.get('X-API-Key', '')
        return api_key_header == API_KEY
    
    def check_authentication(self):
        """Check if user is authenticated (session or API key)"""
        # Check API key first (for Custom GPT)
        if self.check_api_key():
            return True
            
        # Check session cookie (for web interface)
        cookie_header = self.headers.get('Cookie')
        if not cookie_header:
            return False
        
        cookies = SimpleCookie(cookie_header)
        if 'session_token' not in cookies:
            return False
        
        token = cookies['session_token'].value
        user = validate_session(token)
        
        if user:
            # Update session expiry
            if token in SESSIONS:
                SESSIONS[token]['expires'] = time.time() + SESSION_TIMEOUT
            return True
        
        return False
    
    def redirect_to_login(self):
        """Redirect to login page"""
        self.send_response(302)
        self.send_header('Location', '/login')
        self.end_headers()
    
    def serve_login_page(self):
        """Serve login page"""
        html = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>DARWIN - Login</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            margin: 0;
        }
        .login-container {
            background: white;
            padding: 40px;
            border-radius: 12px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            width: 100%;
            max-width: 400px;
        }
        h1 { 
            color: #667eea; 
            text-align: center;
            margin-bottom: 30px;
        }
        .form-group {
            margin-bottom: 20px;
        }
        label {
            display: block;
            margin-bottom: 5px;
            font-weight: 500;
        }
        input[type="text"], input[type="password"] {
            width: 100%;
            padding: 12px;
            border: 1px solid #ddd;
            border-radius: 6px;
            font-size: 16px;
        }
        button {
            width: 100%;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 12px;
            border: none;
            border-radius: 6px;
            font-size: 16px;
            cursor: pointer;
        }
        .error {
            color: #e74c3c;
            text-align: center;
            margin-top: 15px;
        }
    </style>
</head>
<body>
    <div class="login-container">
        <h1>🧠 DARWIN 2.0</h1>
        <form method="POST" action="/login">
            <div class="form-group">
                <label for="username">Usuário:</label>
                <input type="text" id="username" name="username" required>
            </div>
            <div class="form-group">
                <label for="password">Senha:</label>
                <input type="password" id="password" name="password" required>
            </div>
            <button type="submit">Entrar</button>
        </form>
        <div id="error" class="error" style="display: none;"></div>
    </div>
    
    <script>
        // Handle login errors
        const urlParams = new URLSearchParams(window.location.search);
        const error = urlParams.get('error');
        if (error) {
            document.getElementById('error').textContent = error;
            document.getElementById('error').style.display = 'block';
        }
    </script>
</body>
</html>"""
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))
    
    def handle_login(self):
        """Handle login POST"""
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        
        try:
            # Parse form data
            form_data = parse_qs(post_data.decode('utf-8'))
            username = form_data.get('username', [None])[0]
            password = form_data.get('password', [None])[0]
            
            if username == ADMIN_USER and password == ADMIN_PASS:
                # Create session
                token = create_session(username)
                
                # Set cookie
                self.send_response(302)
                self.send_header('Location', '/')
                self.send_header('Set-Cookie', f'session_token={token}; HttpOnly; Secure; SameSite=Strict; Max-Age={SESSION_TIMEOUT}')
                self.end_headers()
            else:
                # Login failed
                self.send_response(302)
                self.send_header('Location', '/login?error=Credenciais%20inválidas')
                self.end_headers()
                
        except Exception as e:
            self.send_response(302)
            self.send_header('Location', '/login?error=Erro%20no%20servidor')
            self.end_headers()
    
    def handle_logout(self):
        """Handle logout"""
        cookie_header = self.headers.get('Cookie')
        if cookie_header:
            cookies = SimpleCookie(cookie_header)
            if 'session_token' in cookies:
                token = cookies['session_token'].value
                if token in SESSIONS:
                    del SESSIONS[token]
        
        self.send_response(302)
        self.send_header('Location', '/login')
        self.send_header('Set-Cookie', 'session_token=; HttpOnly; Secure; SameSite=Strict; Expires=Thu, 01 Jan 1970 00:00:00 GMT')
        self.end_headers()
    
    def serve_secure_interface(self):
        """Serve the secure DARWIN Web Interface"""
        try:
            with open('darwin-web-interface.html', 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Update API URL and add logout button
            content = content.replace(
                "const API_URL = window.location.origin + '/api/v1';",
                "const API_URL = window.location.origin + '/api/v1';\n    // Add logout functionality\n    function logout() { fetch('/logout', {method: 'POST', credentials: 'include'}).then(() => window.location.href='/login'); }"
            )
            
            # Add logout button to the header
            logout_html = '''
    <div style="position: absolute; top: 20px; right: 20px;">
        <button onclick="logout()" style="background: #e74c3c; color: white; border: none; padding: 8px 16px; border-radius: 4px; cursor: pointer;">
            Logout
        </button>
    </div>'''
            
            content = content.replace('<div class="header">', f'<div class="header">{logout_html}')
            
            # Add security headers
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('X-Frame-Options', 'DENY')
            self.send_header('X-XSS-Protection', '1; mode=block')
            self.send_header('Content-Security-Policy', "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'")
            self.end_headers()
            self.wfile.write(content.encode('utf-8'))
            
        except FileNotFoundError:
            self.send_error(404, "DARWIN Web Interface not found")
    
    def serve_extension(self):
        """Serve extension download page (no auth required)"""
        html = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>DARWIN Browser Extension</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }
        .container {
            background: white;
            padding: 40px;
            border-radius: 12px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }
        h1 { color: #667eea; }
        .step {
            background: #f8f9fa;
            padding: 20px;
            margin: 20px 0;
            border-radius: 8px;
            border-left: 4px solid #667eea;
        }
        .download-btn {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px 30px;
            border: none;
            border-radius: 8px;
            font-size: 16px;
            cursor: pointer;
            text-decoration: none;
            display: inline-block;
            margin: 10px 0;
        }
        code {
            background: #f1f3f4;
            padding: 2px 6px;
            border-radius: 4px;
            font-family: 'Courier New', monospace;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🧠 DARWIN Browser Extension</h1>
        
        <div class="step">
            <h3>📥 Download</h3>
            <p>Clique para baixar a extensão DARWIN Memory Assistant:</p>
            <a href="/download-extension" class="download-btn">📦 Download Extension</a>
        </div>
        
        <div class="step">
            <h3>🔐 Autenticação Necessária</h3>
            <p>Para usar a extensão, você precisa estar autenticado no sistema:</p>
            <a href="/login" class="download-btn">🔑 Fazer Login</a>
        </div>
        
        <div class="step">
            <h3>🔧 Instalação - Chrome/Edge</h3>
            <ol>
                <li>Baixe o arquivo ZIP acima</li>
                <li>Extraia em uma pasta</li>
                <li>Acesse <code>chrome://extensions</code> ou <code>edge://extensions</code></li>
                <li>Ative "Modo desenvolvedor" (toggle no canto superior direito)</li>
                <li>Clique "Carregar sem compactação" / "Load unpacked"</li>
                <li>Selecione a pasta extraída</li>
            </ol>
        </div>
        
        <div class="step">
            <h3>🌐 Acessar Interface Web</h3>
            <p>Use a interface web completa (requer autenticação):</p>
            <a href="/" class="download-btn">🧠 DARWIN Web Interface</a>
        </div>
    </div>
</body>
</html>"""
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))
    
    def serve_schema_json(self):
        """Serve the Custom GPT schema JSON"""
        try:
            with open('darwin-custom-gpt-schema.json', 'r', encoding='utf-8') as f:
                content = f.read()
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json; charset=utf-8')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Access-Control-Allow-Methods', 'GET, OPTIONS')
            self.send_header('Access-Control-Allow-Headers', 'Content-Type')
            self.send_header('Cache-Control', 'public, max-age=3600')  # Cache for 1 hour
            self.end_headers()
            self.wfile.write(content.encode('utf-8'))
            
        except FileNotFoundError:
            self.send_error(404, "Schema JSON not found")
    
    def serve_api_proxy(self, method='GET'):
        """Proxy API requests to DARWIN Core (with auth)"""
        import requests
        
        try:
            # Forward request to DARWIN Core
            core_url = f"http://localhost:8090{self.path}"
            
            # Prepare headers
            headers = {}
            for header_name, header_value in self.headers.items():
                # Skip problematic headers
                if header_name.lower() not in ['host', 'content-length']:
                    headers[header_name] = header_value
            
            # Read request body for POST requests
            data = None
            if method == 'POST':
                content_length = int(self.headers.get('Content-Length', 0))
                if content_length > 0:
                    data = self.rfile.read(content_length)
            
            # Make request to DARWIN Core
            if method == 'POST':
                response = requests.post(core_url, headers=headers, data=data, timeout=30)
            else:
                response = requests.get(core_url, headers=headers, timeout=30)
            
            # Forward response
            self.send_response(response.status_code)
            
            # Forward headers (skip some security-sensitive ones)
            skip_headers = {'content-encoding', 'transfer-encoding', 'connection', 'server'}
            for key, value in response.headers.items():
                if key.lower() not in skip_headers:
                    self.send_header(key, value)
            
            # Add CORS headers for web interface
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
            self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
            
            self.end_headers()
            self.wfile.write(response.content)
            
        except requests.exceptions.ConnectionError as e:
            self.send_error(502, f"DARWIN Core not accessible: {str(e)}")
        except requests.exceptions.Timeout as e:
            self.send_error(504, f"DARWIN Core timeout: {str(e)}")
        except Exception as e:
            self.send_error(502, f"API Gateway Error: {str(e)}")

def main():
    PORT = int(os.environ.get('DARWIN_WEB_PORT', 8092))
    
    # Change to the script directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    print(f"🔒 Starting SECURE DARWIN Web Server on port {PORT}")
    print(f"🔐 Default credentials: {ADMIN_USER} / {ADMIN_PASS}")
    print(f"⚠️  Change DARWIN_ADMIN_USER and DARWIN_ADMIN_PASS environment variables!")
    
    with socketserver.TCPServer(("", PORT), SecureDARWINHandler) as httpd:
        print(f"🌐 Secure Interface: http://localhost:{PORT}/")
        print(f"📥 Extension Download: http://localhost:{PORT}/extension")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n✅ Secure server stopped")

if __name__ == "__main__":
    main()
