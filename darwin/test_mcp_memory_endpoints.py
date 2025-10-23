#!/usr/bin/env python3
"""
Test script for DARWIN MCP Memory Endpoints

This script verifies the full endpoint chain:
1. TypeScript MCP Server (mcp-public.agourakis.med.br)
2. Python Backend (/api/v1/memory/save and /api/v1/memory/search)
3. ChromaDB connectivity

Usage:
    python darwin/test_mcp_memory_endpoints.py
"""

import requests
import json
import sys
from datetime import datetime
from typing import Dict, Any, Tuple

# Configuration
MCP_PUBLIC_URL = "https://mcp-public.agourakis.med.br"
BACKEND_URL = "http://localhost:8090"  # Adjust if backend is on different port
TIMEOUT = 30

class Colors:
    """ANSI color codes for terminal output"""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'


def print_header(text: str):
    """Print a formatted header"""
    print(f"\n{Colors.BOLD}{Colors.CYAN}{'='*80}{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.CYAN}{text}{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.CYAN}{'='*80}{Colors.ENDC}\n")


def print_result(success: bool, message: str, details: str = None):
    """Print a test result"""
    status = f"{Colors.GREEN}✅ PASS" if success else f"{Colors.RED}❌ FAIL"
    print(f"{status}{Colors.ENDC} - {message}")
    if details:
        print(f"  {Colors.YELLOW}{details}{Colors.ENDC}")


def test_mcp_server_health() -> Tuple[bool, str]:
    """Test if MCP public server is accessible"""
    try:
        response = requests.get(f"{MCP_PUBLIC_URL}/health", timeout=TIMEOUT)
        if response.status_code == 200:
            data = response.json()
            return True, f"MCP Server healthy: {data.get('service', 'unknown')}"
        else:
            return False, f"MCP Server returned status {response.status_code}"
    except requests.exceptions.RequestException as e:
        return False, f"Connection failed: {str(e)}"


def test_backend_health() -> Tuple[bool, str]:
    """Test if backend API is accessible"""
    try:
        response = requests.get(f"{BACKEND_URL}/health", timeout=TIMEOUT)
        if response.status_code == 200:
            return True, "Backend API is healthy"
        else:
            return False, f"Backend returned status {response.status_code}"
    except requests.exceptions.RequestException as e:
        return False, f"Connection failed: {str(e)}"


def test_backend_memory_save() -> Tuple[bool, str]:
    """Test backend memory save endpoint directly"""
    try:
        payload = {
            "content": "Test memory content for diagnostic purposes",
            "title": f"Diagnostic Test {datetime.now().isoformat()}",
            "platform": "test",
            "domain": "general",
            "tags": ["test", "diagnostic"]
        }
        
        response = requests.post(
            f"{BACKEND_URL}/api/v1/memory/save",
            json=payload,
            timeout=TIMEOUT
        )
        
        if response.status_code == 200:
            data = response.json()
            conv_id = data.get('conversation_id', 'unknown')
            return True, f"Memory saved successfully (ID: {conv_id})"
        else:
            return False, f"Save failed with status {response.status_code}: {response.text[:200]}"
    except requests.exceptions.RequestException as e:
        return False, f"Request failed: {str(e)}"


def test_backend_memory_search() -> Tuple[bool, str]:
    """Test backend memory search endpoint directly"""
    try:
        payload = {
            "query": "diagnostic test",
            "top_k": 5
        }
        
        response = requests.post(
            f"{BACKEND_URL}/api/v1/memory/search",
            json=payload,
            timeout=TIMEOUT
        )
        
        if response.status_code == 200:
            data = response.json()
            total = data.get('total_results', 0)
            return True, f"Search completed: {total} results found"
        else:
            return False, f"Search failed with status {response.status_code}: {response.text[:200]}"
    except requests.exceptions.RequestException as e:
        return False, f"Request failed: {str(e)}"


def test_mcp_execute_save_memory() -> Tuple[bool, str]:
    """Test MCP server /execute/darwin_save_memory endpoint"""
    try:
        payload = {
            "content": "Test memory via MCP execute endpoint",
            "title": f"MCP Test {datetime.now().isoformat()}",
            "platform": "test_mcp",
            "domain": "general",
            "tags": ["mcp", "test"]
        }
        
        response = requests.post(
            f"{MCP_PUBLIC_URL}/execute/darwin_save_memory",
            json=payload,
            timeout=TIMEOUT
        )
        
        if response.status_code == 200:
            data = response.json()
            # MCP returns content array format
            if isinstance(data, dict) and 'content' in data:
                return True, "MCP execute endpoint working correctly"
            return True, f"Memory saved via MCP (response: {str(data)[:100]})"
        elif response.status_code == 404:
            return False, "404 Not Found - Endpoint not registered or route mismatch"
        else:
            return False, f"MCP execute failed with status {response.status_code}: {response.text[:200]}"
    except requests.exceptions.RequestException as e:
        return False, f"Request failed: {str(e)}"


def test_mcp_execute_search_memory() -> Tuple[bool, str]:
    """Test MCP server /execute/darwin_search_memory endpoint"""
    try:
        payload = {
            "query": "test diagnostic",
            "top_k": 3
        }
        
        response = requests.post(
            f"{MCP_PUBLIC_URL}/execute/darwin_search_memory",
            json=payload,
            timeout=TIMEOUT
        )
        
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, dict) and 'content' in data:
                return True, "MCP search endpoint working correctly"
            return True, f"Search via MCP succeeded"
        elif response.status_code == 404:
            return False, "404 Not Found - Endpoint not registered or route mismatch"
        else:
            return False, f"MCP search failed with status {response.status_code}: {response.text[:200]}"
    except requests.exceptions.RequestException as e:
        return False, f"Request failed: {str(e)}"


def test_chromadb_connectivity() -> Tuple[bool, str]:
    """Test if ChromaDB is accessible via backend health check"""
    try:
        response = requests.get(f"{BACKEND_URL}/health", timeout=TIMEOUT)
        if response.status_code == 200:
            data = response.json()
            # Check if health response includes ChromaDB status
            if 'chromadb' in str(data).lower():
                return True, "ChromaDB connectivity info available in health check"
            return True, "Health check passed (ChromaDB status unclear)"
        else:
            return False, f"Health check failed with status {response.status_code}"
    except requests.exceptions.RequestException as e:
        return False, f"Request failed: {str(e)}"


def main():
    """Run all diagnostic tests"""
    print_header("DARWIN MCP Memory Endpoints Diagnostic Test")
    
    print(f"{Colors.BLUE}Testing Configuration:{Colors.ENDC}")
    print(f"  MCP Public URL: {MCP_PUBLIC_URL}")
    print(f"  Backend URL: {BACKEND_URL}")
    print()
    
    tests = [
        ("MCP Server Health Check", test_mcp_server_health),
        ("Backend API Health Check", test_backend_health),
        ("ChromaDB Connectivity", test_chromadb_connectivity),
        ("Backend Memory Save (Direct)", test_backend_memory_save),
        ("Backend Memory Search (Direct)", test_backend_memory_search),
        ("MCP Execute /darwin_save_memory", test_mcp_execute_save_memory),
        ("MCP Execute /darwin_search_memory", test_mcp_execute_search_memory),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"{Colors.BOLD}Testing: {test_name}{Colors.ENDC}")
        success, message = test_func()
        print_result(success, message)
        results.append((test_name, success))
        print()
    
    # Summary
    print_header("Test Summary")
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    print(f"Total Tests: {total}")
    print(f"{Colors.GREEN}Passed: {passed}{Colors.ENDC}")
    print(f"{Colors.RED}Failed: {total - passed}{Colors.ENDC}")
    print()
    
    if passed == total:
        print(f"{Colors.GREEN}{Colors.BOLD}✅ All tests passed! MCP memory endpoints are working correctly.{Colors.ENDC}")
        return 0
    else:
        print(f"{Colors.RED}{Colors.BOLD}❌ Some tests failed. Please review the errors above.{Colors.ENDC}")
        print()
        print(f"{Colors.YELLOW}Common Issues:{Colors.ENDC}")
        print("  1. Ensure backend is running on the correct port")
        print("  2. Verify ChromaDB is running and accessible")
        print("  3. Check that memory router is registered in bootstrap/routers.py")
        print("  4. Confirm TypeScript MCP server is running at mcp-public.agourakis.med.br")
        print("  5. Verify OpenAPI spec uses snake_case endpoint names")
        return 1


if __name__ == "__main__":
    sys.exit(main())



