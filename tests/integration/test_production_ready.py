#!/usr/bin/env python3
"""
Test Script for Production-Ready DARWIN Implementation
Tests real statistical calculations, Ollama integration, and statistical suite
"""

import asyncio
import sys
import os
import json
import numpy as np
import pandas as pd
from pathlib import Path

# Add the backend to Python path
sys.path.insert(0, str(Path(__file__).parent / "darwin" / "backend" / "kec_unified_api"))

async def test_statistical_executor():
    """Test real statistical calculations"""
    print("🧪 Testing Statistical Executor with Real Calculations...")
    
    try:
        from app.agents.executors.statistical_executor import StatisticalExecutor
        
        executor = StatisticalExecutor()
        
        # Test t-test with Fisher's Iris dataset
        task = {
            "id": "test_001",
            "type": "t_test"
        }
        
        params = {
            "dataset": "fisher_iris",
            "group_col": "species",
            "value_col": "sepal length (cm)"
        }
        
        result = await executor.execute(task, params)
        
        if result.success:
            print("✅ T-test with Fisher's Iris dataset:")
            print(f"   - Statistic: {result.results['statistic']:.4f}")
            print(f"   - P-value: {result.results['p_value']:.6f}")
            print(f"   - Cohen's d: {result.results['cohens_d']:.4f}")
            print(f"   - Power: {result.results['power']:.4f}")
            print(f"   - Literature validation: {result.results.get('literature_validation', 'N/A')}")
            return True
        else:
            print(f"❌ T-test failed: {result.error_message}")
            return False
            
    except Exception as e:
        print(f"❌ Statistical Executor test failed: {str(e)}")
        return False

async def test_power_analysis():
    """Test real power analysis with G*Power validation"""
    print("\n🧪 Testing Power Analysis with G*Power Validation...")
    
    try:
        from app.agents.critic import StatisticalPowerAnalyzer
        
        analyzer = StatisticalPowerAnalyzer()
        
        # Test known G*Power benchmark: Cohen's d=0.5, n=64, α=0.05 -> power ≈ 0.80
        result = analyzer.analyze(
            effect_size=0.5,
            sample_size=64,
            alpha=0.05,
            test_type="two_sample"
        )
        
        print("✅ Power Analysis Results:")
        print(f"   - Power: {result['power']:.4f}")
        print(f"   - Expected (G*Power): 0.8000")
        print(f"   - Difference: {abs(result['power'] - 0.80):.4f}")
        print(f"   - Within tolerance (±0.02): {result['gpower_validation'].get('within_tolerance', False)}")
        print(f"   - Recommendation: {result['recommendation']}")
        
        return abs(result['power'] - 0.80) < 0.02
        
    except Exception as e:
        print(f"❌ Power Analysis test failed: {str(e)}")
        return False

async def test_statistical_suite():
    """Test comprehensive statistical suite"""
    print("\n🧪 Testing Comprehensive Statistical Suite...")
    
    try:
        from app.statistics import RobustDataLoader, ComprehensiveStatistics, MetaAnalysis
        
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
        
        # Test descriptive statistics
        stats = ComprehensiveStatistics()
        desc_results = stats.descriptive_summary(df)
        
        print("✅ Descriptive Statistics:")
        print(f"   - Mean value: {desc_results['value']['mean']:.4f}")
        print(f"   - Standard deviation: {desc_results['value']['std']:.4f}")
        print(f"   - Skewness: {desc_results['value']['skewness']:.4f}")
        print(f"   - Kurtosis: {desc_results['value']['kurtosis']:.4f}")
        
        # Test t-test
        group_a = df[df['group'] == 'A']['value'].values
        group_b = df[df['group'] == 'B']['value'].values
        ttest_results = stats.t_test(group_a, group_b)
        
        print("✅ T-test Results:")
        print(f"   - P-value: {ttest_results['p_value']:.6f}")
        print(f"   - Cohen's d: {ttest_results['cohens_d']:.4f}")
        print(f"   - Power: {ttest_results['power']:.4f}")
        
        # Test meta-analysis
        meta = MetaAnalysis()
        effect_sizes = [0.5, 0.6, 0.4, 0.7]
        standard_errors = [0.2, 0.15, 0.25, 0.18]
        
        meta_results = meta.fixed_effects_model(effect_sizes, standard_errors)
        
        print("✅ Meta-Analysis Results:")
        print(f"   - Combined effect: {meta_results['combined_effect_size']:.4f}")
        print(f"   - P-value: {meta_results['p_value']:.6f}")
        print(f"   - I² heterogeneity: {meta_results['heterogeneity']['I_squared']:.1f}%")
        
        return True
        
    except Exception as e:
        print(f"❌ Statistical Suite test failed: {str(e)}")
        return False

async def test_ollama_integration():
    """Test Ollama LLM integration (if available)"""
    print("\n🧪 Testing Ollama LLM Integration...")
    
    try:
        from app.agents.executors.ollama_executor import OllamaLLMExecutor
        
        # Test connection (this will fail if Ollama is not running)
        executor = OllamaLLMExecutor()
        
        # Test text generation
        task = {
            "id": "test_ollama_001",
            "type": "text_generation"
        }
        
        params = {
            "prompt": "What is the scientific method?",
            "max_tokens": 100,
            "temperature": 0.7
        }
        
        result = await executor.execute(task, params)
        
        if result.success:
            print("✅ Ollama Integration:")
            print(f"   - Model: {result.metrics.get('model', 'unknown')}")
            print(f"   - Response length: {len(result.results.get('generated_text', ''))}")
            print(f"   - Execution time: {result.duration_seconds:.2f}s")
            return True
        else:
            print(f"⚠️ Ollama not available: {result.error_message}")
            print("   (This is expected if Ollama is not running)")
            return False
            
    except Exception as e:
        print(f"⚠️ Ollama integration test failed (expected if not running): {str(e)}")
        return False

async def test_rag_memory():
    """Test real RAG memory with ChromaDB (if available)"""
    print("\n🧪 Testing RAG Memory with ChromaDB...")
    
    try:
        from app.agents.rag_memory_real import RealRAGMemoryAdapter
        from app.agents.executors.ollama_executor import OllamaLLMExecutor
        from app.agents.models import ExperimentPlan, ExecutionResult
        
        # This will fail if ChromaDB is not available
        ollama_executor = OllamaLLMExecutor()
        rag_memory = RealRAGMemoryAdapter(ollama_executor)
        
        # Test storing experiment result
        experiment = ExperimentPlan(
            id="test_exp_001",
            hypothesis_id="test_hyp_001",
            experiment_type="t_test",
            task={"description": "Test experiment", "domain": "test"},
            parameters={"sample_size": 100},
            success_criteria=["p_value < 0.05"]
        )
        
        results = ExecutionResult(
            experiment_id="test_exp_001",
            success=True,
            results={"p_value": 0.03, "effect_size": 0.5},
            metrics={"confidence": 0.95},
            duration_seconds=1.5,
            cost=5.0
        )
        
        doc_id = await rag_memory.store_experiment_result(experiment, results)
        
        print("✅ RAG Memory:")
        print(f"   - Document stored with ID: {doc_id}")
        print(f"   - Collection stats: {rag_memory.get_collection_stats()}")
        
        return True
        
    except Exception as e:
        print(f"⚠️ RAG Memory test failed (expected if ChromaDB not available): {str(e)}")
        return False

async def main():
    """Run all production-ready tests"""
    print("🚀 DARWIN Production-Ready Implementation Tests")
    print("=" * 60)
    
    tests = [
        ("Real Statistical Calculations", test_statistical_executor),
        ("Power Analysis with G*Power Validation", test_power_analysis),
        ("Comprehensive Statistical Suite", test_statistical_suite),
        ("Ollama LLM Integration", test_ollama_integration),
        ("RAG Memory with ChromaDB", test_rag_memory),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = await test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {str(e)}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
        if result:
            passed += 1
    
    print(f"\n🎯 Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 ALL TESTS PASSED! DARWIN is production-ready!")
    elif passed >= 3:  # Core statistical tests
        print("✅ Core statistical functionality is production-ready!")
        print("⚠️ Some optional components (Ollama, ChromaDB) may need setup")
    else:
        print("❌ Core functionality needs attention")
    
    return passed >= 3

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
