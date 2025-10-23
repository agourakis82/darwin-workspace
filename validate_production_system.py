#!/usr/bin/env python3
"""
Production System Validation Script
Comprehensive validation of the PBPK System for production readiness

This script validates:
- All API endpoints functionality
- Database connectivity and integrity
- Performance metrics
- Security configurations
- Plugin system functionality
- ML models availability
- Cache system performance
- WebSocket connectivity
- Frontend-backend integration
"""

import asyncio
import aiohttp
import json
import time
import sys
import os
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime
import sqlite3
import subprocess
import requests
from pathlib import Path

# Add the backend path to sys.path
sys.path.append(os.path.join(os.path.dirname(__file__), 'darwin', 'backend', 'kec_unified_api'))

@dataclass
class ValidationResult:
    """Validation result data structure"""
    test_name: str
    status: str  # PASS, FAIL, WARNING
    message: str
    duration: float
    details: Optional[Dict[str, Any]] = None

class ProductionValidator:
    """Production system validator"""
    
    def __init__(self, base_url: str = "http://localhost:8091", frontend_url: str = "http://localhost:3000"):
        self.base_url = base_url
        self.frontend_url = frontend_url
        self.results: List[ValidationResult] = []
        self.session: Optional[aiohttp.ClientSession] = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    def add_result(self, test_name: str, status: str, message: str, duration: float, details: Dict[str, Any] = None):
        """Add validation result"""
        result = ValidationResult(
            test_name=test_name,
            status=status,
            message=message,
            duration=duration,
            details=details
        )
        self.results.append(result)
        
        # Print result
        status_emoji = {"PASS": "✅", "FAIL": "❌", "WARNING": "⚠️"}
        print(f"{status_emoji.get(status, '❓')} {test_name}: {message} ({duration:.2f}s)")
    
    async def validate_backend_health(self) -> bool:
        """Validate backend health endpoint"""
        start_time = time.time()
        try:
            async with self.session.get(f"{self.base_url}/health") as response:
                if response.status == 200:
                    data = await response.json()
                    if data.get("status") == "healthy":
                        self.add_result(
                            "Backend Health Check",
                            "PASS",
                            "Backend is healthy and operational",
                            time.time() - start_time,
                            {"components": data.get("components", {})}
                        )
                        return True
                    else:
                        self.add_result(
                            "Backend Health Check",
                            "FAIL",
                            f"Backend status: {data.get('status')}",
                            time.time() - start_time
                        )
                        return False
                else:
                    self.add_result(
                        "Backend Health Check",
                        "FAIL",
                        f"HTTP {response.status}",
                        time.time() - start_time
                    )
                    return False
        except Exception as e:
            self.add_result(
                "Backend Health Check",
                "FAIL",
                f"Connection error: {str(e)}",
                time.time() - start_time
            )
            return False
    
    async def validate_api_endpoints(self) -> bool:
        """Validate all API endpoints"""
        endpoints = [
            ("/api/v1/performance/summary", "Performance Summary"),
            ("/api/v1/performance/metrics", "Performance Metrics"),
            ("/api/v1/performance/cache/stats", "Cache Statistics"),
            ("/api/v1/performance/database/stats", "Database Statistics"),
            ("/api/v1/plugins", "Plugin System"),
            ("/api/v1/statistics/health", "Statistics Module"),
        ]
        
        all_passed = True
        for endpoint, name in endpoints:
            start_time = time.time()
            try:
                async with self.session.get(f"{self.base_url}{endpoint}") as response:
                    if response.status == 200:
                        self.add_result(
                            f"API Endpoint: {name}",
                            "PASS",
                            f"Endpoint accessible",
                            time.time() - start_time
                        )
                    else:
                        self.add_result(
                            f"API Endpoint: {name}",
                            "WARNING" if response.status == 404 else "FAIL",
                            f"HTTP {response.status}",
                            time.time() - start_time
                        )
                        if response.status != 404:
                            all_passed = False
            except Exception as e:
                self.add_result(
                    f"API Endpoint: {name}",
                    "FAIL",
                    f"Error: {str(e)}",
                    time.time() - start_time
                )
                all_passed = False
        
        return all_passed
    
    async def validate_plugin_system(self) -> bool:
        """Validate plugin system functionality"""
        start_time = time.time()
        try:
            async with self.session.get(f"{self.base_url}/api/v1/plugins") as response:
                if response.status == 200:
                    data = await response.json()
                    plugins = data.get("plugins", [])
                    total_plugins = data.get("total", 0)
                    
                    if total_plugins > 0:
                        self.add_result(
                            "Plugin System",
                            "PASS",
                            f"{total_plugins} plugins loaded successfully",
                            time.time() - start_time,
                            {"plugins": [p.get("name", "unknown") for p in plugins]}
                        )
                        return True
                    else:
                        self.add_result(
                            "Plugin System",
                            "WARNING",
                            "No plugins loaded",
                            time.time() - start_time
                        )
                        return False
                else:
                    self.add_result(
                        "Plugin System",
                        "FAIL",
                        f"HTTP {response.status}",
                        time.time() - start_time
                    )
                    return False
        except Exception as e:
            self.add_result(
                "Plugin System",
                "FAIL",
                f"Error: {str(e)}",
                time.time() - start_time
            )
            return False
    
    async def validate_pbpk_functionality(self) -> bool:
        """Validate PBPK simulation functionality"""
        start_time = time.time()
        try:
            # Test PBPK simulation endpoint
            simulation_data = {
                "drug": {
                    "name": "Test Drug",
                    "molecular_weight": 300.0,
                    "logp": 2.5,
                    "fu_plasma": 0.1,
                    "clearance_hepatic": 0.5,
                    "clearance_renal": 0.2
                },
                "dose": 100.0,
                "route": "iv",
                "duration": 0.0,
                "simulation_time": 24.0
            }
            
            async with self.session.post(
                f"{self.base_url}/api/v1/pbpk/simulate",
                json=simulation_data
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    if "simulation_id" in data and "results" in data:
                        self.add_result(
                            "PBPK Simulation",
                            "PASS",
                            "PBPK simulation working correctly",
                            time.time() - start_time,
                            {"simulation_id": data.get("simulation_id")}
                        )
                        return True
                    else:
                        self.add_result(
                            "PBPK Simulation",
                            "FAIL",
                            "Invalid simulation response format",
                            time.time() - start_time
                        )
                        return False
                else:
                    self.add_result(
                        "PBPK Simulation",
                        "FAIL",
                        f"HTTP {response.status}",
                        time.time() - start_time
                    )
                    return False
        except Exception as e:
            self.add_result(
                "PBPK Simulation",
                "FAIL",
                f"Error: {str(e)}",
                time.time() - start_time
            )
            return False
    
    async def validate_ddi_functionality(self) -> bool:
        """Validate DDI prediction functionality"""
        start_time = time.time()
        try:
            ddi_data = {
                "drug1": "Warfarin",
                "drug2": "Aspirin",
                "include_transporters": True,
                "include_pharmacodynamic": False
            }
            
            async with self.session.post(
                f"{self.base_url}/api/v1/plugins/chemistry/ddi/predict",
                json=ddi_data
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    if "drug_pair" in data and "interactions" in data:
                        self.add_result(
                            "DDI Prediction",
                            "PASS",
                            "DDI prediction working correctly",
                            time.time() - start_time,
                            {"drug_pair": data.get("drug_pair")}
                        )
                        return True
                    else:
                        self.add_result(
                            "DDI Prediction",
                            "FAIL",
                            "Invalid DDI response format",
                            time.time() - start_time
                        )
                        return False
                else:
                    self.add_result(
                        "DDI Prediction",
                        "FAIL",
                        f"HTTP {response.status}",
                        time.time() - start_time
                    )
                    return False
        except Exception as e:
            self.add_result(
                "DDI Prediction",
                "FAIL",
                f"Error: {str(e)}",
                time.time() - start_time
            )
            return False
    
    async def validate_ml_models(self) -> bool:
        """Validate ML models functionality"""
        start_time = time.time()
        try:
            ml_data = {
                "smiles": "CCO",
                "model_types": ["gnn", "transformer"],
                "include_uncertainty": True
            }
            
            async with self.session.post(
                f"{self.base_url}/api/v1/plugins/chemistry/ml/predict",
                json=ml_data
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    if "predictions" in data and "model_types_used" in data:
                        self.add_result(
                            "ML Models",
                            "PASS",
                            "ML models working correctly",
                            time.time() - start_time,
                            {"model_types": data.get("model_types_used")}
                        )
                        return True
                    else:
                        self.add_result(
                            "ML Models",
                            "FAIL",
                            "Invalid ML response format",
                            time.time() - start_time
                        )
                        return False
                else:
                    self.add_result(
                        "ML Models",
                        "FAIL",
                        f"HTTP {response.status}",
                        time.time() - start_time
                    )
                    return False
        except Exception as e:
            self.add_result(
                "ML Models",
                "FAIL",
                f"Error: {str(e)}",
                time.time() - start_time
            )
            return False
    
    async def validate_websocket_connectivity(self) -> bool:
        """Validate WebSocket connectivity"""
        start_time = time.time()
        try:
            import websockets
            
            ws_url = self.base_url.replace("http", "ws") + "/ws/dashboard"
            async with websockets.connect(ws_url, timeout=10) as websocket:
                # Send a test message
                await websocket.send(json.dumps({"type": "test", "data": "validation"}))
                
                # Wait for response
                response = await asyncio.wait_for(websocket.recv(), timeout=5)
                data = json.loads(response)
                
                self.add_result(
                    "WebSocket Connectivity",
                    "PASS",
                    "WebSocket connection successful",
                    time.time() - start_time,
                    {"response_type": data.get("type")}
                )
                return True
        except ImportError:
            self.add_result(
                "WebSocket Connectivity",
                "WARNING",
                "websockets library not available for testing",
                time.time() - start_time
            )
            return True
        except Exception as e:
            self.add_result(
                "WebSocket Connectivity",
                "FAIL",
                f"WebSocket error: {str(e)}",
                time.time() - start_time
            )
            return False
    
    async def validate_frontend_connectivity(self) -> bool:
        """Validate frontend connectivity"""
        start_time = time.time()
        try:
            async with self.session.get(self.frontend_url) as response:
                if response.status == 200:
                    content = await response.text()
                    if "PBPK System" in content or "Next.js" in content:
                        self.add_result(
                            "Frontend Connectivity",
                            "PASS",
                            "Frontend accessible and serving content",
                            time.time() - start_time
                        )
                        return True
                    else:
                        self.add_result(
                            "Frontend Connectivity",
                            "WARNING",
                            "Frontend accessible but content unclear",
                            time.time() - start_time
                        )
                        return True
                else:
                    self.add_result(
                        "Frontend Connectivity",
                        "FAIL",
                        f"HTTP {response.status}",
                        time.time() - start_time
                    )
                    return False
        except Exception as e:
            self.add_result(
                "Frontend Connectivity",
                "FAIL",
                f"Error: {str(e)}",
                time.time() - start_time
            )
            return False
    
    def validate_database_integrity(self) -> bool:
        """Validate database integrity"""
        start_time = time.time()
        try:
            db_path = "darwin/backend/kec_unified_api/data/pbpk.db"
            if not os.path.exists(db_path):
                self.add_result(
                    "Database Integrity",
                    "FAIL",
                    "Database file not found",
                    time.time() - start_time
                )
                return False
            
            # Connect to database
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Check if tables exist
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = [row[0] for row in cursor.fetchall()]
            
            expected_tables = ["compounds", "pk_parameters", "toxicity_data", "quantum_parameters"]
            missing_tables = [table for table in expected_tables if table not in tables]
            
            if missing_tables:
                self.add_result(
                    "Database Integrity",
                    "WARNING",
                    f"Missing tables: {missing_tables}",
                    time.time() - start_time,
                    {"existing_tables": tables}
                )
            else:
                self.add_result(
                    "Database Integrity",
                    "PASS",
                    "All expected tables present",
                    time.time() - start_time,
                    {"tables": tables}
                )
            
            # Check database integrity
            cursor.execute("PRAGMA integrity_check;")
            integrity_result = cursor.fetchone()[0]
            
            if integrity_result == "ok":
                self.add_result(
                    "Database Integrity Check",
                    "PASS",
                    "Database integrity verified",
                    time.time() - start_time
                )
            else:
                self.add_result(
                    "Database Integrity Check",
                    "FAIL",
                    f"Database integrity issues: {integrity_result}",
                    time.time() - start_time
                )
            
            conn.close()
            return len(missing_tables) == 0
            
        except Exception as e:
            self.add_result(
                "Database Integrity",
                "FAIL",
                f"Database error: {str(e)}",
                time.time() - start_time
            )
            return False
    
    def validate_file_structure(self) -> bool:
        """Validate file structure and dependencies"""
        start_time = time.time()
        try:
            required_files = [
                "darwin/backend/kec_unified_api/app/main.py",
                "darwin/backend/kec_unified_api/requirements.txt",
                "darwin/frontend/ui/package.json",
                "darwin/frontend/ui/next.config.mjs",
                "docker-compose.yml",
                "README.md",
                "docs/API_DOCUMENTATION.md",
                "docs/USER_GUIDE.md",
                "docs/TECHNICAL_DOCUMENTATION.md",
                "DEPLOYMENT_GUIDE.md"
            ]
            
            missing_files = []
            for file_path in required_files:
                if not os.path.exists(file_path):
                    missing_files.append(file_path)
            
            if missing_files:
                self.add_result(
                    "File Structure",
                    "FAIL",
                    f"Missing files: {missing_files}",
                    time.time() - start_time
                )
                return False
            else:
                self.add_result(
                    "File Structure",
                    "PASS",
                    "All required files present",
                    time.time() - start_time,
                    {"total_files": len(required_files)}
                )
                return True
                
        except Exception as e:
            self.add_result(
                "File Structure",
                "FAIL",
                f"Error: {str(e)}",
                time.time() - start_time
            )
            return False
    
    def validate_dependencies(self) -> bool:
        """Validate Python dependencies"""
        start_time = time.time()
        try:
            requirements_file = "darwin/backend/kec_unified_api/requirements.txt"
            if not os.path.exists(requirements_file):
                self.add_result(
                    "Dependencies",
                    "FAIL",
                    "Requirements file not found",
                    time.time() - start_time
                )
                return False
            
            with open(requirements_file, 'r') as f:
                requirements = f.read().strip().split('\n')
            
            missing_packages = []
            for requirement in requirements:
                if requirement.strip() and not requirement.startswith('#'):
                    package_name = requirement.split('==')[0].split('>=')[0].split('<=')[0]
                    try:
                        __import__(package_name.replace('-', '_'))
                    except ImportError:
                        missing_packages.append(package_name)
            
            if missing_packages:
                self.add_result(
                    "Dependencies",
                    "WARNING",
                    f"Missing packages: {missing_packages}",
                    time.time() - start_time
                )
                return False
            else:
                self.add_result(
                    "Dependencies",
                    "PASS",
                    "All Python dependencies available",
                    time.time() - start_time,
                    {"total_packages": len(requirements)}
                )
                return True
                
        except Exception as e:
            self.add_result(
                "Dependencies",
                "FAIL",
                f"Error: {str(e)}",
                time.time() - start_time
            )
            return False
    
    async def validate_performance_metrics(self) -> bool:
        """Validate performance monitoring"""
        start_time = time.time()
        try:
            async with self.session.get(f"{self.base_url}/api/v1/performance/summary") as response:
                if response.status == 200:
                    data = await response.json()
                    
                    # Check if monitoring is active
                    monitoring_active = data.get("monitoring_active", False)
                    if monitoring_active:
                        self.add_result(
                            "Performance Monitoring",
                            "PASS",
                            "Performance monitoring active and functional",
                            time.time() - start_time,
                            {"summary": data.get("summary", {})}
                        )
                        return True
                    else:
                        self.add_result(
                            "Performance Monitoring",
                            "WARNING",
                            "Performance monitoring not active",
                            time.time() - start_time
                        )
                        return False
                else:
                    self.add_result(
                        "Performance Monitoring",
                        "FAIL",
                        f"HTTP {response.status}",
                        time.time() - start_time
                    )
                    return False
        except Exception as e:
            self.add_result(
                "Performance Monitoring",
                "FAIL",
                f"Error: {str(e)}",
                time.time() - start_time
            )
            return False
    
    async def run_all_validations(self) -> Dict[str, Any]:
        """Run all validation tests"""
        print("🚀 Starting Production System Validation")
        print("=" * 60)
        
        validation_start = time.time()
        
        # Run all validations
        validations = [
            ("Backend Health", self.validate_backend_health()),
            ("API Endpoints", self.validate_api_endpoints()),
            ("Plugin System", self.validate_plugin_system()),
            ("PBPK Functionality", self.validate_pbpk_functionality()),
            ("DDI Functionality", self.validate_ddi_functionality()),
            ("ML Models", self.validate_ml_models()),
            ("WebSocket Connectivity", self.validate_websocket_connectivity()),
            ("Frontend Connectivity", self.validate_frontend_connectivity()),
            ("Database Integrity", self.validate_database_integrity()),
            ("File Structure", self.validate_file_structure()),
            ("Dependencies", self.validate_dependencies()),
            ("Performance Monitoring", self.validate_performance_metrics()),
        ]
        
        # Run validations
        results = {}
        for name, coro in validations:
            if asyncio.iscoroutine(coro):
                results[name] = await coro
            else:
                results[name] = coro
        
        # Calculate summary
        total_tests = len(self.results)
        passed_tests = len([r for r in self.results if r.status == "PASS"])
        failed_tests = len([r for r in self.results if r.status == "FAIL"])
        warning_tests = len([r for r in self.results if r.status == "WARNING"])
        
        total_duration = time.time() - validation_start
        
        print("\n" + "=" * 60)
        print("📊 VALIDATION SUMMARY")
        print("=" * 60)
        print(f"Total Tests: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"⚠️  Warnings: {warning_tests}")
        print(f"⏱️  Total Duration: {total_duration:.2f}s")
        
        # Overall status
        if failed_tests == 0:
            if warning_tests == 0:
                overall_status = "PRODUCTION READY ✅"
                status_color = "\033[92m"  # Green
            else:
                overall_status = "PRODUCTION READY WITH WARNINGS ⚠️"
                status_color = "\033[93m"  # Yellow
        else:
            overall_status = "NOT PRODUCTION READY ❌"
            status_color = "\033[91m"  # Red
        
        print(f"\n{status_color}{overall_status}\033[0m")
        
        # Detailed results
        print("\n📋 DETAILED RESULTS")
        print("-" * 60)
        for result in self.results:
            status_emoji = {"PASS": "✅", "FAIL": "❌", "WARNING": "⚠️"}
            emoji = status_emoji.get(result.status, "❓")
            print(f"{emoji} {result.test_name}")
            print(f"   Status: {result.status}")
            print(f"   Message: {result.message}")
            print(f"   Duration: {result.duration:.2f}s")
            if result.details:
                print(f"   Details: {json.dumps(result.details, indent=6)}")
            print()
        
        return {
            "overall_status": overall_status,
            "total_tests": total_tests,
            "passed_tests": passed_tests,
            "failed_tests": failed_tests,
            "warning_tests": warning_tests,
            "total_duration": total_duration,
            "results": [
                {
                    "test_name": r.test_name,
                    "status": r.status,
                    "message": r.message,
                    "duration": r.duration,
                    "details": r.details
                }
                for r in self.results
            ]
        }

async def main():
    """Main validation function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Validate PBPK System for production")
    parser.add_argument("--backend-url", default="http://localhost:8091", help="Backend URL")
    parser.add_argument("--frontend-url", default="http://localhost:3000", help="Frontend URL")
    parser.add_argument("--output", help="Output file for results")
    
    args = parser.parse_args()
    
    async with ProductionValidator(args.backend_url, args.frontend_url) as validator:
        results = await validator.run_all_validations()
        
        if args.output:
            with open(args.output, 'w') as f:
                json.dump(results, f, indent=2, default=str)
            print(f"\n📄 Results saved to {args.output}")
        
        # Exit with appropriate code
        if results["failed_tests"] > 0:
            sys.exit(1)
        elif results["warning_tests"] > 0:
            sys.exit(2)
        else:
            sys.exit(0)

if __name__ == "__main__":
    asyncio.run(main())
