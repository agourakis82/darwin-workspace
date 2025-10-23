#!/usr/bin/env python3
"""
Simple HTTP server to serve DARWIN Web Interface and Extension
"""

import http.server
import socketserver
import os
import sys
from urllib.parse import urlparse, parse_qs
import json

class DARWINHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed_path = urlparse(self.path)
        
        # Serve web interface
        if parsed_path.path == '/' or parsed_path.path == '/interface':
            self.serve_interface()
        elif parsed_path.path == '/extension':
            self.serve_extension()
        elif parsed_path.path == '/download-extension':
            self.download_extension()
        else:
            # Default to interface
            self.serve_interface()
    
    def serve_interface(self):
        """Serve the DARWIN Web Interface"""
        try:
            # Read and serve the HTML file
            with open('darwin-web-interface.html', 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Update API URL to use the current domain
            content = content.replace(
                "const API_URL = 'http://localhost:8090/api/v1';",
                "const API_URL = `https://${window.location.hostname}/api/v1`;"
            )
            
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(content.encode('utf-8'))
            
        except FileNotFoundError:
            self.send_error(404, "DARWIN Web Interface not found")
    
    def serve_extension(self):
        """Serve extension download page"""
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
            <h3>🚀 Como Usar</h3>
            <ol>
                <li>Acesse <a href="https://claude.ai" target="_blank">claude.ai</a></li>
                <li>Aparecerá um botão flutuante 🧠 no canto inferior direito</li>
                <li>Selecione texto e clique no botão para salvar no DARWIN</li>
                <li>Use o popup da extensão para buscar memórias</li>
            </ol>
        </div>
        
        <div class="step">
            <h3>🌐 Acessar Interface Web</h3>
            <p>Use a interface web completa:</p>
            <a href="/" class="download-btn">🧠 DARWIN Web Interface</a>
        </div>
    </div>
</body>
</html>"""
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))
    
    def download_extension(self):
        """Download extension as ZIP"""
        import zipfile
        import tempfile
        
        try:
            # Create temporary ZIP
            with tempfile.NamedTemporaryFile(delete=False, suffix='.zip') as tmp_file:
                with zipfile.ZipFile(tmp_file.name, 'w') as zipf:
                    extension_dir = 'darwin-browser-extension'
                    for root, dirs, files in os.walk(extension_dir):
                        for file in files:
                            file_path = os.path.join(root, file)
                            arc_path = os.path.relpath(file_path, extension_dir)
                            zipf.write(file_path, f'darwin-extension/{arc_path}')
                
                # Serve the ZIP
                with open(tmp_file.name, 'rb') as f:
                    content = f.read()
                
                self.send_response(200)
                self.send_header('Content-type', 'application/zip')
                self.send_header('Content-Disposition', 'attachment; filename="darwin-extension.zip"')
                self.end_headers()
                self.wfile.write(content)
                
                # Cleanup
                os.unlink(tmp_file.name)
                
        except Exception as e:
            self.send_error(500, f"Error creating extension package: {str(e)}")

def main():
    PORT = int(os.environ.get('DARWIN_WEB_PORT', 8092))
    
    # Change to the script directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    with socketserver.TCPServer(("", PORT), DARWINHandler) as httpd:
        print(f"🌐 DARWIN Web Server running on port {PORT}")
        print(f"📍 Interface: http://localhost:{PORT}/")
        print(f"📍 Extension: http://localhost:{PORT}/extension")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n✅ Server stopped")

if __name__ == "__main__":
    main()
