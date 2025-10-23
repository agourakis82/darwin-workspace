#!/usr/bin/env python3
"""
Test KEC Validation Direct API Call
"""

import requests
import json

def test_kec_endpoints():
    """Test KEC Validation endpoints directly"""
    base_url = "http://localhost:8091"
    
    print("🧬 Testing KEC Validation Endpoints...")
    print("=" * 60)
    
    # Test endpoints
    endpoints = [
        "/api/v1/kec-validation/health",
        "/api/v1/kec-validation/summary",
        "/api/v1/kec-validation/datasets/reference"
    ]
    
    for endpoint in endpoints:
        url = base_url + endpoint
        print(f"\n🔍 Testing: {endpoint}")
        
        try:
            response = requests.get(url, timeout=10)
            print(f"Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Success: {json.dumps(data, indent=2)[:200]}...")
            else:
                print(f"❌ Error: {response.text[:200]}")
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Request failed: {e}")
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
    
    # Test a POST endpoint
    print(f"\n🔍 Testing POST: /api/v1/kec-validation/microct/validate")
    url = base_url + "/api/v1/kec-validation/microct/validate"
    
    test_data = {
        "sample_id": "test_sample",
        "material_type": "PCL",
        "voxel_size_um": 10.0,
        "image_dimensions": [512, 512, 512],
        "bit_depth": 16,
        "threshold_method": "Otsu",
        "porosity_percent": 75.0,
        "connectivity_percent": 85.0,
        "tortuosity_mean": 1.5
    }
    
    try:
        response = requests.post(url, json=test_data, timeout=10)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Success: {json.dumps(data, indent=2)[:200]}...")
        else:
            print(f"❌ Error: {response.text[:200]}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    test_kec_endpoints()
