"""
Simulator Benchmarks Module for KEC Validation
Provides benchmark data and validation criteria for simulators

Features:
- Benchmark datasets for validation
- Validation criteria and thresholds
- Performance benchmarks
- Quality metrics
"""

import logging
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
import json

logger = logging.getLogger(__name__)


@dataclass
class BenchmarkCriteria:
    """
    Benchmark criteria for validation
    """
    # Performance criteria
    max_execution_time_seconds: float
    max_memory_usage_mb: float
    min_accuracy_percent: float
    
    # Quality criteria
    min_precision_percent: float
    min_recall_percent: float
    min_f1_score: float
    
    # Statistical criteria
    max_rmse: float
    min_r_squared: float
    max_bias_percent: float
    
    # KEC-specific criteria
    min_kec_accuracy_percent: float
    max_kec_error_percent: float


@dataclass
class BenchmarkDataset:
    """
    Benchmark dataset for validation
    """
    dataset_id: str
    dataset_name: str
    dataset_type: str  # "microct", "scaffold", "cfd", "pbpk"
    description: str
    
    # Dataset properties
    sample_count: int
    feature_count: int
    data_size_mb: float
    
    # Reference data
    reference_source: str
    validation_method: str
    quality_score: float  # 0-1 scale


class SimulatorBenchmarks:
    """
    Simulator benchmarks for KEC validation
    """
    
    def __init__(self):
        """Initialize benchmarks"""
        self.benchmark_criteria = self._load_benchmark_criteria()
        self.benchmark_datasets = self._load_benchmark_datasets()
        logger.info(f"Simulator benchmarks initialized with {len(self.benchmark_criteria)} criteria and {len(self.benchmark_datasets)} datasets")
    
    def _load_benchmark_criteria(self) -> Dict[str, BenchmarkCriteria]:
        """Load benchmark criteria for different validation types"""
        return {
            "microct_validation": BenchmarkCriteria(
                max_execution_time_seconds=300.0,  # 5 minutes
                max_memory_usage_mb=2048.0,  # 2GB
                min_accuracy_percent=95.0,
                min_precision_percent=90.0,
                min_recall_percent=90.0,
                min_f1_score=0.90,
                max_rmse=5.0,
                min_r_squared=0.95,
                max_bias_percent=5.0,
                min_kec_accuracy_percent=85.0,
                max_kec_error_percent=10.0
            ),
            "scaffold_validation": BenchmarkCriteria(
                max_execution_time_seconds=600.0,  # 10 minutes
                max_memory_usage_mb=4096.0,  # 4GB
                min_accuracy_percent=90.0,
                min_precision_percent=85.0,
                min_recall_percent=85.0,
                min_f1_score=0.85,
                max_rmse=10.0,
                min_r_squared=0.90,
                max_bias_percent=10.0,
                min_kec_accuracy_percent=80.0,
                max_kec_error_percent=15.0
            ),
            "cfd_validation": BenchmarkCriteria(
                max_execution_time_seconds=1800.0,  # 30 minutes
                max_memory_usage_mb=8192.0,  # 8GB
                min_accuracy_percent=85.0,
                min_precision_percent=80.0,
                min_recall_percent=80.0,
                min_f1_score=0.80,
                max_rmse=15.0,
                min_r_squared=0.85,
                max_bias_percent=15.0,
                min_kec_accuracy_percent=75.0,
                max_kec_error_percent=20.0
            ),
            "pbpk_validation": BenchmarkCriteria(
                max_execution_time_seconds=1200.0,  # 20 minutes
                max_memory_usage_mb=6144.0,  # 6GB
                min_accuracy_percent=88.0,
                min_precision_percent=82.0,
                min_recall_percent=82.0,
                min_f1_score=0.82,
                max_rmse=12.0,
                min_r_squared=0.88,
                max_bias_percent=12.0,
                min_kec_accuracy_percent=78.0,
                max_kec_error_percent=18.0
            )
        }
    
    def _load_benchmark_datasets(self) -> Dict[str, BenchmarkDataset]:
        """Load benchmark datasets for validation"""
        return {
            "microct_pcl_001": BenchmarkDataset(
                dataset_id="microct_pcl_001",
                dataset_name="PCL Scaffold MicroCT",
                dataset_type="microct",
                description="PCL scaffold microCT analysis dataset",
                sample_count=1,
                feature_count=15,
                data_size_mb=125.5,
                reference_source="Woodruff & Hutmacher, Prog Polym Sci 2010",
                validation_method="Manual expert analysis",
                quality_score=0.92
            ),
            "scaffold_pcl_001": BenchmarkDataset(
                dataset_id="scaffold_pcl_001",
                dataset_name="PCL Scaffold Properties",
                dataset_type="scaffold",
                description="PCL scaffold mechanical and biological properties",
                sample_count=1,
                feature_count=25,
                data_size_mb=45.2,
                reference_source="Woodruff & Hutmacher, Prog Polym Sci 2010",
                validation_method="Standard mechanical testing",
                quality_score=0.89
            ),
            "cfd_pcl_001": BenchmarkDataset(
                dataset_id="cfd_pcl_001",
                dataset_name="PCL Scaffold CFD",
                dataset_type="cfd",
                description="PCL scaffold CFD simulation dataset",
                sample_count=1,
                feature_count=20,
                data_size_mb=256.8,
                reference_source="OpenFOAM Validation Case",
                validation_method="CFD simulation validation",
                quality_score=0.87
            ),
            "pbpk_pcl_001": BenchmarkDataset(
                dataset_id="pbpk_pcl_001",
                dataset_name="PCL Scaffold PBPK",
                dataset_type="pbpk",
                description="PCL scaffold PBPK modeling dataset",
                sample_count=1,
                feature_count=30,
                data_size_mb=78.3,
                reference_source="FDA Guidance for Drug Release Testing",
                validation_method="In vitro drug release testing",
                quality_score=0.91
            )
        }
    
    def get_benchmark_criteria(self, validation_type: str) -> Optional[BenchmarkCriteria]:
        """
        Get benchmark criteria for a specific validation type
        
        Args:
            validation_type: Type of validation ("microct", "scaffold", "cfd", "pbpk")
        
        Returns:
            BenchmarkCriteria object or None if not found
        """
        return self.benchmark_criteria.get(f"{validation_type}_validation")
    
    def get_benchmark_dataset(self, dataset_id: str) -> Optional[BenchmarkDataset]:
        """
        Get benchmark dataset by ID
        
        Args:
            dataset_id: Dataset identifier
        
        Returns:
            BenchmarkDataset object or None if not found
        """
        return self.benchmark_datasets.get(dataset_id)
    
    def validate_against_benchmarks(
        self,
        validation_type: str,
        metrics: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Validate metrics against benchmark criteria
        
        Args:
            validation_type: Type of validation
            metrics: Dictionary with validation metrics
        
        Returns:
            Dictionary with validation results
        """
        criteria = self.get_benchmark_criteria(validation_type)
        if not criteria:
            return {"error": f"No benchmark criteria found for {validation_type}"}
        
        validation_results = {}
        
        # Performance validation
        if "execution_time" in metrics:
            validation_results["execution_time_acceptable"] = metrics["execution_time"] <= criteria.max_execution_time_seconds
        
        if "memory_usage" in metrics:
            validation_results["memory_usage_acceptable"] = metrics["memory_usage"] <= criteria.max_memory_usage_mb
        
        # Quality validation
        if "accuracy" in metrics:
            validation_results["accuracy_acceptable"] = metrics["accuracy"] >= criteria.min_accuracy_percent
        
        if "precision" in metrics:
            validation_results["precision_acceptable"] = metrics["precision"] >= criteria.min_precision_percent
        
        if "recall" in metrics:
            validation_results["recall_acceptable"] = metrics["recall"] >= criteria.min_recall_percent
        
        if "f1_score" in metrics:
            validation_results["f1_score_acceptable"] = metrics["f1_score"] >= criteria.min_f1_score
        
        # Statistical validation
        if "rmse" in metrics:
            validation_results["rmse_acceptable"] = metrics["rmse"] <= criteria.max_rmse
        
        if "r_squared" in metrics:
            validation_results["r_squared_acceptable"] = metrics["r_squared"] >= criteria.min_r_squared
        
        if "bias" in metrics:
            validation_results["bias_acceptable"] = abs(metrics["bias"]) <= criteria.max_bias_percent
        
        # KEC-specific validation
        if "kec_accuracy" in metrics:
            validation_results["kec_accuracy_acceptable"] = metrics["kec_accuracy"] >= criteria.min_kec_accuracy_percent
        
        if "kec_error" in metrics:
            validation_results["kec_error_acceptable"] = metrics["kec_error"] <= criteria.max_kec_error_percent
        
        # Overall validation status
        acceptable_count = sum(1 for result in validation_results.values() if result)
        total_count = len(validation_results)
        
        if acceptable_count == total_count:
            overall_status = "excellent"
        elif acceptable_count >= total_count * 0.8:
            overall_status = "good"
        elif acceptable_count >= total_count * 0.6:
            overall_status = "acceptable"
        else:
            overall_status = "needs_improvement"
        
        validation_results["overall_status"] = overall_status
        validation_results["acceptable_count"] = acceptable_count
        validation_results["total_count"] = total_count
        
        return validation_results
    
    def get_benchmark_summary(self) -> Dict[str, Any]:
        """
        Get summary of all benchmarks
        
        Returns:
            Dictionary with benchmark summary
        """
        return {
            "benchmark_criteria": {
                name: {
                    "max_execution_time_seconds": criteria.max_execution_time_seconds,
                    "max_memory_usage_mb": criteria.max_memory_usage_mb,
                    "min_accuracy_percent": criteria.min_accuracy_percent,
                    "max_rmse": criteria.max_rmse,
                    "min_r_squared": criteria.min_r_squared,
                    "min_kec_accuracy_percent": criteria.min_kec_accuracy_percent
                }
                for name, criteria in self.benchmark_criteria.items()
            },
            "benchmark_datasets": {
                dataset_id: {
                    "dataset_name": dataset.dataset_name,
                    "dataset_type": dataset.dataset_type,
                    "sample_count": dataset.sample_count,
                    "feature_count": dataset.feature_count,
                    "data_size_mb": dataset.data_size_mb,
                    "quality_score": dataset.quality_score
                }
                for dataset_id, dataset in self.benchmark_datasets.items()
            },
            "total_criteria": len(self.benchmark_criteria),
            "total_datasets": len(self.benchmark_datasets)
        }


# Singleton instance
_simulator_benchmarks: Optional[SimulatorBenchmarks] = None


def get_simulator_benchmarks() -> SimulatorBenchmarks:
    """Get or create singleton simulator benchmarks"""
    global _simulator_benchmarks
    if _simulator_benchmarks is None:
        _simulator_benchmarks = SimulatorBenchmarks()
    return _simulator_benchmarks


if __name__ == "__main__":
    # Example usage
    benchmarks = get_simulator_benchmarks()
    
    # Get benchmark criteria
    microct_criteria = benchmarks.get_benchmark_criteria("microct")
    print(f"MicroCT validation criteria: {microct_criteria}")
    
    # Get benchmark dataset
    pcl_dataset = benchmarks.get_benchmark_dataset("microct_pcl_001")
    print(f"PCL dataset: {pcl_dataset}")
    
    # Validate against benchmarks
    test_metrics = {
        "execution_time": 250.0,
        "memory_usage": 1800.0,
        "accuracy": 96.5,
        "precision": 92.0,
        "recall": 91.5,
        "f1_score": 0.92,
        "rmse": 4.2,
        "r_squared": 0.96,
        "bias": 3.8,
        "kec_accuracy": 87.0,
        "kec_error": 8.5
    }
    
    validation_results = benchmarks.validate_against_benchmarks("microct", test_metrics)
    print(f"Validation results: {validation_results}")
    
    # Get benchmark summary
    summary = benchmarks.get_benchmark_summary()
    print(f"Benchmark summary: {json.dumps(summary, indent=2)}")
