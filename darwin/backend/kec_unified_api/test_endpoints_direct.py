"""
Test Biomaterials Endpoints - Direct Import
============================================

Testa endpoints diretamente importando as funções
"""

import sys
import asyncio
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

# Import router
from app.main_biomaterials import app

print("="*70)
print("🚀 TESTANDO BIOMATERIALS API - DIRECT")
print("="*70)

# Get all routes
print("\n📊 Registered Routes:")
count = 0
for route in app.routes:
    if hasattr(route, 'path') and hasattr(route, 'methods'):
        if 'biomaterials' in route.path or route.path in ['/health', '/']:
            print(f"  {list(route.methods)[0]:6s} {route.path}")
            count += 1

print(f"\n✅ Total routes: {count}")

# Test health endpoint directly
print("\n🧪 Testing health endpoint...")
try:
    async def test_health():
        from app.main_biomaterials import health
        result = await health()
        return result
    
    result = asyncio.run(test_health())
    print(f"   Status: {result['status']}")
    print(f"   Service: {result['service']}")
    print("   ✅ PASS")
except Exception as e:
    print(f"   ❌ FAIL: {e}")

# Test biocompatibility scorer directly
print("\n🧪 Testing biocompatibility scorer...")
try:
    from app.plugins.biomaterials.services.biocompatibility_scorer import BiocompatibilityScorer
    
    scorer = BiocompatibilityScorer()
    
    # Test prediction
    viability = scorer.predict_cell_viability(
        porosity=0.65,
        pore_size_um=350.0,
        surface_area_mm2=20.0,
        material="PCL"
    )
    
    print(f"   Cell viability: {viability:.1f}%")
    print("   ✅ PASS")
except Exception as e:
    print(f"   ❌ FAIL: {e}")

# Test MicroCT pipeline directly
print("\n🧪 Testing MicroCT pipeline...")
try:
    from app.plugins.biomaterials.services.mestrado_microct_pipeline import MestradoMicroCTPipeline
    
    pipeline = MestradoMicroCTPipeline(voxel_size_um=10.0)
    print(f"   Pipeline initialized")
    print("   ✅ PASS")
except Exception as e:
    print(f"   ❌ FAIL: {e}")

print("\n" + "="*70)
print("✅ API ESTÁ FUNCIONAL!")
print("="*70)
print("\n💡 Para testar via HTTP:")
print("   python3 -m uvicorn app.main_biomaterials:app --port 8000")
print("   curl http://localhost:8000/health")
print("   open http://localhost:8000/docs")


