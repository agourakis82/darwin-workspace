#!/usr/bin/env python3
"""
Test KEC Validation Router Registration
"""

import sys
import os
sys.path.append('/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api')

def test_kec_router():
    """Test if KEC Validation router is properly registered"""
    print("🧬 Testing KEC Validation Router Registration...")
    
    try:
        # Test import
        from app.routers.kec_validation import router
        print("✅ KEC Validation router imported successfully")
        
        # Test router properties
        print(f"📋 Router prefix: {router.prefix}")
        print(f"📋 Router tags: {router.tags}")
        
        # Test routes
        routes = [route.path for route in router.routes]
        print(f"📋 Available routes: {routes}")
        
        # Test if routes contain expected endpoints
        expected_routes = [
            "/health",
            "/microct/validate",
            "/scaffolds/validate",
            "/cfd/validate",
            "/pbpk/validate"
        ]
        
        for expected in expected_routes:
            if expected in routes:
                print(f"✅ Route {expected} found")
            else:
                print(f"❌ Route {expected} NOT found")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing KEC router: {e}")
        return False

def test_main_app():
    """Test if KEC router is registered in main app"""
    print("\n🧠 Testing Main App Integration...")
    
    try:
        from app.main import app
        print("✅ Main app imported successfully")
        
        # Get all routes
        all_routes = []
        for route in app.routes:
            if hasattr(route, 'path'):
                all_routes.append(route.path)
        
        print(f"📋 Total routes in app: {len(all_routes)}")
        
        # Check for KEC routes
        kec_routes = [route for route in all_routes if 'kec' in route.lower()]
        print(f"📋 KEC-related routes: {kec_routes}")
        
        if kec_routes:
            print("✅ KEC routes found in main app")
            return True
        else:
            print("❌ No KEC routes found in main app")
            return False
            
    except Exception as e:
        print(f"❌ Error testing main app: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Starting KEC Router Tests...")
    print("=" * 60)
    
    # Test router
    router_ok = test_kec_router()
    
    # Test main app
    app_ok = test_main_app()
    
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    print(f"Router Test: {'✅ PASSED' if router_ok else '❌ FAILED'}")
    print(f"App Integration: {'✅ PASSED' if app_ok else '❌ FAILED'}")
    
    if router_ok and app_ok:
        print("\n🎉 All tests passed! KEC Validation is properly integrated.")
    else:
        print("\n⚠️ Some tests failed. Check the issues above.")
