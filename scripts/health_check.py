#!/usr/bin/env python3
"""
Darwin 2025 - Health Check Tool

Verifica status de todos os componentes do Darwin 2025.

Usage:
    python scripts/health_check.py
    python scripts/health_check.py --verbose
    python scripts/health_check.py --json
"""

import sys
import json
from pathlib import Path
from typing import Dict, Any
import argparse

sys.path.insert(0, str(Path(__file__).parent.parent))


def check_python_packages() -> Dict[str, Any]:
    """Check if required Python packages are installed"""
    result = {"status": "unknown", "packages": {}}
    
    required_packages = [
        "fastapi",
        "chromadb",
        "qdrant-client",
        "sentence-transformers",
        "torch",
        "networkx",
        "langgraph",
        "langchain",
        "prometheus-client",
    ]
    
    optional_packages = [
        "cupy",
        "gudhi",
        "GraphRicciCurvature",
    ]
    
    all_ok = True
    
    for pkg in required_packages:
        try:
            __import__(pkg.replace("-", "_"))
            result["packages"][pkg] = "✅ installed"
        except ImportError:
            result["packages"][pkg] = "❌ missing"
            all_ok = False
    
    for pkg in optional_packages:
        try:
            __import__(pkg.replace("-", "_"))
            result["packages"][pkg] = "✅ installed (optional)"
        except ImportError:
            result["packages"][pkg] = "⚠️  not installed (optional)"
    
    result["status"] = "ok" if all_ok else "warning"
    return result


def check_embedding_manager() -> Dict[str, Any]:
    """Check Embedding Manager"""
    result = {"status": "unknown", "details": {}}
    
    try:
        from darwin_core.app.services.embedding_manager import get_embedding_manager
        
        manager = get_embedding_manager()
        
        # Test encoding
        test_emb = manager.encode("health check test")
        
        result["status"] = "ok"
        result["details"] = {
            "initialized": True,
            "model": manager.config.model.value,
            "gpu_available": manager.gpu_available,
            "device": manager.device,
            "embedding_dim": test_emb.shape[0],
        }
    except Exception as e:
        result["status"] = "error"
        result["details"] = {"error": str(e)}
    
    return result


def check_qdrant() -> Dict[str, Any]:
    """Check Qdrant connection"""
    result = {"status": "unknown", "details": {}}
    
    try:
        from darwin_core.app.services.qdrant_hybrid_client import get_qdrant_client
        
        client = get_qdrant_client()
        
        if client.initialize():
            result["status"] = "ok"
            result["details"] = {
                "connected": True,
                "host": client.host,
                "port": client.port,
            }
        else:
            result["status"] = "warning"
            result["details"] = {"connected": False}
    except Exception as e:
        result["status"] = "error"
        result["details"] = {"error": str(e)}
    
    return result


def check_kec3() -> Dict[str, Any]:
    """Check KEC 3.0"""
    result = {"status": "unknown", "details": {}}
    
    try:
        from darwin_plugin_biomaterials.app.services.kec_3_gpu_accelerated import (
            get_kec3_engine
        )
        import networkx as nx
        
        engine = get_kec3_engine()
        
        # Test with small graph
        G = nx.karate_club_graph()
        test_results = engine.compute_all_metrics(G, metrics=[])
        
        result["status"] = "ok"
        result["details"] = {
            "initialized": True,
            "device": engine.device,
            "gpu_available": engine.gpu_available,
            "test_passed": True,
        }
    except Exception as e:
        result["status"] = "error"
        result["details"] = {"error": str(e)}
    
    return result


def check_semantic_memory() -> Dict[str, Any]:
    """Check Semantic Memory"""
    result = {"status": "unknown", "details": {}}
    
    try:
        from darwin_core.app.services.semantic_memory import SemanticMemoryService
        
        service = SemanticMemoryService()
        
        # Try to initialize
        if service.initialize():
            result["status"] = "ok"
            result["details"] = {"initialized": True}
        else:
            result["status"] = "warning"
            result["details"] = {"initialized": False, "reason": "ChromaDB not available"}
    except Exception as e:
        result["status"] = "error"
        result["details"] = {"error": str(e)}
    
    return result


def check_agentic_workflows() -> Dict[str, Any]:
    """Check Agentic Workflows"""
    result = {"status": "unknown", "details": {}}
    
    try:
        from darwin_core.app.agents.agentic_workflow import create_fast_workflow
        import os
        
        has_api_key = bool(os.getenv("OPENAI_API_KEY") or os.getenv("ANTHROPIC_API_KEY"))
        
        # Try to create workflow
        workflow = create_fast_workflow()
        
        result["status"] = "ok" if has_api_key else "warning"
        result["details"] = {
            "workflow_created": True,
            "api_key_set": has_api_key,
            "note": "API key required for actual usage" if not has_api_key else None
        }
    except Exception as e:
        result["status"] = "error"
        result["details"] = {"error": str(e)}
    
    return result


def run_health_check(verbose: bool = False) -> Dict[str, Any]:
    """Run complete health check"""
    print("="*60)
    print("Darwin 2025 - Health Check")
    print("="*60)
    print()
    
    checks = {
        "python_packages": ("Python Packages", check_python_packages),
        "embedding_manager": ("Embedding Manager", check_embedding_manager),
        "qdrant": ("Qdrant Client", check_qdrant),
        "kec3": ("KEC 3.0", check_kec3),
        "semantic_memory": ("Semantic Memory", check_semantic_memory),
        "agentic_workflows": ("Agentic Workflows", check_agentic_workflows),
    }
    
    results = {}
    
    for key, (name, check_func) in checks.items():
        print(f"Checking {name}...")
        result = check_func()
        results[key] = result
        
        status_symbol = {
            "ok": "✅",
            "warning": "⚠️ ",
            "error": "❌",
            "unknown": "❓"
        }.get(result["status"], "❓")
        
        print(f"  {status_symbol} {result['status'].upper()}")
        
        if verbose and result.get("details"):
            for k, v in result["details"].items():
                print(f"      {k}: {v}")
        
        print()
    
    # Summary
    print("="*60)
    print("Summary")
    print("="*60)
    
    ok_count = sum(1 for r in results.values() if r["status"] == "ok")
    warning_count = sum(1 for r in results.values() if r["status"] == "warning")
    error_count = sum(1 for r in results.values() if r["status"] == "error")
    
    print(f"✅ OK:      {ok_count}")
    print(f"⚠️  Warning: {warning_count}")
    print(f"❌ Error:   {error_count}")
    print()
    
    if error_count == 0 and warning_count == 0:
        print("🎉 All systems operational!")
    elif error_count == 0:
        print("⚠️  Some components need attention (warnings)")
    else:
        print("❌ Some components have errors")
    
    print("="*60)
    
    return results


def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="Darwin 2025 Health Check")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    
    args = parser.parse_args()
    
    results = run_health_check(verbose=args.verbose)
    
    if args.json:
        print("\nJSON Output:")
        print(json.dumps(results, indent=2))
    
    # Exit code: 0 if all ok, 1 if warnings, 2 if errors
    error_count = sum(1 for r in results.values() if r["status"] == "error")
    warning_count = sum(1 for r in results.values() if r["status"] == "warning")
    
    if error_count > 0:
        return 2
    elif warning_count > 0:
        return 1
    else:
        return 0


if __name__ == "__main__":
    sys.exit(main())


