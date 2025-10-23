#!/usr/bin/env python3
"""
DARWIN Cursor Session Sync Script

Este script automatiza o salvamento de sessões do Cursor no DARWIN Memory System.
Acessa o histórico de interações do Cursor e envia para a API do DARWIN.

Autor: DARWIN AI Assistant
Data: 2024
"""

import json
import os
import sys
import requests
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
import re

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('darwin_sync.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class CursorToDarwinSync:
    """Classe principal para sincronização Cursor -> DARWIN"""
    
    def __init__(self):
        self.api_url = "https://mcp-public.agourakis.med.br/jit-plugin/darwinSaveMemory"
        self.cursor_data_paths = [
            Path.home() / ".cursor-chat.json",
            Path.home() / ".cursor" / "chat.json",
            Path.home() / ".cursor" / "history.json",
            Path.home() / ".config" / "cursor" / "chat.json",
            Path.home() / ".config" / "cursor" / "history.json",
            # Caminhos alternativos para diferentes sistemas
            Path.home() / "AppData" / "Roaming" / "Cursor" / "chat.json",
            Path.home() / "Library" / "Application Support" / "Cursor" / "chat.json"
        ]
        
        # Configuração de requests
        self.session = requests.Session()
        self.session.verify = False  # Ignorar certificados se necessário
        self.session.headers.update({
            'Content-Type': 'application/json',
            'User-Agent': 'DARWIN-Cursor-Sync/1.0'
        })
        
        # Desabilitar warnings de SSL
        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

    def find_cursor_data_file(self) -> Optional[Path]:
        """Encontra o arquivo de dados do Cursor"""
        for path in self.cursor_data_paths:
            if path.exists():
                logger.info(f"Arquivo do Cursor encontrado: {path}")
                return path
        
        logger.warning("Nenhum arquivo de dados do Cursor encontrado nos caminhos esperados")
        return None

    def load_cursor_data(self, file_path: Path) -> List[Dict[str, Any]]:
        """Carrega dados do arquivo do Cursor"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Normalizar estrutura de dados
            if isinstance(data, list):
                return data
            elif isinstance(data, dict):
                # Tentar extrair lista de conversas
                if 'conversations' in data:
                    return data['conversations']
                elif 'history' in data:
                    return data['history']
                elif 'messages' in data:
                    return data['messages']
                else:
                    # Se for um único objeto, converter para lista
                    return [data]
            else:
                logger.error(f"Formato de dados inesperado: {type(data)}")
                return []
                
        except json.JSONDecodeError as e:
            logger.error(f"Erro ao decodificar JSON: {e}")
            return []
        except Exception as e:
            logger.error(f"Erro ao carregar arquivo: {e}")
            return []

    def extract_language_from_content(self, content: str) -> str:
        """Extrai linguagem de programação do conteúdo"""
        # Padrões para detectar linguagens
        language_patterns = {
            'python': [r'```python', r'import\s+\w+', r'def\s+\w+', r'class\s+\w+'],
            'javascript': [r'```javascript', r'```js', r'function\s+\w+', r'const\s+\w+', r'let\s+\w+'],
            'typescript': [r'```typescript', r'```ts', r'interface\s+\w+', r'type\s+\w+'],
            'java': [r'```java', r'public\s+class\s+\w+', r'import\s+java\.'],
            'cpp': [r'```cpp', r'```c\+\+', r'#include\s*<', r'std::'],
            'c': [r'```c\b', r'#include\s*<', r'int\s+main\s*\('],
            'rust': [r'```rust', r'fn\s+\w+', r'let\s+\w+:', r'use\s+\w+::'],
            'go': [r'```go', r'package\s+\w+', r'func\s+\w+', r'import\s+\('],
            'php': [r'```php', r'<\?php', r'\$\w+', r'function\s+\w+'],
            'ruby': [r'```ruby', r'def\s+\w+', r'class\s+\w+', r'require\s+'],
            'swift': [r'```swift', r'import\s+\w+', r'func\s+\w+', r'class\s+\w+'],
            'kotlin': [r'```kotlin', r'fun\s+\w+', r'class\s+\w+', r'import\s+\w+'],
            'sql': [r'```sql', r'SELECT\s+', r'INSERT\s+INTO', r'UPDATE\s+', r'DELETE\s+FROM'],
            'html': [r'```html', r'<html', r'<div', r'<span', r'<p>'],
            'css': [r'```css', r'\.\w+\s*{', r'#\w+\s*{', r'@media'],
            'json': [r'```json', r'{\s*"[^"]+"\s*:', r'\[\s*{'],
            'yaml': [r'```yaml', r'```yml', r'^\s*\w+:\s*', r'^\s*-\s*'],
            'markdown': [r'```markdown', r'```md', r'^#\s+', r'^\*\s+'],
            'bash': [r'```bash', r'```sh', r'#!/bin/bash', r'#!/bin/sh'],
            'powershell': [r'```powershell', r'```ps1', r'Get-\w+', r'Set-\w+']
        }
        
        content_lower = content.lower()
        
        for language, patterns in language_patterns.items():
            for pattern in patterns:
                if re.search(pattern, content_lower, re.IGNORECASE):
                    return language
        
        # Se não encontrou linguagem específica, verificar se tem código
        if '```' in content or 'def ' in content or 'function ' in content:
            return 'code'
        
        return 'chat'

    def generate_title(self, prompt: str) -> str:
        """Gera título a partir do prompt"""
        # Remove quebras de linha e espaços extras
        clean_prompt = re.sub(r'\s+', ' ', prompt.strip())
        
        # Pega as primeiras 8 palavras
        words = clean_prompt.split()[:8]
        title = ' '.join(words)
        
        # Limita a 60 caracteres
        if len(title) > 60:
            title = title[:57] + '...'
        
        return title

    def process_cursor_entry(self, entry: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Processa uma entrada do Cursor"""
        try:
            # Extrair prompt e resposta
            prompt = ""
            response = ""
            timestamp = None
            
            # Tentar diferentes estruturas de dados
            if 'messages' in entry:
                messages = entry['messages']
                for msg in messages:
                    if msg.get('role') == 'user':
                        prompt += msg.get('content', '') + '\n'
                    elif msg.get('role') == 'assistant':
                        response += msg.get('content', '') + '\n'
            elif 'conversation' in entry:
                conv = entry['conversation']
                if 'user' in conv:
                    prompt = conv['user']
                if 'assistant' in conv:
                    response = conv['assistant']
            elif 'prompt' in entry and 'response' in entry:
                prompt = entry['prompt']
                response = entry['response']
            elif 'input' in entry and 'output' in entry:
                prompt = entry['input']
                response = entry['output']
            else:
                # Tentar extrair de campos genéricos
                prompt = str(entry.get('user', entry.get('input', entry.get('query', ''))))
                response = str(entry.get('assistant', entry.get('output', entry.get('answer', ''))))
            
            # Extrair timestamp
            if 'timestamp' in entry:
                timestamp = entry['timestamp']
            elif 'created_at' in entry:
                timestamp = entry['created_at']
            elif 'date' in entry:
                timestamp = entry['date']
            
            if not prompt.strip() and not response.strip():
                logger.warning("Entrada sem conteúdo útil, pulando...")
                return None
            
            # Gerar título
            title = self.generate_title(prompt)
            
            # Combinar prompt e resposta
            content = f"**Prompt:**\n{prompt.strip()}\n\n**Resposta:**\n{response.strip()}"
            
            # Detectar linguagem
            language = self.extract_language_from_content(content)
            
            # Gerar tags
            tags = [language, 'cursor', 'ai-chat']
            if language != 'chat':
                tags.append('programming')
            
            # Adicionar timestamp se disponível
            if timestamp:
                tags.append(f'timestamp-{timestamp}')
            
            return {
                'content': content,
                'title': title,
                'platform': 'cursor',
                'domain': 'code',
                'tags': tags,
                'timestamp': timestamp or datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Erro ao processar entrada: {e}")
            return None

    def send_to_darwin(self, data: Dict[str, Any]) -> bool:
        """Envia dados para a API do DARWIN"""
        try:
            # Preparar payload (remover timestamp se não for esperado pela API)
            payload = {k: v for k, v in data.items() if k != 'timestamp'}
            
            response = self.session.post(self.api_url, json=payload, timeout=30)
            
            if response.status_code == 200:
                logger.info(f"✅ Enviado com sucesso: {data['title']}")
                return True
            else:
                logger.error(f"❌ Erro na API (status {response.status_code}): {response.text}")
                return False
                
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Erro de conexão: {e}")
            return False
        except Exception as e:
            logger.error(f"❌ Erro inesperado: {e}")
            return False

    def sync_cursor_to_darwin(self) -> Dict[str, int]:
        """Executa a sincronização completa"""
        logger.info("🚀 Iniciando sincronização Cursor -> DARWIN")
        
        # Encontrar arquivo de dados
        cursor_file = self.find_cursor_data_file()
        if not cursor_file:
            logger.error("❌ Arquivo de dados do Cursor não encontrado")
            return {'total': 0, 'processed': 0, 'sent': 0, 'errors': 0}
        
        # Carregar dados
        logger.info(f"📖 Carregando dados de: {cursor_file}")
        cursor_data = self.load_cursor_data(cursor_file)
        
        if not cursor_data:
            logger.warning("⚠️ Nenhum dado encontrado no arquivo")
            return {'total': 0, 'processed': 0, 'sent': 0, 'errors': 0}
        
        logger.info(f"📊 Encontradas {len(cursor_data)} entradas")
        
        # Processar entradas
        stats = {'total': len(cursor_data), 'processed': 0, 'sent': 0, 'errors': 0}
        
        for i, entry in enumerate(cursor_data):
            try:
                logger.info(f"🔄 Processando entrada {i+1}/{len(cursor_data)}")
                
                processed_entry = self.process_cursor_entry(entry)
                if not processed_entry:
                    stats['errors'] += 1
                    continue
                
                stats['processed'] += 1
                
                # Enviar para DARWIN
                if self.send_to_darwin(processed_entry):
                    stats['sent'] += 1
                else:
                    stats['errors'] += 1
                    
            except Exception as e:
                logger.error(f"❌ Erro ao processar entrada {i+1}: {e}")
                stats['errors'] += 1
        
        # Resumo final
        logger.info("📈 Resumo da sincronização:")
        logger.info(f"   Total de entradas: {stats['total']}")
        logger.info(f"   Processadas: {stats['processed']}")
        logger.info(f"   Enviadas com sucesso: {stats['sent']}")
        logger.info(f"   Erros: {stats['errors']}")
        
        return stats

def main():
    """Função principal"""
    print("🧠 DARWIN Cursor Session Sync")
    print("=" * 50)
    
    try:
        sync = CursorToDarwinSync()
        stats = sync.sync_cursor_to_darwin()
        
        if stats['sent'] > 0:
            print(f"\n✅ Sincronização concluída! {stats['sent']} sessões enviadas para o DARWIN.")
        else:
            print(f"\n⚠️ Nenhuma sessão foi enviada. Verifique os logs para detalhes.")
            
    except KeyboardInterrupt:
        print("\n⏹️ Sincronização interrompida pelo usuário.")
    except Exception as e:
        print(f"\n❌ Erro fatal: {e}")
        logger.error(f"Erro fatal: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
