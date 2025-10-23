#!/usr/bin/env python3
"""
Test Core Statistical Implementation (without agents module)
"""

import sys
import numpy as np
import pandas as pd
from pathlib import Path

# Add the backend to Python path
sys.path.insert(0, str(Path(__file__).parent / "darwin" / "backend" / "kec_unified_api"))

def test_statistical_suite():
    """Test comprehensive statistical suite"""
    print("🧪 Testing Comprehensive Statistical Suite...")
    
    try:
        from app.statistics import ComprehensiveStatistics, MetaAnalysis, RobustDataLoader
        
        # Create sample data
        np.random.seed(42)
        data = {
            'group': ['A'] * 50 + ['B'] * 50,
            'value': np.concatenate([
                np.random.normal(10, 2, 50),
                np.random.normal(12, 2, 50)
            ]),
            'correlation_var': np.random.normal(0, 1, 100)
        }
        df = pd.DataFrame(data)
        
        stats = ComprehensiveStatistics()
        
        # Test 1: Descriptive Statistics
        print("\n📊 Test 1: Descriptive Statistics")
        desc_results = stats.descriptive_summary(df)
        print(f"   ✅ Mean value: {desc_results['value']['mean']:.4f}")
        print(f"   ✅ Standard deviation: {desc_results['value']['std']:.4f}")
        print(f"   ✅ Skewness: {desc_results['value']['skewness']:.4f}")
        print(f"   ✅ Kurtosis: {desc_results['value']['kurtosis']:.4f}")
        
        # Test 2: T-test
        print("\n📊 Test 2: Independent T-test")
        group_a = df[df['group'] == 'A']['value'].values
        group_b = df[df['group'] == 'B']['value'].values
        ttest_results = stats.t_test(group_a, group_b)
        print(f"   ✅ P-value: {ttest_results['p_value']:.6f}")
        print(f"   ✅ Cohen's d: {ttest_results['cohens_d']:.4f}")
        print(f"   ✅ Power: {ttest_results['power']:.4f}")
        print(f"   ✅ Significant: {ttest_results['significant']}")
        
        # Test 3: Power Analysis
        print("\n📊 Test 3: Power Analysis")
        power_results = stats.power_analysis(
            effect_size=0.5,
            sample_size=64,
            alpha=0.05,
            test_type="two_sample"
        )
        print(f"   ✅ Power: {power_results['power']:.4f}")
        print(f"   ✅ Required N for 80% power: {power_results['required_sample_size']:.0f}")
        print(f"   ✅ G*Power validation: {power_results['gpower_validation'].get('status', 'N/A')}")
        
        # Test 4: Meta-Analysis
        print("\n📊 Test 4: Meta-Analysis")
        meta = MetaAnalysis()
        effect_sizes = [0.5, 0.6, 0.4, 0.7]
        standard_errors = [0.2, 0.15, 0.25, 0.18]
        
        meta_results = meta.fixed_effects_model(effect_sizes, standard_errors)
        print(f"   ✅ Combined effect: {meta_results['combined_effect_size']:.4f}")
        print(f"   ✅ P-value: {meta_results['p_value']:.6f}")
        print(f"   ✅ I² heterogeneity: {meta_results['heterogeneity']['I_squared']:.1f}%")
        
        # Test 5: Data Loader
        print("\n📊 Test 5: Data Loader")
        loader = RobustDataLoader()
        summary = loader.get_data_summary(df)
        print(f"   ✅ Shape: {summary['shape']}")
        print(f"   ✅ Numeric columns: {len(summary['numeric_columns'])}")
        print(f"   ✅ Memory usage: {summary['memory_usage']/1024:.2f} KB")
        
        print("\n" + "="*60)
        print("🎉 ALL STATISTICAL TESTS PASSED!")
        print("="*60)
        return True
        
    except Exception as e:
        print(f"\n❌ Statistical Suite test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_statistical_suite()
    sys.exit(0 if success else 1)

