#!/usr/bin/env python3
"""
Simple test to isolate the syntax error
"""

import sys
from pathlib import Path

# Add the backend to Python path
sys.path.insert(0, str(Path(__file__).parent / "darwin" / "backend" / "kec_unified_api"))

def test_imports():
    """Test basic imports"""
    print("🧪 Testing basic imports...")
    
    try:
        from app.agents.critic import StatisticalPowerAnalyzer
        print("✅ StatisticalPowerAnalyzer imported successfully")
        
        analyzer = StatisticalPowerAnalyzer()
        result = analyzer.analyze(effect_size=0.5, sample_size=64, alpha=0.05)
        print(f"✅ Power analysis result: {result['power']:.4f}")
        return True
        
    except Exception as e:
        print(f"❌ Import failed: {str(e)}")
        return False

def test_statistics():
    """Test statistics module"""
    print("\n🧪 Testing statistics module...")
    
    try:
        from app.statistics import ComprehensiveStatistics
        print("✅ ComprehensiveStatistics imported successfully")
        
        import pandas as pd
        import numpy as np
        
        # Create simple test data
        data = {'group': ['A'] * 10 + ['B'] * 10, 'value': np.random.normal(0, 1, 20)}
        df = pd.DataFrame(data)
        
        stats = ComprehensiveStatistics()
        result = stats.descriptive_summary(df)
        print(f"✅ Descriptive statistics: {len(result)} variables analyzed")
        return True
        
    except Exception as e:
        print(f"❌ Statistics test failed: {str(e)}")
        return False

if __name__ == "__main__":
    success1 = test_imports()
    success2 = test_statistics()
    
    if success1 and success2:
        print("\n🎉 Basic functionality working!")
    else:
        print("\n❌ Some tests failed")
