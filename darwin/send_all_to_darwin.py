#!/usr/bin/env python3
"""
Script para enviar TODO o conteúdo relevante do DARWIN para o DARWIN GPT.

Estratégia:
- Memórias individuais via /api/v1/memory/save
- Chunks de ~8000 chars
- Tags por tipo + plugin + módulo
- Log completo de progresso
"""

import requests
import json
import time
from pathlib import Path
from typing import List, Dict, Tuple
from datetime import datetime

# Configuração
DARWIN_URL = "http://localhost:8090/api/v1/memory/save"
BASE_PATH = Path("/home/agourakis82/workspace/kec-biomaterials-scaffolds")
CHUNK_SIZE = 8000
RETRY_ATTEMPTS = 3
RETRY_DELAY = 2

# Mapeamento de nomes de plugins para domínios válidos
PLUGIN_TO_DOMAIN = {
    'biomaterials': 'biomaterials',
    'chemistry': 'chemistry',
    'pbpk': 'pbpk',
    'psychiatry': 'psychiatry',
    'internal_medicine': 'internal_medicine',
    'meta_discovery': 'meta_discovery',
    'q1_scholar': 'q1_scholar',
    'discovery': 'discovery',
    'heliobiology': 'heliobiology',
    'complex_systems': 'complex_systems',
    'physics': 'physics',
    'philosophy': 'philosophy',
    'huggingface': 'general',  # HuggingFace não tem domínio próprio
    'quantum': 'quantum',
    'neuroscience': 'neuroscience',
}

# Estatísticas globais
stats = {
    'total_files': 0,
    'total_chunks': 0,
    'success': 0,
    'failed': 0,
    'skipped': 0,
    'start_time': None,
    'end_time': None
}

def chunk_text(content: str, title: str, max_size: int = CHUNK_SIZE) -> List[Tuple[str, str]]:
    """Divide conteúdo em chunks se necessário."""
    if len(content) <= max_size:
        return [(title, content)]
    
    chunks = []
    num_chunks = (len(content) + max_size - 1) // max_size
    
    for i in range(num_chunks):
        start = i * max_size
        end = min((i + 1) * max_size, len(content))
        chunk_title = f"{title} (Parte {i+1}/{num_chunks})"
        chunk_text = content[start:end]
        chunks.append((chunk_title, chunk_text))
    
    return chunks

def save_to_darwin(title: str, content: str, domain: str, tags: List[str]) -> bool:
    """Salva conteúdo no DARWIN com retry."""
    payload = {
        "content": content,
        "title": title,
        "platform": "other",
        "domain": domain,
        "tags": tags
    }
    
    for attempt in range(RETRY_ATTEMPTS):
        try:
            response = requests.post(DARWIN_URL, json=payload, timeout=30)
            if response.status_code == 200:
                return True
            else:
                if attempt < RETRY_ATTEMPTS - 1:
                    time.sleep(RETRY_DELAY)
                    continue
                else:
                    print(f"  ❌ Status {response.status_code}: {response.text[:100]}")
                    return False
        except Exception as e:
            if attempt < RETRY_ATTEMPTS - 1:
                time.sleep(RETRY_DELAY)
                continue
            else:
                print(f"  ❌ Erro: {e}")
                return False
    
    return False

def send_file(file_path: Path, title: str, domain: str, tags: List[str]) -> int:
    """Envia um arquivo (com chunking se necessário)."""
    global stats
    
    if not file_path.exists():
        print(f"  ⚠️ Arquivo não encontrado: {file_path}")
        stats['skipped'] += 1
        return 0
    
    try:
        content = file_path.read_text(encoding='utf-8')
    except Exception as e:
        print(f"  ❌ Erro ao ler arquivo: {e}")
        stats['failed'] += 1
        return 0
    
    chunks = chunk_text(content, title)
    stats['total_chunks'] += len(chunks)
    
    success_count = 0
    for chunk_title, chunk_content in chunks:
        if len(chunks) > 1:
            print(f"    📄 {chunk_title}")
        
        if save_to_darwin(chunk_title, chunk_content, domain, tags):
            stats['success'] += 1
            success_count += 1
            print(f"      ✅ Salvo")
        else:
            stats['failed'] += 1
            print(f"      ❌ Falhou")
        
        # Small delay entre chunks
        time.sleep(0.5)
    
    return success_count

def send_lote_1_documentacao():
    """LOTE 1: Documentação Principal."""
    print("\n" + "="*70)
    print("📚 LOTE 1: DOCUMENTAÇÃO PRINCIPAL")
    print("="*70)
    
    docs = [
        # Darwin root
        ("darwin/INDEX_MCP_FIX.md", "Índice de Documentação MCP"),
        ("darwin/SESSAO_COMPLETA_2025-10-13-14.md", "Sessão Completa 2025-10-13/14"),
        ("darwin/FINAL_SUMMARY_MCP_FIX.md", "Sumário Final - Fix MCP 404"),
        ("darwin/QUICK_REFERENCE_MCP.md", "Referência Rápida MCP"),
        ("darwin/SUCCESS_REPORT.md", "Relatório de Sucesso MCP"),
        ("darwin/EXECUTIVE_FINDINGS_MCP_404.md", "Achados Executivos MCP 404"),
        ("darwin/DARWIN_ARCHITECTURE_ANALYSIS.md", "Análise de Arquitetura DARWIN"),
        ("darwin/CONSOLIDATION_COMPLETE.md", "Consolidação Completa"),
        ("darwin/CUSTOM_GPT_SETUP.md", "Setup Custom GPT (Localhost)"),
        ("darwin/CUSTOM_GPT_MCP_PUBLIC_SETUP.md", "Setup Custom GPT (Público)"),
        
        # Docs folder
        ("docs/API_DOCUMENTATION.md", "Documentação da API"),
        ("docs/USER_GUIDE_MCP.md", "Guia de Usuário - MCP"),
        ("docs/USER_GUIDE_KEC.md", "Guia de Usuário - KEC"),
        ("docs/USER_GUIDE_SCIENTIFIC_VALIDATION.md", "Guia de Usuário - Validação Científica"),
        ("docs/SYSTEM_OVERVIEW.md", "Visão Geral do Sistema"),
        ("STATUS_ATUAL_SISTEMA.md", "Status Atual do Sistema"),
        ("EXECUTIVE_SUMMARY.md", "Sumário Executivo"),
        ("QUICK_START_GUIDE.md", "Guia de Início Rápido"),
        ("docs/PHASE7_TESTING_PLAN.md", "Plano de Testes - Fase 7"),
    ]
    
    tags = ["documentacao", "guia", "referencia"]
    
    for file_rel, title in docs:
        file_path = BASE_PATH / file_rel
        print(f"\n📖 {title}")
        stats['total_files'] += 1
        send_file(file_path, title, "general", tags)

def send_lote_2_configs():
    """LOTE 2: Configurações OpenAPI e MCP."""
    print("\n" + "="*70)
    print("⚙️ LOTE 2: CONFIGURAÇÕES")
    print("="*70)
    
    configs = [
        ("darwin/custom_gpt_openapi.json", "OpenAPI Custom GPT (Localhost)"),
        ("darwin/custom_gpt_openapi_mcp_public.json", "OpenAPI Custom GPT (Público)"),
        (".cursor/mcp.json", "Configuração MCP Cursor"),
    ]
    
    tags = ["configuracao", "openapi", "custom-gpt", "mcp"]
    
    for file_rel, title in configs:
        file_path = BASE_PATH / file_rel
        print(f"\n⚙️ {title}")
        stats['total_files'] += 1
        send_file(file_path, title, "general", tags)

def send_lote_3_backend_core():
    """LOTE 3: Backend Core."""
    print("\n" + "="*70)
    print("🔧 LOTE 3: BACKEND CORE")
    print("="*70)
    
    core_files = [
        ("darwin/backend/kec_unified_api/main.py", "Backend Entry Point"),
        ("darwin/backend/kec_unified_api/app/main.py", "FastAPI App Principal (Unificado)"),
        ("darwin/backend/kec_unified_api/app/bootstrap/routers.py", "Bootstrap System - Router Loader"),
    ]
    
    tags = ["codigo", "backend", "core", "bootstrap"]
    
    for file_rel, title in core_files:
        file_path = BASE_PATH / file_rel
        print(f"\n🔧 {title}")
        stats['total_files'] += 1
        send_file(file_path, title, "general", tags)

def send_lote_4_routers():
    """LOTE 4: Routers."""
    print("\n" + "="*70)
    print("🛣️ LOTE 4: ROUTERS")
    print("="*70)
    
    # Core routers
    routers = [
        ("darwin/backend/kec_unified_api/app/routers/memory.py", "Memory Router (MCP)", ["codigo", "router", "memory", "mcp"]),
        ("darwin/backend/kec_unified_api/app/routers/kec_metrics.py", "KEC Metrics Router", ["codigo", "router", "kec"]),
        ("darwin/backend/kec_unified_api/app/routers/validation.py", "Scientific Validation Router", ["codigo", "router", "validacao"]),
    ]
    
    for file_rel, title, tags in routers:
        file_path = BASE_PATH / file_rel
        print(f"\n🛣️ {title}")
        stats['total_files'] += 1
        send_file(file_path, title, "general", tags)
    
    # Plugin routers
    plugins_path = BASE_PATH / "darwin/backend/kec_unified_api/app/plugins"
    if plugins_path.exists():
        for plugin_dir in plugins_path.iterdir():
            if plugin_dir.is_dir() and not plugin_dir.name.startswith('_'):
                router_file = plugin_dir / "routers.py"
                if router_file.exists():
                    title = f"{plugin_dir.name.title()} Plugin Router"
                    tags = ["codigo", "router", "plugin", plugin_dir.name]
                    print(f"\n🛣️ {title}")
                    stats['total_files'] += 1
                    send_file(router_file, title, "general", tags)

def send_lote_5_services():
    """LOTE 5: Services Core."""
    print("\n" + "="*70)
    print("⚡ LOTE 5: SERVICES CORE")
    print("="*70)
    
    services = [
        ("darwin/backend/kec_unified_api/app/services/kec_algorithms_v2.py", "KEC Algorithms 2.0", ["codigo", "service", "kec", "algoritmos"]),
        ("darwin/backend/kec_unified_api/app/services/kec_calculator.py", "KEC Calculator Service", ["codigo", "service", "kec", "calculator"]),
        ("darwin/backend/kec_unified_api/app/services/microct_processor.py", "MicroCT Image Processor", ["codigo", "service", "microct"]),
        ("darwin/backend/kec_unified_api/app/services/kec_integration.py", "KEC Integration Service", ["codigo", "service", "kec", "integracao"]),
        ("darwin/backend/kec_unified_api/app/services/scientific_validation.py", "Scientific Validation Service", ["codigo", "service", "validacao"]),
        ("darwin/backend/kec_unified_api/app/services/semantic_memory_service.py", "Semantic Memory Service", ["codigo", "service", "memory"]),
    ]
    
    for file_rel, title, tags in services:
        file_path = BASE_PATH / file_rel
        print(f"\n⚡ {title}")
        stats['total_files'] += 1
        send_file(file_path, title, "general", tags)

def send_lote_6_plugins():
    """LOTE 6: Plugins (15 plugins)."""
    print("\n" + "="*70)
    print("🔌 LOTE 6: PLUGINS (15)")
    print("="*70)
    
    plugins_path = BASE_PATH / "darwin/backend/kec_unified_api/app/plugins"
    
    if not plugins_path.exists():
        print("  ⚠️ Pasta de plugins não encontrada")
        return
    
    for plugin_dir in sorted(plugins_path.iterdir()):
        if plugin_dir.is_dir() and not plugin_dir.name.startswith('_'):
            print(f"\n🔌 Plugin: {plugin_dir.name.upper()}")
            
            # Mapear para domínio válido
            domain = PLUGIN_TO_DOMAIN.get(plugin_dir.name, 'general')
            
            # Services
            services_dir = plugin_dir / "services"
            if services_dir.exists():
                for service_file in services_dir.glob("*.py"):
                    if not service_file.name.startswith('_'):
                        title = f"{plugin_dir.name.title()} - {service_file.stem.title()}"
                        tags = ["codigo", "plugin", plugin_dir.name, "service"]
                        print(f"  📦 {service_file.name}")
                        stats['total_files'] += 1
                        send_file(service_file, title, domain, tags)
            
            # Models
            models_file = plugin_dir / "models.py"
            if models_file.exists():
                title = f"{plugin_dir.name.title()} - Models"
                tags = ["codigo", "plugin", plugin_dir.name, "models"]
                print(f"  📦 models.py")
                stats['total_files'] += 1
                send_file(models_file, title, domain, tags)

def send_lote_7_testes():
    """LOTE 7: Testes."""
    print("\n" + "="*70)
    print("🧪 LOTE 7: TESTES")
    print("="*70)
    
    # Arquivos de configuração
    test_configs = [
        ("tests/conftest.py", "Pytest - Fixtures Globais", ["testes", "pytest", "fixtures"]),
        ("pytest.ini", "Pytest - Configuração", ["testes", "pytest", "config"]),
        (".coveragerc", "Coverage - Configuração", ["testes", "coverage", "config"]),
        ("tests/requirements-test.txt", "Testes - Dependências", ["testes", "requirements"]),
    ]
    
    for file_rel, title, tags in test_configs:
        file_path = BASE_PATH / file_rel
        print(f"\n🧪 {title}")
        stats['total_files'] += 1
        send_file(file_path, title, "general", tags)
    
    # Testes unitários
    tests_path = BASE_PATH / "tests"
    if tests_path.exists():
        for test_file in tests_path.rglob("test_*.py"):
            # Determinar plugin
            plugin = "general"
            if "biomaterials" in str(test_file):
                plugin = "biomaterials"
            elif "chemistry" in str(test_file):
                plugin = "chemistry"
            elif "pbpk" in str(test_file):
                plugin = "pbpk"
            
            title = f"Teste - {test_file.stem.replace('_', ' ').title()}"
            tags = ["testes", "unit", plugin]
            
            print(f"\n🧪 {test_file.relative_to(BASE_PATH)}")
            stats['total_files'] += 1
            send_file(test_file, title, "general", tags)

def send_lote_8_scripts():
    """LOTE 8: Scripts e Ferramentas."""
    print("\n" + "="*70)
    print("🛠️ LOTE 8: SCRIPTS")
    print("="*70)
    
    scripts = [
        ("darwin/diagnose_full_system.sh", "Script de Diagnóstico Completo", ["scripts", "diagnostico", "bash"]),
        ("darwin/test_mcp_memory_endpoints.py", "Teste de Endpoints MCP", ["scripts", "teste", "mcp"]),
        ("darwin/save_session_to_darwin.py", "Salvar Sessão no DARWIN", ["scripts", "memoria"]),
        ("darwin/backend/start_darwin_backend.sh", "Startup Backend DARWIN", ["scripts", "startup", "bash"]),
    ]
    
    for file_rel, title, tags in scripts:
        file_path = BASE_PATH / file_rel
        if file_path.exists():
            print(f"\n🛠️ {title}")
            stats['total_files'] += 1
            send_file(file_path, title, "general", tags)

def send_lote_9_models():
    """LOTE 9: Models e Schemas."""
    print("\n" + "="*70)
    print("📊 LOTE 9: MODELS E SCHEMAS")
    print("="*70)
    
    models_path = BASE_PATH / "darwin/backend/kec_unified_api/app/models"
    
    if models_path.exists():
        for model_file in models_path.glob("*.py"):
            if not model_file.name.startswith('_'):
                title = f"Models - {model_file.stem.title()}"
                tags = ["codigo", "models", "schemas", "pydantic"]
                print(f"\n📊 {model_file.name}")
                stats['total_files'] += 1
                send_file(model_file, title, "general", tags)

def send_lote_10_frontend():
    """LOTE 10: Frontend (componentes principais)."""
    print("\n" + "="*70)
    print("🎨 LOTE 10: FRONTEND")
    print("="*70)
    
    # Dashboards principais
    dashboards_path = BASE_PATH / "src/app/dashboard"
    if dashboards_path.exists():
        for dashboard_file in dashboards_path.glob("*/page.tsx"):
            plugin_name = dashboard_file.parent.name
            title = f"Dashboard - {plugin_name.title()}"
            tags = ["codigo", "frontend", "dashboard", plugin_name]
            print(f"\n🎨 {dashboard_file.relative_to(BASE_PATH)}")
            stats['total_files'] += 1
            send_file(dashboard_file, title, "general", tags)
    
    # Componentes compartilhados importantes
    components = [
        ("src/components/ui/CommandPaletteDemo.tsx", "Component - Command Palette"),
        ("src/components/3d/KnowledgeGraphDemo.tsx", "Component - Knowledge Graph 3D"),
    ]
    
    for file_rel, title in components:
        file_path = BASE_PATH / file_rel
        if file_path.exists():
            tags = ["codigo", "frontend", "component", "react"]
            print(f"\n🎨 {title}")
            stats['total_files'] += 1
            send_file(file_path, title, "general", tags)

def print_report():
    """Imprime relatório final."""
    duration = stats['end_time'] - stats['start_time'] if stats['end_time'] and stats['start_time'] else 0
    
    print("\n" + "="*70)
    print("📊 RELATÓRIO FINAL")
    print("="*70)
    print(f"\n⏱️  Duração: {duration:.1f}s")
    print(f"📁 Arquivos processados: {stats['total_files']}")
    print(f"📄 Chunks criados: {stats['total_chunks']}")
    print(f"✅ Enviados com sucesso: {stats['success']}")
    print(f"❌ Falhas: {stats['failed']}")
    print(f"⚠️  Pulados: {stats['skipped']}")
    print(f"\n📈 Taxa de sucesso: {(stats['success']/stats['total_chunks']*100) if stats['total_chunks'] > 0 else 0:.1f}%")
    print("\n" + "="*70)

def main():
    """Executa todos os lotes."""
    print("="*70)
    print("🚀 ENVIANDO DARWIN COMPLETO PARA DARWIN GPT")
    print("="*70)
    print(f"Timestamp: {datetime.now().isoformat()}")
    print(f"Backend: {DARWIN_URL}")
    print(f"Chunk size: {CHUNK_SIZE} chars")
    
    stats['start_time'] = time.time()
    
    try:
        send_lote_1_documentacao()
        send_lote_2_configs()
        send_lote_3_backend_core()
        send_lote_4_routers()
        send_lote_5_services()
        send_lote_6_plugins()
        send_lote_7_testes()
        send_lote_8_scripts()
        send_lote_9_models()
        send_lote_10_frontend()
        
    except KeyboardInterrupt:
        print("\n\n⚠️ Interrompido pelo usuário")
    finally:
        stats['end_time'] = time.time()
        print_report()
        
        # Salvar relatório
        save_to_darwin(
            "Relatório de Upload Completo - DARWIN para GPT",
            json.dumps(stats, indent=2),
            "general",
            ["relatorio", "upload", "metricas"]
        )

if __name__ == "__main__":
    main()

