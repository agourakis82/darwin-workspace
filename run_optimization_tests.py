#!/usr/bin/env python3
"""
Script para executar todos os testes de otimização de geometrias
Inclui testes unitários, integração e validação com dados reais
"""

import asyncio
import sys
import os
import subprocess
import time
from pathlib import Path
from typing import List, Dict, Any
import json

# Adicionar o diretório do projeto ao path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

def run_command(command: List[str], cwd: str = None) -> Dict[str, Any]:
    """Executa comando e retorna resultado"""
    try:
        result = subprocess.run(
            command,
            cwd=cwd or project_root,
            capture_output=True,
            text=True,
            timeout=300  # 5 minutos timeout
        )
        
        return {
            "success": result.returncode == 0,
            "returncode": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "command": " ".join(command)
        }
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "returncode": -1,
            "stdout": "",
            "stderr": "Command timed out after 300 seconds",
            "command": " ".join(command)
        }
    except Exception as e:
        return {
            "success": False,
            "returncode": -1,
            "stdout": "",
            "stderr": str(e),
            "command": " ".join(command)
        }

def check_dependencies() -> Dict[str, bool]:
    """Verifica dependências necessárias"""
    dependencies = {
        "python": False,
        "pytest": False,
        "numpy": False,
        "pandas": False,
        "requests": False
    }
    
    # Verificar Python
    python_result = run_command(["python", "--version"])
    dependencies["python"] = python_result["success"]
    
    # Verificar pytest
    pytest_result = run_command(["python", "-m", "pytest", "--version"])
    dependencies["pytest"] = pytest_result["success"]
    
    # Verificar numpy
    try:
        import numpy
        dependencies["numpy"] = True
    except ImportError:
        dependencies["numpy"] = False
    
    # Verificar pandas
    try:
        import pandas
        dependencies["pandas"] = True
    except ImportError:
        dependencies["pandas"] = False
    
    # Verificar requests
    try:
        import requests
        dependencies["requests"] = True
    except ImportError:
        dependencies["requests"] = False
    
    return dependencies

def install_dependencies():
    """Instala dependências necessárias"""
    print("Instalando dependências...")
    
    dependencies_to_install = [
        "pytest",
        "numpy",
        "pandas",
        "requests",
        "pytest-asyncio",
        "pytest-mock"
    ]
    
    for dep in dependencies_to_install:
        print(f"Instalando {dep}...")
        result = run_command(["pip", "install", dep])
        if result["success"]:
            print(f"✓ {dep} instalado com sucesso")
        else:
            print(f"✗ Erro ao instalar {dep}: {result['stderr']}")

def run_unit_tests() -> Dict[str, Any]:
    """Executa testes unitários"""
    print("\n" + "="*60)
    print("EXECUTANDO TESTES UNITÁRIOS")
    print("="*60)
    
    test_files = [
        "tests/test_geometry_optimization.py::TestGeometryOptimizer",
        "tests/test_geometry_optimization.py::TestScaffoldGenerator",
        "tests/test_geometry_optimization.py::TestMeshModifier",
        "tests/test_geometry_optimization.py::TestKECOptimizationPipeline",
        "tests/test_geometry_optimization.py::TestMicroCTKECIntegrator",
        "tests/test_geometry_optimization.py::TestBatchProcessor",
        "tests/test_geometry_optimization.py::TestResultsExporter"
    ]
    
    results = {}
    
    for test_file in test_files:
        print(f"\nExecutando {test_file}...")
        result = run_command([
            "python", "-m", "pytest", 
            test_file,
            "-v",
            "--tb=short",
            "--durations=10"
        ])
        
        results[test_file] = result
        
        if result["success"]:
            print(f"✓ {test_file} - SUCESSO")
        else:
            print(f"✗ {test_file} - FALHOU")
            print(f"  Erro: {result['stderr']}")
    
    return results

def run_integration_tests() -> Dict[str, Any]:
    """Executa testes de integração"""
    print("\n" + "="*60)
    print("EXECUTANDO TESTES DE INTEGRAÇÃO")
    print("="*60)
    
    test_files = [
        "tests/test_geometry_optimization.py::TestPerformance"
    ]
    
    results = {}
    
    for test_file in test_files:
        print(f"\nExecutando {test_file}...")
        result = run_command([
            "python", "-m", "pytest", 
            test_file,
            "-v",
            "--tb=short",
            "--durations=10"
        ])
        
        results[test_file] = result
        
        if result["success"]:
            print(f"✓ {test_file} - SUCESSO")
        else:
            print(f"✗ {test_file} - FALHOU")
            print(f"  Erro: {result['stderr']}")
    
    return results

def run_validation_tests() -> Dict[str, Any]:
    """Executa testes de validação com dados reais"""
    print("\n" + "="*60)
    print("EXECUTANDO TESTES DE VALIDAÇÃO COM DADOS REAIS")
    print("="*60)
    
    test_files = [
        "tests/test_real_data_validation.py::TestRealDataValidation",
        "tests/test_real_data_validation.py::TestMicroCTRealData",
        "tests/test_real_data_validation.py::TestStatisticalValidation"
    ]
    
    results = {}
    
    for test_file in test_files:
        print(f"\nExecutando {test_file}...")
        result = run_command([
            "python", "-m", "pytest", 
            test_file,
            "-v",
            "--tb=short",
            "--durations=10"
        ])
        
        results[test_file] = result
        
        if result["success"]:
            print(f"✓ {test_file} - SUCESSO")
        else:
            print(f"✗ {test_file} - FALHOU")
            print(f"  Erro: {result['stderr']}")
    
    return results

def run_all_tests() -> Dict[str, Any]:
    """Executa todos os testes"""
    print("\n" + "="*60)
    print("EXECUTANDO TODOS OS TESTES")
    print("="*60)
    
    result = run_command([
        "python", "-m", "pytest", 
        "tests/test_geometry_optimization.py",
        "tests/test_real_data_validation.py",
        "-v",
        "--tb=short",
        "--durations=10",
        "--html=test_report.html",
        "--self-contained-html"
    ])
    
    return result

def generate_test_report(unit_results: Dict, integration_results: Dict, validation_results: Dict, all_results: Dict):
    """Gera relatório de testes"""
    print("\n" + "="*60)
    print("RELATÓRIO DE TESTES")
    print("="*60)
    
    total_tests = 0
    passed_tests = 0
    failed_tests = 0
    
    # Contar resultados dos testes unitários
    for test_name, result in unit_results.items():
        total_tests += 1
        if result["success"]:
            passed_tests += 1
        else:
            failed_tests += 1
    
    # Contar resultados dos testes de integração
    for test_name, result in integration_results.items():
        total_tests += 1
        if result["success"]:
            passed_tests += 1
        else:
            failed_tests += 1
    
    # Contar resultados dos testes de validação
    for test_name, result in validation_results.items():
        total_tests += 1
        if result["success"]:
            passed_tests += 1
        else:
            failed_tests += 1
    
    # Estatísticas gerais
    print(f"Total de testes: {total_tests}")
    print(f"Testes aprovados: {passed_tests}")
    print(f"Testes falharam: {failed_tests}")
    print(f"Taxa de sucesso: {(passed_tests/total_tests)*100:.1f}%" if total_tests > 0 else "N/A")
    
    # Detalhes dos testes que falharam
    if failed_tests > 0:
        print("\nTESTES QUE FALHARAM:")
        print("-" * 40)
        
        for test_name, result in unit_results.items():
            if not result["success"]:
                print(f"✗ {test_name}")
                print(f"  Erro: {result['stderr'][:200]}...")
        
        for test_name, result in integration_results.items():
            if not result["success"]:
                print(f"✗ {test_name}")
                print(f"  Erro: {result['stderr'][:200]}...")
        
        for test_name, result in validation_results.items():
            if not result["success"]:
                print(f"✗ {test_name}")
                print(f"  Erro: {result['stderr'][:200]}...")
    
    # Salvar relatório em JSON
    report = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "total_tests": total_tests,
        "passed_tests": passed_tests,
        "failed_tests": failed_tests,
        "success_rate": (passed_tests/total_tests)*100 if total_tests > 0 else 0,
        "unit_tests": unit_results,
        "integration_tests": integration_results,
        "validation_tests": validation_results,
        "all_tests": all_results
    }
    
    with open("test_report.json", "w") as f:
        json.dump(report, f, indent=2, default=str)
    
    print(f"\nRelatório salvo em: test_report.json")
    print(f"Relatório HTML salvo em: test_report.html")

def main():
    """Função principal"""
    print("SISTEMA DE TESTES - OTIMIZAÇÃO DE GEOMETRIAS")
    print("=" * 60)
    
    # Verificar dependências
    print("Verificando dependências...")
    dependencies = check_dependencies()
    
    missing_deps = [dep for dep, available in dependencies.items() if not available]
    if missing_deps:
        print(f"Dependências faltando: {', '.join(missing_deps)}")
        install_dependencies()
    else:
        print("✓ Todas as dependências estão disponíveis")
    
    # Executar testes
    start_time = time.time()
    
    # Testes unitários
    unit_results = run_unit_tests()
    
    # Testes de integração
    integration_results = run_integration_tests()
    
    # Testes de validação
    validation_results = run_validation_tests()
    
    # Todos os testes
    all_results = run_all_tests()
    
    end_time = time.time()
    execution_time = end_time - start_time
    
    # Gerar relatório
    generate_test_report(unit_results, integration_results, validation_results, all_results)
    
    print(f"\nTempo total de execução: {execution_time:.2f} segundos")
    
    # Determinar status final
    total_failed = sum(1 for result in unit_results.values() if not result["success"]) + \
                   sum(1 for result in integration_results.values() if not result["success"]) + \
                   sum(1 for result in validation_results.values() if not result["success"])
    
    if total_failed == 0:
        print("\n🎉 TODOS OS TESTES PASSARAM!")
        return 0
    else:
        print(f"\n❌ {total_failed} TESTES FALHARAM")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
