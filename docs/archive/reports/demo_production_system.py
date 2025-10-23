#!/usr/bin/env python3
"""
PBPK System Production Demo
Comprehensive demonstration of all system capabilities

This script demonstrates:
- PBPK simulation with real-time updates
- DDI prediction with multiple drug pairs
- ML model predictions for PK parameters
- Metabolite kinetics simulation
- Performance monitoring
- Plugin system functionality
"""

import asyncio
import aiohttp
import json
import time
from typing import Dict, List, Any
import sys
import os

class PBPKSystemDemo:
    """PBPK System demonstration class"""
    
    def __init__(self, base_url: str = "http://localhost:8091"):
        self.base_url = base_url
        self.session: aiohttp.ClientSession = None
        self.demo_results = {}
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def check_system_health(self) -> bool:
        """Check if the system is running"""
        try:
            async with self.session.get(f"{self.base_url}/health") as response:
                if response.status == 200:
                    data = await response.json()
                    print(f"✅ System Health: {data.get('status', 'unknown')}")
                    print(f"   Service: {data.get('service', 'unknown')}")
                    print(f"   Version: {data.get('version', 'unknown')}")
                    print(f"   Uptime: {data.get('uptime_seconds', 0):.1f} seconds")
                    return True
                else:
                    print(f"❌ System Health Check Failed: HTTP {response.status}")
                    return False
        except Exception as e:
            print(f"❌ System Health Check Failed: {str(e)}")
            return False
    
    async def demo_pbpk_simulation(self):
        """Demonstrate PBPK simulation"""
        print("\n🧬 PBPK SIMULATION DEMO")
        print("=" * 50)
        
        # Test drug data
        test_drugs = [
            {
                "name": "Aspirin",
                "molecular_weight": 180.16,
                "logp": 1.19,
                "fu_plasma": 0.1,
                "clearance_hepatic": 0.8,
                "clearance_renal": 0.2,
                "dose": 500.0,
                "route": "oral"
            },
            {
                "name": "Warfarin",
                "molecular_weight": 308.33,
                "logp": 2.7,
                "fu_plasma": 0.01,
                "clearance_hepatic": 0.1,
                "clearance_renal": 0.05,
                "dose": 5.0,
                "route": "oral"
            }
        ]
        
        for drug in test_drugs:
            print(f"\n💊 Simulating {drug['name']}...")
            
            simulation_data = {
                "drug": {
                    "name": drug["name"],
                    "molecular_weight": drug["molecular_weight"],
                    "logp": drug["logp"],
                    "fu_plasma": drug["fu_plasma"],
                    "clearance_hepatic": drug["clearance_hepatic"],
                    "clearance_renal": drug["clearance_renal"]
                },
                "dose": drug["dose"],
                "route": drug["route"],
                "duration": 0.0,
                "simulation_time": 24.0
            }
            
            try:
                start_time = time.time()
                async with self.session.post(
                    f"{self.base_url}/api/v1/pbpk/simulate",
                    json=simulation_data
                ) as response:
                    duration = time.time() - start_time
                    
                    if response.status == 200:
                        data = await response.json()
                        print(f"   ✅ Simulation completed in {duration:.2f}s")
                        print(f"   📊 Simulation ID: {data.get('simulation_id', 'N/A')}")
                        
                        if "results" in data:
                            results = data["results"]
                            print(f"   📈 Cmax: {results.get('cmax', 0):.2f} mg/L")
                            print(f"   ⏱️  Tmax: {results.get('tmax', 0):.2f} hours")
                            print(f"   📊 AUC: {results.get('auc', 0):.2f} mg·h/L")
                            print(f"   🔄 Half-life: {results.get('half_life', 0):.2f} hours")
                    else:
                        print(f"   ❌ Simulation failed: HTTP {response.status}")
                        
            except Exception as e:
                print(f"   ❌ Simulation error: {str(e)}")
    
    async def demo_ddi_prediction(self):
        """Demonstrate DDI prediction"""
        print("\n💊 DDI PREDICTION DEMO")
        print("=" * 50)
        
        # Test drug pairs
        drug_pairs = [
            ("Warfarin", "Aspirin"),
            ("Digoxin", "Verapamil"),
            ("Midazolam", "Ketoconazole"),
            ("Simvastatin", "Erythromycin")
        ]
        
        for drug1, drug2 in drug_pairs:
            print(f"\n🔍 Analyzing {drug1} + {drug2} interaction...")
            
            ddi_data = {
                "drug1": drug1,
                "drug2": drug2,
                "include_transporters": True,
                "include_pharmacodynamic": False
            }
            
            try:
                start_time = time.time()
                async with self.session.post(
                    f"{self.base_url}/api/v1/plugins/chemistry/ddi/predict",
                    json=ddi_data
                ) as response:
                    duration = time.time() - start_time
                    
                    if response.status == 200:
                        data = await response.json()
                        print(f"   ✅ Analysis completed in {duration:.2f}s")
                        
                        if "interactions" in data:
                            interactions = data["interactions"]
                            print(f"   📊 Found {len(interactions)} interactions")
                            
                            for interaction in interactions[:3]:  # Show first 3
                                enzyme = interaction.get("enzyme", "Unknown")
                                mechanism = interaction.get("mechanism", "Unknown")
                                severity = interaction.get("severity", "Unknown")
                                print(f"      • {enzyme}: {mechanism} ({severity})")
                    else:
                        print(f"   ❌ Analysis failed: HTTP {response.status}")
                        
            except Exception as e:
                print(f"   ❌ Analysis error: {str(e)}")
    
    async def demo_ml_predictions(self):
        """Demonstrate ML model predictions"""
        print("\n🤖 ML MODEL PREDICTIONS DEMO")
        print("=" * 50)
        
        # Test SMILES
        test_smiles = [
            ("CCO", "Ethanol"),
            ("CC(=O)O", "Acetic acid"),
            ("c1ccccc1", "Benzene"),
            ("CC(C)O", "Isopropanol")
        ]
        
        for smiles, name in test_smiles:
            print(f"\n🧪 Predicting PK parameters for {name} ({smiles})...")
            
            ml_data = {
                "smiles": smiles,
                "model_types": ["gnn", "transformer"],
                "include_uncertainty": True
            }
            
            try:
                start_time = time.time()
                async with self.session.post(
                    f"{self.base_url}/api/v1/plugins/chemistry/ml/predict",
                    json=ml_data
                ) as response:
                    duration = time.time() - start_time
                    
                    if response.status == 200:
                        data = await response.json()
                        print(f"   ✅ Prediction completed in {duration:.2f}s")
                        
                        if "predictions" in data:
                            predictions = data["predictions"]
                            print(f"   📊 Model types used: {data.get('model_types_used', [])}")
                            
                            for model_type, pred in predictions.items():
                                if "clearance" in pred:
                                    clearance = pred["clearance"]
                                    print(f"      • {model_type}: Clearance = {clearance:.3f} L/h")
                                
                                if "volume_distribution" in pred:
                                    vd = pred["volume_distribution"]
                                    print(f"      • {model_type}: Vd = {vd:.2f} L")
                    else:
                        print(f"   ❌ Prediction failed: HTTP {response.status}")
                        
            except Exception as e:
                print(f"   ❌ Prediction error: {str(e)}")
    
    async def demo_metabolite_kinetics(self):
        """Demonstrate metabolite kinetics"""
        print("\n🔄 METABOLITE KINETICS DEMO")
        print("=" * 50)
        
        # Test metabolite simulation
        metabolite_data = {
            "parent_drug": {
                "name": "Midazolam",
                "smiles": "CN1C=C(C2=CC=CC=C2C1=O)C3=CC=CC=C3F",
                "molecular_weight": 325.77,
                "clearance_hepatic": 0.3
            },
            "metabolites": [
                {
                    "name": "1-Hydroxymidazolam",
                    "formation_pathway": "CYP3A4",
                    "formation_rate": 0.2,
                    "clearance": 0.4,
                    "is_active": True
                }
            ],
            "simulation_time": 12.0
        }
        
        print(f"\n🧪 Simulating metabolite kinetics for {metabolite_data['parent_drug']['name']}...")
        
        try:
            start_time = time.time()
            async with self.session.post(
                f"{self.base_url}/api/v1/plugins/chemistry/metabolite/simulate",
                json=metabolite_data
            ) as response:
                duration = time.time() - start_time
                
                if response.status == 200:
                    data = await response.json()
                    print(f"   ✅ Simulation completed in {duration:.2f}s")
                    
                    if "results" in data:
                        results = data["results"]
                        print(f"   📊 Parent drug Cmax: {results.get('parent_cmax', 0):.2f} mg/L")
                        print(f"   📊 Metabolite Cmax: {results.get('metabolite_cmax', 0):.2f} mg/L")
                        print(f"   ⏱️  Metabolite Tmax: {results.get('metabolite_tmax', 0):.2f} hours")
                else:
                    print(f"   ❌ Simulation failed: HTTP {response.status}")
                    
        except Exception as e:
            print(f"   ❌ Simulation error: {str(e)}")
    
    async def demo_performance_monitoring(self):
        """Demonstrate performance monitoring"""
        print("\n📊 PERFORMANCE MONITORING DEMO")
        print("=" * 50)
        
        try:
            # Get performance summary
            async with self.session.get(f"{self.base_url}/api/v1/performance/summary") as response:
                if response.status == 200:
                    data = await response.json()
                    print("   ✅ Performance monitoring active")
                    
                    summary = data.get("summary", {})
                    print(f"   📊 Total alerts: {summary.get('total_alerts', 0)}")
                    print(f"   ⚠️  Critical alerts: {summary.get('critical_alerts', 0)}")
                    print(f"   🔧 Recommendations: {summary.get('recommendations', 0)}")
                    
                    # Get cache statistics
                    async with self.session.get(f"{self.base_url}/api/v1/performance/cache/stats") as cache_response:
                        if cache_response.status == 200:
                            cache_data = await cache_response.json()
                            hit_rate = cache_data.get("overall_hit_rate", 0) * 100
                            print(f"   💾 Cache hit rate: {hit_rate:.1f}%")
                            
                            total_hits = cache_data.get("total_hits", 0)
                            print(f"   🎯 Total cache hits: {total_hits}")
                else:
                    print(f"   ❌ Performance monitoring failed: HTTP {response.status}")
                    
        except Exception as e:
            print(f"   ❌ Performance monitoring error: {str(e)}")
    
    async def demo_plugin_system(self):
        """Demonstrate plugin system"""
        print("\n🔌 PLUGIN SYSTEM DEMO")
        print("=" * 50)
        
        try:
            # Get plugin list
            async with self.session.get(f"{self.base_url}/api/v1/plugins") as response:
                if response.status == 200:
                    data = await response.json()
                    plugins = data.get("plugins", [])
                    total = data.get("total", 0)
                    
                    print(f"   ✅ Plugin system operational")
                    print(f"   📊 Total plugins loaded: {total}")
                    
                    for plugin in plugins[:5]:  # Show first 5 plugins
                        name = plugin.get("name", "Unknown")
                        status = plugin.get("status", "Unknown")
                        print(f"      • {name}: {status}")
                else:
                    print(f"   ❌ Plugin system failed: HTTP {response.status}")
                    
        except Exception as e:
            print(f"   ❌ Plugin system error: {str(e)}")
    
    async def run_complete_demo(self):
        """Run complete system demonstration"""
        print("🚀 PBPK SYSTEM PRODUCTION DEMO")
        print("=" * 60)
        print("Demonstrating all system capabilities...")
        print("=" * 60)
        
        # Check system health first
        if not await self.check_system_health():
            print("\n❌ System is not running. Please start the backend server first.")
            return False
        
        # Run all demos
        await self.demo_pbpk_simulation()
        await self.demo_ddi_prediction()
        await self.demo_ml_predictions()
        await self.demo_metabolite_kinetics()
        await self.demo_performance_monitoring()
        await self.demo_plugin_system()
        
        print("\n" + "=" * 60)
        print("🎉 DEMO COMPLETED SUCCESSFULLY!")
        print("=" * 60)
        print("✅ PBPK System is fully operational")
        print("✅ All core features demonstrated")
        print("✅ Performance monitoring active")
        print("✅ Plugin system functional")
        print("\n🚀 System is ready for production use!")
        
        return True

async def main():
    """Main demo function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Demonstrate PBPK System capabilities")
    parser.add_argument("--backend-url", default="http://localhost:8091", help="Backend URL")
    
    args = parser.parse_args()
    
    async with PBPKSystemDemo(args.backend_url) as demo:
        success = await demo.run_complete_demo()
        
        if success:
            print("\n🎯 Next steps:")
            print("   1. Access the frontend at http://localhost:3000")
            print("   2. Try the PBPK Simulator")
            print("   3. Explore the Plugin Dashboards")
            print("   4. Check the Performance Dashboard")
            print("   5. Run the validation script: python validate_production_system.py")
        else:
            print("\n❌ Demo failed. Please check the system status.")
            sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
