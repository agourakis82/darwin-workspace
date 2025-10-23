"""
Reproducible Logger for Scientific Agents
Log experiments with complete reproducibility information
"""

import logging
import json
import hashlib
import subprocess
import sys
import platform
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime, timezone
import os

from .models import ExperimentPlan, ExecutionResult, Environment

logger = logging.getLogger(__name__)


class ReproducibleLogger:
    """
    Log experiments with complete reproducibility information.
    
    Captures:
    - Complete environment snapshot
    - Code versions and dependencies
    - Random seeds and parameters
    - Data provenance
    - Generated artifacts
    """
    
    def __init__(self, storage_path: Path):
        """
        Initialize reproducible logger.
        
        Args:
            storage_path: Path to store experiment logs
        """
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        # Create subdirectories
        (self.storage_path / "experiments").mkdir(exist_ok=True)
        (self.storage_path / "artifacts").mkdir(exist_ok=True)
        (self.storage_path / "environments").mkdir(exist_ok=True)
        
        logger.info(f"📝 Reproducible Logger initialized at {self.storage_path}")
    
    async def log_experiment(
        self,
        experiment: ExperimentPlan,
        environment: Environment,
        results: ExecutionResult
    ) -> str:
        """
        Log experiment with all information needed for reproduction.
        
        Args:
            experiment: Experiment plan
            environment: Environment snapshot
            results: Execution results
            
        Returns:
            Experiment ID for future reference
        """
        exp_id = self._generate_experiment_id(experiment)
        
        # Capture complete environment
        env_snapshot = await self._capture_environment(environment)
        
        # Create comprehensive log entry
        log_entry = {
            "experiment_id": exp_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "hypothesis": {
                "id": experiment.hypothesis_id,
                "statement": "N/A",  # Would be filled from hypothesis object
                "version": "1.0"
            },
            "experiment": {
                "id": experiment.id,
                "type": experiment.experiment_type,
                "executor_type": experiment.executor_type,
                "task": experiment.task,
                "parameters": experiment.parameters,
                "expected_duration": experiment.expected_duration,
                "expected_cost": experiment.expected_cost,
                "success_criteria": experiment.success_criteria
            },
            "environment": env_snapshot,
            "results": {
                "success": results.success,
                "duration_seconds": results.duration_seconds,
                "cost": results.cost,
                "metrics": results.metrics,
                "raw_results": results.results,
                "error_message": results.error_message,
                "artifacts": results.artifacts,
                "executed_at": results.executed_at.isoformat()
            },
            "reproducibility": {
                "code_hash": self._get_code_hash(),
                "data_provenance": self._get_data_provenance(experiment),
                "random_seeds": self._get_random_seeds(experiment),
                "dependencies_hash": self._get_dependencies_hash()
            },
            "metadata": {
                "logger_version": "1.0.0",
                "storage_path": str(self.storage_path),
                "log_format_version": "1.0"
            }
        }
        
        # Save to disk
        log_file = self.storage_path / "experiments" / f"{exp_id}.json"
        with open(log_file, 'w') as f:
            json.dump(log_entry, f, indent=2, default=str)
        
        # Save environment snapshot
        env_file = self.storage_path / "environments" / f"{exp_id}_env.json"
        with open(env_file, 'w') as f:
            json.dump(env_snapshot, f, indent=2, default=str)
        
        # Copy artifacts if any
        if results.artifacts:
            await self._copy_artifacts(exp_id, results.artifacts)
        
        logger.info(f"📝 Logged experiment {exp_id} with complete reproducibility info")
        return exp_id
    
    def _generate_experiment_id(self, experiment: ExperimentPlan) -> str:
        """Generate unique experiment ID"""
        # Create hash from experiment details
        content = f"{experiment.id}_{experiment.hypothesis_id}_{experiment.experiment_type}_{datetime.now().timestamp()}"
        hash_obj = hashlib.md5(content.encode())
        return f"exp_{hash_obj.hexdigest()[:12]}"
    
    async def _capture_environment(self, environment: Environment) -> Dict[str, Any]:
        """Capture complete environment snapshot"""
        env_snapshot = {
            "python_version": environment.python_version,
            "dependencies": environment.dependencies,
            "git_commit": environment.git_commit,
            "seed": environment.seed,
            "system_info": environment.system_info,
            "captured_at": environment.captured_at.isoformat(),
            "additional_info": {
                "platform": platform.platform(),
                "architecture": platform.architecture(),
                "processor": platform.processor(),
                "python_executable": sys.executable,
                "working_directory": os.getcwd(),
                "environment_variables": self._get_relevant_env_vars(),
                "installed_packages": await self._get_installed_packages(),
                "git_status": await self._get_git_status(),
                "disk_usage": self._get_disk_usage(),
                "memory_info": self._get_memory_info()
            }
        }
        
        return env_snapshot
    
    def _get_relevant_env_vars(self) -> Dict[str, str]:
        """Get relevant environment variables"""
        relevant_vars = [
            'PATH', 'PYTHONPATH', 'LD_LIBRARY_PATH', 'CUDA_VISIBLE_DEVICES',
            'OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMBA_NUM_THREADS',
            'TF_CPP_MIN_LOG_LEVEL', 'PYTORCH_CUDA_ALLOC_CONF'
        ]
        
        return {var: os.environ.get(var, '') for var in relevant_vars if os.environ.get(var)}
    
    async def _get_installed_packages(self) -> Dict[str, str]:
        """Get installed package versions"""
        try:
            result = subprocess.run([sys.executable, '-m', 'pip', 'list', '--format=json'], 
                                  capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                packages = json.loads(result.stdout)
                return {pkg['name']: pkg['version'] for pkg in packages}
        except Exception as e:
            logger.warning(f"⚠️ Failed to get installed packages: {e}")
        
        return {}
    
    async def _get_git_status(self) -> Dict[str, Any]:
        """Get git repository status"""
        try:
            # Get current commit
            commit_result = subprocess.run(['git', 'rev-parse', 'HEAD'], 
                                         capture_output=True, text=True, timeout=10)
            current_commit = commit_result.stdout.strip() if commit_result.returncode == 0 else "unknown"
            
            # Get branch
            branch_result = subprocess.run(['git', 'branch', '--show-current'], 
                                         capture_output=True, text=True, timeout=10)
            current_branch = branch_result.stdout.strip() if branch_result.returncode == 0 else "unknown"
            
            # Get status
            status_result = subprocess.run(['git', 'status', '--porcelain'], 
                                         capture_output=True, text=True, timeout=10)
            status = status_result.stdout.strip() if status_result.returncode == 0 else ""
            
            return {
                "commit": current_commit,
                "branch": current_branch,
                "status": status,
                "has_uncommitted_changes": bool(status)
            }
        except Exception as e:
            logger.warning(f"⚠️ Failed to get git status: {e}")
            return {"error": str(e)}
    
    def _get_disk_usage(self) -> Dict[str, Any]:
        """Get disk usage information"""
        try:
            import shutil
            total, used, free = shutil.disk_usage(self.storage_path)
            return {
                "total_gb": total / (1024**3),
                "used_gb": used / (1024**3),
                "free_gb": free / (1024**3),
                "usage_percent": (used / total) * 100
            }
        except Exception as e:
            logger.warning(f"⚠️ Failed to get disk usage: {e}")
            return {"error": str(e)}
    
    def _get_memory_info(self) -> Dict[str, Any]:
        """Get memory information"""
        try:
            import psutil
            memory = psutil.virtual_memory()
            return {
                "total_gb": memory.total / (1024**3),
                "available_gb": memory.available / (1024**3),
                "used_gb": memory.used / (1024**3),
                "usage_percent": memory.percent
            }
        except ImportError:
            return {"error": "psutil not available"}
        except Exception as e:
            logger.warning(f"⚠️ Failed to get memory info: {e}")
            return {"error": str(e)}
    
    def _get_code_hash(self) -> str:
        """Get hash of current code state"""
        try:
            # Get git commit hash as code identifier
            result = subprocess.run(['git', 'rev-parse', 'HEAD'], 
                                  capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                return result.stdout.strip()
        except Exception:
            pass
        
        # Fallback: hash of current directory
        try:
            import hashlib
            hash_obj = hashlib.md5()
            for root, dirs, files in os.walk('.'):
                for file in files:
                    if file.endswith('.py'):
                        filepath = os.path.join(root, file)
                        try:
                            with open(filepath, 'rb') as f:
                                hash_obj.update(f.read())
                        except Exception:
                            continue
            return hash_obj.hexdigest()
        except Exception:
            return "unknown"
    
    def _get_data_provenance(self, experiment: ExperimentPlan) -> Dict[str, Any]:
        """Get data provenance information"""
        provenance = {
            "data_sources": experiment.task.get('data_sources', []),
            "preprocessing_steps": experiment.task.get('preprocessing', []),
            "data_version": experiment.task.get('data_version', 'unknown'),
            "data_hash": self._get_data_hash(experiment)
        }
        
        return provenance
    
    def _get_data_hash(self, experiment: ExperimentPlan) -> str:
        """Get hash of input data"""
        # This would hash the actual data files
        # For now, return a placeholder
        data_sources = experiment.task.get('data_sources', [])
        if data_sources:
            return hashlib.md5(str(data_sources).encode()).hexdigest()
        return "no_data"
    
    def _get_random_seeds(self, experiment: ExperimentPlan) -> Dict[str, Any]:
        """Get random seeds used in experiment"""
        seeds = {
            "experiment_seed": experiment.parameters.get('random_seed'),
            "numpy_seed": experiment.parameters.get('numpy_seed'),
            "torch_seed": experiment.parameters.get('torch_seed'),
            "python_seed": experiment.parameters.get('python_seed')
        }
        
        # Remove None values
        return {k: v for k, v in seeds.items() if v is not None}
    
    def _get_dependencies_hash(self) -> str:
        """Get hash of dependencies"""
        try:
            result = subprocess.run([sys.executable, '-m', 'pip', 'freeze'], 
                                  capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                return hashlib.md5(result.stdout.encode()).hexdigest()
        except Exception:
            pass
        
        return "unknown"
    
    async def _copy_artifacts(self, exp_id: str, artifacts: Dict[str, str]):
        """Copy experiment artifacts to storage"""
        artifact_dir = self.storage_path / "artifacts" / exp_id
        artifact_dir.mkdir(exist_ok=True)
        
        for artifact_type, artifact_path in artifacts.items():
            try:
                source_path = Path(artifact_path)
                if source_path.exists():
                    dest_path = artifact_dir / f"{artifact_type}_{source_path.name}"
                    
                    if source_path.is_file():
                        import shutil
                        shutil.copy2(source_path, dest_path)
                    elif source_path.is_dir():
                        import shutil
                        shutil.copytree(source_path, dest_path)
                    
                    logger.info(f"📁 Copied artifact {artifact_type} to {dest_path}")
            except Exception as e:
                logger.warning(f"⚠️ Failed to copy artifact {artifact_type}: {e}")
    
    async def get_experiment_log(self, exp_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve experiment log by ID"""
        log_file = self.storage_path / "experiments" / f"{exp_id}.json"
        
        if log_file.exists():
            try:
                with open(log_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"❌ Failed to read experiment log {exp_id}: {e}")
        
        return None
    
    async def list_experiments(
        self,
        hypothesis_id: Optional[str] = None,
        experiment_type: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """List experiments with optional filters"""
        experiments = []
        exp_dir = self.storage_path / "experiments"
        
        if not exp_dir.exists():
            return experiments
        
        for log_file in exp_dir.glob("*.json"):
            try:
                with open(log_file, 'r') as f:
                    exp_data = json.load(f)
                
                # Apply filters
                if hypothesis_id and exp_data.get('hypothesis', {}).get('id') != hypothesis_id:
                    continue
                
                if experiment_type and exp_data.get('experiment', {}).get('type') != experiment_type:
                    continue
                
                experiments.append(exp_data)
                
                if len(experiments) >= limit:
                    break
                    
            except Exception as e:
                logger.warning(f"⚠️ Failed to read experiment log {log_file}: {e}")
        
        # Sort by timestamp
        experiments.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
        return experiments
    
    async def reproduce_experiment(
        self,
        exp_id: str,
        variations: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Attempt to reproduce a past experiment.
        
        Args:
            exp_id: Experiment ID to reproduce
            variations: Optional parameter variations
            
        Returns:
            Reproduction report
        """
        # Load original experiment
        original_log = await self.get_experiment_log(exp_id)
        if not original_log:
            return {"error": f"Experiment {exp_id} not found"}
        
        reproduction_report = {
            "original_experiment_id": exp_id,
            "reproduction_id": f"repro_{exp_id}_{datetime.now().timestamp()}",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "variations": variations or {},
            "reproduction_status": "attempted",
            "environment_comparison": {},
            "results_comparison": {},
            "reproducibility_score": 0.0
        }
        
        # Compare environments
        current_env = await self._capture_environment(Environment(
            python_version=sys.version,
            dependencies={},
            git_commit="current",
            seed=42,
            system_info={}
        ))
        
        original_env = original_log.get('environment', {})
        reproduction_report["environment_comparison"] = self._compare_environments(
            original_env, current_env
        )
        
        # Check reproducibility factors
        reproducibility_factors = []
        
        # Check Python version compatibility
        if original_env.get('python_version') == current_env.get('python_version'):
            reproducibility_factors.append(1.0)
        else:
            reproducibility_factors.append(0.5)
        
        # Check dependencies
        original_deps = original_env.get('dependencies', {})
        current_deps = current_env.get('dependencies', {})
        dep_compatibility = self._check_dependency_compatibility(original_deps, current_deps)
        reproducibility_factors.append(dep_compatibility)
        
        # Check git commit
        if original_env.get('git_commit') == current_env.get('git_commit'):
            reproducibility_factors.append(1.0)
        else:
            reproducibility_factors.append(0.3)
        
        # Calculate overall reproducibility score
        reproduction_report["reproducibility_score"] = sum(reproducibility_factors) / len(reproducibility_factors)
        
        # Determine reproduction status
        if reproduction_report["reproducibility_score"] > 0.8:
            reproduction_report["reproduction_status"] = "highly_reproducible"
        elif reproduction_report["reproducibility_score"] > 0.6:
            reproduction_report["reproduction_status"] = "moderately_reproducible"
        else:
            reproduction_report["reproduction_status"] = "low_reproducibility"
        
        logger.info(f"🔄 Reproduction analysis for {exp_id}: {reproduction_report['reproduction_status']}")
        return reproduction_report
    
    def _compare_environments(self, original: Dict, current: Dict) -> Dict[str, Any]:
        """Compare original and current environments"""
        comparison = {
            "python_version": {
                "original": original.get('python_version'),
                "current": current.get('python_version'),
                "compatible": original.get('python_version') == current.get('python_version')
            },
            "git_commit": {
                "original": original.get('git_commit'),
                "current": current.get('git_commit'),
                "same": original.get('git_commit') == current.get('git_commit')
            },
            "dependencies": self._compare_dependencies(
                original.get('dependencies', {}),
                current.get('dependencies', {})
            )
        }
        
        return comparison
    
    def _compare_dependencies(self, original: Dict, current: Dict) -> Dict[str, Any]:
        """Compare dependency versions"""
        common_packages = set(original.keys()) & set(current.keys())
        different_versions = []
        missing_packages = []
        new_packages = []
        
        for package in common_packages:
            if original[package] != current[package]:
                different_versions.append({
                    "package": package,
                    "original": original[package],
                    "current": current[package]
                })
        
        missing_packages = list(set(original.keys()) - set(current.keys()))
        new_packages = list(set(current.keys()) - set(original.keys()))
        
        return {
            "common_packages": len(common_packages),
            "different_versions": different_versions,
            "missing_packages": missing_packages,
            "new_packages": new_packages,
            "compatibility_score": len(common_packages) / max(len(original), 1)
        }
    
    def _check_dependency_compatibility(self, original: Dict, current: Dict) -> float:
        """Check dependency compatibility score"""
        if not original:
            return 1.0  # No original dependencies to compare
        
        compatible_count = 0
        total_count = len(original)
        
        for package, version in original.items():
            if package in current:
                # Simple version comparison (in practice, use proper version parsing)
                if version == current[package]:
                    compatible_count += 1
                else:
                    # Check if versions are compatible (simplified)
                    compatible_count += 0.5
        
        return compatible_count / total_count if total_count > 0 else 1.0
    
    def get_storage_stats(self) -> Dict[str, Any]:
        """Get storage statistics"""
        exp_dir = self.storage_path / "experiments"
        artifact_dir = self.storage_path / "artifacts"
        env_dir = self.storage_path / "environments"
        
        stats = {
            "total_experiments": len(list(exp_dir.glob("*.json"))) if exp_dir.exists() else 0,
            "total_artifacts": len(list(artifact_dir.iterdir())) if artifact_dir.exists() else 0,
            "total_environments": len(list(env_dir.glob("*.json"))) if env_dir.exists() else 0,
            "storage_path": str(self.storage_path),
            "disk_usage": self._get_disk_usage()
        }
        
        return stats
