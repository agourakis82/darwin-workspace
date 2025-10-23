"""
Benchmark Runner

Executes all plugin benchmarks with real data validation and generates
comprehensive report with statistical analysis.
"""

import asyncio
import logging
import sys
from pathlib import Path
from datetime import datetime
import json
from typing import Dict, List, Any

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(f'benchmarks/logs/benchmark_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log')
    ]
)

logger = logging.getLogger(__name__)

# Import benchmark modules
sys.path.insert(0, str(Path(__file__).parent))

try:
    from plugins.biomaterials_benchmark import BiomaterialsBenchmark
    from plugins.chemistry_benchmark import ChemistryBenchmark
    from plugins.physics_benchmark import PhysicsBenchmark
    from plugins.neuroscience_benchmark import NeuroscienceBenchmark
except ImportError as e:
    logger.error(f"Failed to import benchmarks: {e}")
    logger.info("Make sure all benchmark modules are in benchmarks/plugins/")

class BenchmarkRunner:
    """
    Central runner for all plugin benchmarks
    
    Features:
    - Sequential or parallel execution
    - Progress tracking
    - Comprehensive reporting
    - Results persistence
    """
    
    def __init__(self):
        self.benchmarks = {}
        self.results = {}
        self.start_time = None
        self.end_time = None
        
        # Create results directory
        self.results_dir = Path("benchmarks/results")
        self.results_dir.mkdir(parents=True, exist_ok=True)
        
        # Create logs directory
        Path("benchmarks/logs").mkdir(parents=True, exist_ok=True)
        
        logger.info("Benchmark Runner initialized")
    
    def register_benchmark(self, name: str, benchmark_class):
        """Register a benchmark"""
        self.benchmarks[name] = benchmark_class
        logger.info(f"Registered benchmark: {name}")
    
    async def run_all(self, parallel: bool = False) -> Dict[str, Any]:
        """
        Run all registered benchmarks
        
        Args:
            parallel: Run benchmarks in parallel
            
        Returns:
            Comprehensive results summary
        """
        self.start_time = datetime.now()
        
        logger.info("\n" + "="*100)
        logger.info("DARWIN SCIENTIFIC VALIDATION - COMPREHENSIVE BENCHMARK SUITE")
        logger.info("Real data validation with Q1/Nature-level statistical rigor")
        logger.info("="*100 + "\n")
        
        if parallel:
            # Run benchmarks in parallel
            tasks = []
            for name, benchmark_class in self.benchmarks.items():
                task = self._run_benchmark(name, benchmark_class())
                tasks.append(task)
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            for name, result in zip(self.benchmarks.keys(), results):
                if isinstance(result, Exception):
                    logger.error(f"Benchmark {name} failed with exception: {result}")
                    self.results[name] = {"error": str(result)}
                else:
                    self.results[name] = result
        else:
            # Run benchmarks sequentially
            for name, benchmark_class in self.benchmarks.items():
                try:
                    result = await self._run_benchmark(name, benchmark_class())
                    self.results[name] = result
                except Exception as e:
                    logger.error(f"Benchmark {name} failed: {e}")
                    import traceback
                    traceback.print_exc()
                    self.results[name] = {"error": str(e)}
        
        self.end_time = datetime.now()
        
        # Generate and save comprehensive report
        report = self._generate_comprehensive_report()
        await self._save_report(report)
        
        return report
    
    async def _run_benchmark(self, name: str, benchmark_instance) -> Dict[str, Any]:
        """Run a single benchmark"""
        logger.info(f"\n{'='*80}")
        logger.info(f"Running benchmark: {name}")
        logger.info(f"{'='*80}")
        
        start = datetime.now()
        
        try:
            result = await benchmark_instance.run_all_benchmarks()
            duration = (datetime.now() - start).total_seconds()
            
            logger.info(f"\n{name} completed in {duration:.2f}s")
            
            return {
                **result,
                "duration_seconds": duration,
                "completed_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"{name} failed: {e}")
            raise
    
    def _generate_comprehensive_report(self) -> Dict[str, Any]:
        """Generate comprehensive benchmark report"""
        total_duration = (self.end_time - self.start_time).total_seconds() if self.end_time and self.start_time else 0
        
        # Aggregate statistics
        total_tests = sum(r.get("total_tests", 0) for r in self.results.values() if isinstance(r, dict))
        passed_tests = sum(r.get("passed_tests", 0) for r in self.results.values() if isinstance(r, dict))
        failed_tests = sum(r.get("failed_tests", 0) for r in self.results.values() if isinstance(r, dict))
        
        # Calculate overall pass rate
        overall_pass_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        report = {
            "benchmark_suite": "DARWIN Scientific Validation",
            "version": "1.0.0",
            "timestamp": datetime.now().isoformat(),
            "duration_seconds": total_duration,
            "summary": {
                "total_benchmarks": len(self.benchmarks),
                "completed_benchmarks": len([r for r in self.results.values() if not isinstance(r, dict) or "error" not in r]),
                "failed_benchmarks": len([r for r in self.results.values() if isinstance(r, dict) and "error" in r]),
                "total_tests": total_tests,
                "passed_tests": passed_tests,
                "failed_tests": failed_tests,
                "overall_pass_rate": overall_pass_rate
            },
            "benchmarks": self.results,
            "validation_level": "Q1/Nature - Statistical rigor with confidence intervals",
            "data_sources": "Real public datasets (PubChem, ChEMBL, etc.)",
            "acceptance_criteria": {
                "regression": "R² > 0.85, RMSE < 5%",
                "classification": "Accuracy > 80%, AUC > 0.85",
                "confidence_intervals": "95% CI calculated for all metrics",
                "effect_sizes": "Cohen's d, Cramér's V calculated",
                "power_analysis": "Statistical power > 0.80"
            }
        }
        
        return report
    
    async def _save_report(self, report: Dict[str, Any]):
        """Save benchmark report"""
        # Save JSON report
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        json_path = self.results_dir / f"benchmark_report_{timestamp}.json"
        
        with open(json_path, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        logger.info(f"\nReport saved to: {json_path}")
        
        # Save human-readable summary
        summary_path = self.results_dir / f"benchmark_summary_{timestamp}.txt"
        
        with open(summary_path, 'w') as f:
            f.write("="*100 + "\n")
            f.write("DARWIN SCIENTIFIC VALIDATION - BENCHMARK REPORT\n")
            f.write("="*100 + "\n\n")
            f.write(f"Generated: {report['timestamp']}\n")
            f.write(f"Duration: {report['duration_seconds']:.2f} seconds\n\n")
            
            f.write("SUMMARY\n")
            f.write("-"*100 + "\n")
            summary = report['summary']
            f.write(f"Total Benchmarks: {summary['total_benchmarks']}\n")
            f.write(f"Completed: {summary['completed_benchmarks']}\n")
            f.write(f"Failed: {summary['failed_benchmarks']}\n")
            f.write(f"Total Tests: {summary['total_tests']}\n")
            f.write(f"Passed Tests: {summary['passed_tests']}\n")
            f.write(f"Failed Tests: {summary['failed_tests']}\n")
            f.write(f"Overall Pass Rate: {summary['overall_pass_rate']:.1f}%\n\n")
            
            f.write("BENCHMARK DETAILS\n")
            f.write("-"*100 + "\n")
            for name, result in report['benchmarks'].items():
                if isinstance(result, dict) and "error" in result:
                    f.write(f"\n{name}: ERROR - {result['error']}\n")
                elif isinstance(result, dict):
                    f.write(f"\n{name}:\n")
                    f.write(f"  Pass Rate: {result.get('pass_rate', 0):.1f}%\n")
                    f.write(f"  Duration: {result.get('duration_seconds', 0):.2f}s\n")
                    f.write(f"  Tests: {result.get('passed_tests', 0)}/{result.get('total_tests', 0)}\n")
            
            f.write("\n" + "="*100 + "\n")
        
        logger.info(f"Summary saved to: {summary_path}")
        
        # Print summary to console
        print("\n" + "="*100)
        print("FINAL BENCHMARK SUMMARY")
        print("="*100)
        print(f"Overall Pass Rate: {summary['overall_pass_rate']:.1f}%")
        print(f"Total Tests: {summary['total_tests']}")
        print(f"Passed: {summary['passed_tests']}")
        print(f"Failed: {summary['failed_tests']}")
        print(f"Duration: {report['duration_seconds']:.2f}s")
        print("="*100 + "\n")

async def main():
    """Main benchmark execution"""
    runner = BenchmarkRunner()
    
    # Register all benchmarks
    try:
        runner.register_benchmark("biomaterials", BiomaterialsBenchmark)
        runner.register_benchmark("chemistry", ChemistryBenchmark)
        runner.register_benchmark("physics", PhysicsBenchmark)
        runner.register_benchmark("neuroscience", NeuroscienceBenchmark)
        # More benchmarks would be registered here
    except NameError as e:
        logger.error(f"Failed to register benchmarks: {e}")
        logger.info("Some benchmark modules may not be available yet")
    
    # Run all benchmarks
    report = await runner.run_all(parallel=False)
    
    # Return exit code based on pass rate
    overall_pass_rate = report['summary']['overall_pass_rate']
    
    if overall_pass_rate >= 90:
        logger.info("✓ Excellent: Pass rate >= 90%")
        return 0
    elif overall_pass_rate >= 80:
        logger.warning("⚠ Good: Pass rate >= 80% but < 90%")
        return 0
    elif overall_pass_rate >= 70:
        logger.warning("⚠ Acceptable: Pass rate >= 70% but < 80%")
        return 1
    else:
        logger.error("✗ Poor: Pass rate < 70%")
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
