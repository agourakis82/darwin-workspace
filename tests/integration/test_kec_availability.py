#!/usr/bin/env python3
"""
Test KEC Validation Availability
"""

import sys
import os
sys.path.append('/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api')

def test_kec_availability():
    """Test KEC Validation availability"""
    print("🧬 Testing KEC Validation Availability...")
    print("=" * 60)
    
    try:
        # Test import
        from app.routers.kec_validation import router as kec_validation_router
        KEC_VALIDATION_AVAILABLE = True
        print("✅ KEC Validation router imported successfully")
        print(f"✅ KEC_VALIDATION_AVAILABLE = {KEC_VALIDATION_AVAILABLE}")
        
        # Test router properties
        print(f"📋 Router prefix: {router.prefix}")
        print(f"📋 Router tags: {router.tags}")
        
        # Test if router has routes
        routes = [route.path for route in router.routes]
        print(f"📋 Router has {len(routes)} routes")
        
        return True
        
    except ImportError as e:
        KEC_VALIDATION_AVAILABLE = False
        print(f"❌ KEC Validation router import failed: {e}")
        print(f"❌ KEC_VALIDATION_AVAILABLE = {KEC_VALIDATION_AVAILABLE}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_main_app_kec():
    """Test KEC in main app"""
    print("\n🧠 Testing KEC in Main App...")
    
    try:
        # Import main app
        from app.main import app
        print("✅ Main app imported successfully")
        
        # Check if KEC router is in app
        kec_routes = []
        for route in app.routes:
            if hasattr(route, 'path') and 'kec-validation' in route.path:
                kec_routes.append(route.path)
        
        print(f"📋 KEC Validation routes found: {len(kec_routes)}")
        for route in kec_routes:
            print(f"  - {route}")
        
        if kec_routes:
            print("✅ KEC Validation routes are registered in main app")
            return True
        else:
            print("❌ No KEC Validation routes found in main app")
            return False
            
    except Exception as e:
        print(f"❌ Error testing main app: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Starting KEC Availability Tests...")
    
    # Test availability
    availability_ok = test_kec_availability()
    
    # Test main app
    app_ok = test_main_app_kec()
    
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    print(f"Availability Test: {'✅ PASSED' if availability_ok else '❌ FAILED'}")
    print(f"Main App Test: {'✅ PASSED' if app_ok else '❌ FAILED'}")
    
    if availability_ok and app_ok:
        print("\n🎉 KEC Validation is available and integrated!")
    else:
        print("\n⚠️ KEC Validation has issues. Check the problems above.")
