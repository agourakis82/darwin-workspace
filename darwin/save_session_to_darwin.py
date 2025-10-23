#!/usr/bin/env python3
"""
Script para salvar documentação da sessão no DARWIN.
"""

import requests
import json
from pathlib import Path
from datetime import datetime

# Configuração
DARWIN_URL = "http://localhost:8090/api/v1/memory/save"
BASE_PATH = Path(__file__).parent

# Lista de documentos para salvar
DOCS = [
    {
        "file": "SESSAO_COMPLETA_2025-10-13-14.md",
        "title": "Sessão Completa 2025-10-13/14",
        "domain": "general",
        "tags": ["desenvolvimento", "sessao-completa", "resumo", "2025-10-13"]
    },
    {
        "file": "INDEX_MCP_FIX.md",
        "title": "Índice de Documentação MCP",
        "domain": "general",
        "tags": ["desenvolvimento", "indice", "navegacao", "mcp"]
    },
    {
        "file": "FINAL_SUMMARY_MCP_FIX.md",
        "title": "Sumário Final - Fix MCP 404",
        "domain": "general",
        "tags": ["desenvolvimento", "mcp", "fix-404", "sumario"]
    },
    {
        "file": "QUICK_REFERENCE_MCP.md",
        "title": "Referência Rápida MCP",
        "domain": "general",
        "tags": ["desenvolvimento", "mcp", "referencia", "comandos"]
    },
    {
        "file": "SUCCESS_REPORT.md",
        "title": "Relatório de Sucesso - MCP",
        "domain": "general",
        "tags": ["desenvolvimento", "mcp", "relatorio", "validacao"]
    },
    {
        "file": "CUSTOM_GPT_MCP_PUBLIC_SETUP.md",
        "title": "Guia Setup Custom GPT",
        "domain": "general",
        "tags": ["desenvolvimento", "custom-gpt", "setup", "guia"]
    },
]

def save_to_darwin(title, content, domain, tags):
    """Salva conteúdo no DARWIN."""
    # Truncar conteúdo se muito grande
    truncated_content = content[:8000] if len(content) > 8000 else content
    
    payload = {
        "content": f"# {title}\n\n{truncated_content}",
        "title": title,
        "platform": "other",
        "domain": domain,
        "tags": tags
    }
    
    try:
        response = requests.post(DARWIN_URL, json=payload, timeout=10)
        if response.status_code == 200:
            print(f"✅ {title}")
            return True
        else:
            print(f"❌ {title} - Status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ {title} - Erro: {e}")
        return False

def main():
    """Processa todos os documentos."""
    print("=" * 60)
    print("SALVANDO DOCUMENTAÇÃO DA SESSÃO NO DARWIN")
    print("=" * 60)
    print()
    
    saved = 0
    failed = 0
    
    for doc in DOCS:
        file_path = BASE_PATH / doc["file"]
        
        if not file_path.exists():
            print(f"⚠️  {doc['title']} - Arquivo não encontrado")
            failed += 1
            continue
        
        # Ler conteúdo
        content = file_path.read_text(encoding='utf-8')
        
        # Salvar no DARWIN
        if save_to_darwin(doc["title"], content, doc["domain"], doc["tags"]):
            saved += 1
        else:
            failed += 1
    
    print()
    print("=" * 60)
    print(f"RESULTADO: {saved} salvos, {failed} falhas")
    print("=" * 60)

if __name__ == "__main__":
    main()

