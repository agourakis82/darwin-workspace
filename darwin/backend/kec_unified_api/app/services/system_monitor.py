"""
Advanced System Monitoring for KEC Validation
Real-time monitoring of system performance, health, and KEC validation metrics
"""

import asyncio
import logging
import time
import psutil
import json
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False

logger = logging.getLogger(__name__)


@dataclass
class SystemMetrics:
    """System performance metrics"""
    timestamp: str
    cpu_percent: float
    memory_percent: float
    memory_used_mb: float
    memory_available_mb: float
    disk_usage_percent: float
    disk_free_gb: float
    network_io_bytes: int
    active_connections: int
    load_average: List[float]


@dataclass
class KECValidationMetrics:
    """KEC validation specific metrics"""
    timestamp: str
    total_validations: int
    successful_validations: int
    failed_validations: int
    average_validation_time_ms: float
    microct_validations: int
    scaffold_validations: int
    cfd_validations: int
    pbpk_validations: int
    statistical_analyses: int
    sensitivity_analyses: int
    benchmark_validations: int


@dataclass
class HealthStatus:
    """Overall system health status"""
    timestamp: str
    overall_status: str  # "healthy", "warning", "critical"
    system_health: str
    kec_validation_health: str
    api_health: str
    database_health: str
    issues: List[str]
    recommendations: List[str]


class SystemMonitor:
    """
    Advanced system monitoring for KEC validation system
    
    Features:
    - Real-time system metrics collection
    - KEC validation performance tracking
    - Health status monitoring
    - Alert system for critical issues
    - Performance optimization recommendations
    - Historical data storage and analysis
    """
    
    def __init__(self, monitoring_interval: int = 30):
        """
        Initialize system monitor
        
        Args:
            monitoring_interval: Monitoring interval in seconds
        """
        self.monitoring_interval = monitoring_interval
        self.is_monitoring = False
        self.monitoring_task = None
        
        # Metrics storage
        self.system_metrics_history: List[SystemMetrics] = []
        self.kec_metrics_history: List[KECValidationMetrics] = []
        self.health_history: List[HealthStatus] = []
        
        # Validation counters
        self.validation_counters = {
            'total': 0,
            'successful': 0,
            'failed': 0,
            'microct': 0,
            'scaffolds': 0,
            'cfd': 0,
            'pbpk': 0,
            'statistical': 0,
            'sensitivity': 0,
            'benchmarks': 0
        }
        
        # Performance tracking
        self.validation_times: List[float] = []
        self.max_history_size = 1000  # Keep last 1000 records
        
        # Alert thresholds
        self.thresholds = {
            'cpu_warning': 80.0,
            'cpu_critical': 95.0,
            'memory_warning': 85.0,
            'memory_critical': 95.0,
            'disk_warning': 90.0,
            'disk_critical': 95.0,
            'validation_time_warning': 5000.0,  # 5 seconds
            'validation_time_critical': 10000.0,  # 10 seconds
            'failure_rate_warning': 0.1,  # 10%
            'failure_rate_critical': 0.2  # 20%
        }
        
        logger.info("🔍 System Monitor initialized")
    
    async def start_monitoring(self):
        """Start system monitoring"""
        if self.is_monitoring:
            logger.warning("System monitoring already running")
            return
        
        self.is_monitoring = True
        self.monitoring_task = asyncio.create_task(self._monitoring_loop())
        logger.info("🔍 System monitoring started")
    
    async def stop_monitoring(self):
        """Stop system monitoring"""
        if not self.is_monitoring:
            return
        
        self.is_monitoring = False
        if self.monitoring_task:
            self.monitoring_task.cancel()
            try:
                await self.monitoring_task
            except asyncio.CancelledError:
                pass
        
        logger.info("🔍 System monitoring stopped")
    
    async def _monitoring_loop(self):
        """Main monitoring loop"""
        while self.is_monitoring:
            try:
                # Collect system metrics
                system_metrics = await self._collect_system_metrics()
                self.system_metrics_history.append(system_metrics)
                
                # Collect KEC validation metrics
                kec_metrics = await self._collect_kec_metrics()
                self.kec_metrics_history.append(kec_metrics)
                
                # Assess health status
                health_status = await self._assess_health_status()
                self.health_history.append(health_status)
                
                # Trim history to max size
                self._trim_history()
                
                # Log critical issues
                await self._check_alerts(health_status)
                
                await asyncio.sleep(self.monitoring_interval)
                
            except Exception as e:
                logger.error(f"Error in monitoring loop: {e}")
                await asyncio.sleep(self.monitoring_interval)
    
    async def _collect_system_metrics(self) -> SystemMetrics:
        """Collect system performance metrics"""
        try:
            # CPU and memory
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            
            # Disk usage
            disk = psutil.disk_usage('/')
            
            # Network I/O
            network = psutil.net_io_counters()
            
            # Load average (Unix-like systems)
            try:
                load_avg = list(psutil.getloadavg())
            except AttributeError:
                load_avg = [0.0, 0.0, 0.0]
            
            return SystemMetrics(
                timestamp=datetime.now(timezone.utc).isoformat(),
                cpu_percent=cpu_percent,
                memory_percent=memory.percent,
                memory_used_mb=memory.used / (1024 * 1024),
                memory_available_mb=memory.available / (1024 * 1024),
                disk_usage_percent=(disk.used / disk.total) * 100,
                disk_free_gb=disk.free / (1024 * 1024 * 1024),
                network_io_bytes=network.bytes_sent + network.bytes_recv,
                active_connections=len(psutil.net_connections()),
                load_average=load_avg
            )
        except Exception as e:
            logger.error(f"Error collecting system metrics: {e}")
            return SystemMetrics(
                timestamp=datetime.now(timezone.utc).isoformat(),
                cpu_percent=0.0,
                memory_percent=0.0,
                memory_used_mb=0.0,
                memory_available_mb=0.0,
                disk_usage_percent=0.0,
                disk_free_gb=0.0,
                network_io_bytes=0,
                active_connections=0,
                load_average=[0.0, 0.0, 0.0]
            )
    
    async def _collect_kec_metrics(self) -> KECValidationMetrics:
        """Collect KEC validation specific metrics"""
        try:
            # Calculate average validation time
            avg_time = 0.0
            if self.validation_times:
                avg_time = sum(self.validation_times) / len(self.validation_times)
            
            return KECValidationMetrics(
                timestamp=datetime.now(timezone.utc).isoformat(),
                total_validations=self.validation_counters['total'],
                successful_validations=self.validation_counters['successful'],
                failed_validations=self.validation_counters['failed'],
                average_validation_time_ms=avg_time,
                microct_validations=self.validation_counters['microct'],
                scaffold_validations=self.validation_counters['scaffolds'],
                cfd_validations=self.validation_counters['cfd'],
                pbpk_validations=self.validation_counters['pbpk'],
                statistical_analyses=self.validation_counters['statistical'],
                sensitivity_analyses=self.validation_counters['sensitivity'],
                benchmark_validations=self.validation_counters['benchmarks']
            )
        except Exception as e:
            logger.error(f"Error collecting KEC metrics: {e}")
            return KECValidationMetrics(
                timestamp=datetime.now(timezone.utc).isoformat(),
                total_validations=0,
                successful_validations=0,
                failed_validations=0,
                average_validation_time_ms=0.0,
                microct_validations=0,
                scaffold_validations=0,
                cfd_validations=0,
                pbpk_validations=0,
                statistical_analyses=0,
                sensitivity_analyses=0,
                benchmark_validations=0
            )
    
    async def _assess_health_status(self) -> HealthStatus:
        """Assess overall system health"""
        issues = []
        recommendations = []
        
        # Get latest metrics
        if not self.system_metrics_history:
            return HealthStatus(
                timestamp=datetime.now(timezone.utc).isoformat(),
                overall_status="unknown",
                system_health="unknown",
                kec_validation_health="unknown",
                api_health="unknown",
                database_health="unknown",
                issues=["No metrics available"],
                recommendations=["Start monitoring"]
            )
        
        latest_system = self.system_metrics_history[-1]
        latest_kec = self.kec_metrics_history[-1] if self.kec_metrics_history else None
        
        # Assess system health
        system_health = "healthy"
        if latest_system.cpu_percent > self.thresholds['cpu_critical']:
            system_health = "critical"
            issues.append(f"High CPU usage: {latest_system.cpu_percent:.1f}%")
            recommendations.append("Consider scaling or optimizing CPU-intensive operations")
        elif latest_system.cpu_percent > self.thresholds['cpu_warning']:
            system_health = "warning"
            issues.append(f"Elevated CPU usage: {latest_system.cpu_percent:.1f}%")
        
        if latest_system.memory_percent > self.thresholds['memory_critical']:
            system_health = "critical"
            issues.append(f"High memory usage: {latest_system.memory_percent:.1f}%")
            recommendations.append("Consider increasing memory or optimizing memory usage")
        elif latest_system.memory_percent > self.thresholds['memory_warning']:
            if system_health == "healthy":
                system_health = "warning"
            issues.append(f"Elevated memory usage: {latest_system.memory_percent:.1f}%")
        
        if latest_system.disk_usage_percent > self.thresholds['disk_critical']:
            system_health = "critical"
            issues.append(f"High disk usage: {latest_system.disk_usage_percent:.1f}%")
            recommendations.append("Free up disk space immediately")
        elif latest_system.disk_usage_percent > self.thresholds['disk_warning']:
            if system_health == "healthy":
                system_health = "warning"
            issues.append(f"Elevated disk usage: {latest_system.disk_usage_percent:.1f}%")
        
        # Assess KEC validation health
        kec_health = "healthy"
        if latest_kec:
            failure_rate = 0.0
            if latest_kec.total_validations > 0:
                failure_rate = latest_kec.failed_validations / latest_kec.total_validations
            
            if failure_rate > self.thresholds['failure_rate_critical']:
                kec_health = "critical"
                issues.append(f"High validation failure rate: {failure_rate:.1%}")
                recommendations.append("Investigate validation errors and improve error handling")
            elif failure_rate > self.thresholds['failure_rate_warning']:
                kec_health = "warning"
                issues.append(f"Elevated validation failure rate: {failure_rate:.1%}")
            
            if latest_kec.average_validation_time_ms > self.thresholds['validation_time_critical']:
                kec_health = "critical"
                issues.append(f"Slow validation times: {latest_kec.average_validation_time_ms:.1f}ms")
                recommendations.append("Optimize validation algorithms and consider caching")
            elif latest_kec.average_validation_time_ms > self.thresholds['validation_time_warning']:
                if kec_health == "healthy":
                    kec_health = "warning"
                issues.append(f"Slow validation times: {latest_kec.average_validation_time_ms:.1f}ms")
        
        # Determine overall status
        overall_status = "healthy"
        if system_health == "critical" or kec_health == "critical":
            overall_status = "critical"
        elif system_health == "warning" or kec_health == "warning":
            overall_status = "warning"
        
        return HealthStatus(
            timestamp=datetime.now(timezone.utc).isoformat(),
            overall_status=overall_status,
            system_health=system_health,
            kec_validation_health=kec_health,
            api_health="healthy",  # TODO: Implement API health checks
            database_health="healthy",  # TODO: Implement database health checks
            issues=issues,
            recommendations=recommendations
        )
    
    def _trim_history(self):
        """Trim history to max size"""
        if len(self.system_metrics_history) > self.max_history_size:
            self.system_metrics_history = self.system_metrics_history[-self.max_history_size:]
        
        if len(self.kec_metrics_history) > self.max_history_size:
            self.kec_metrics_history = self.kec_metrics_history[-self.max_history_size:]
        
        if len(self.health_history) > self.max_history_size:
            self.health_history = self.health_history[-self.max_history_size:]
        
        if len(self.validation_times) > self.max_history_size:
            self.validation_times = self.validation_times[-self.max_history_size:]
    
    async def _check_alerts(self, health_status: HealthStatus):
        """Check for critical alerts"""
        if health_status.overall_status == "critical":
            logger.critical(f"🚨 CRITICAL SYSTEM ALERT: {health_status.issues}")
        elif health_status.overall_status == "warning":
            logger.warning(f"⚠️ SYSTEM WARNING: {health_status.issues}")
    
    def record_validation(self, validation_type: str, success: bool, duration_ms: float):
        """Record a validation attempt"""
        self.validation_counters['total'] += 1
        if success:
            self.validation_counters['successful'] += 1
        else:
            self.validation_counters['failed'] += 1
        
        if validation_type in self.validation_counters:
            self.validation_counters[validation_type] += 1
        
        self.validation_times.append(duration_ms)
        
        logger.debug(f"Recorded validation: {validation_type}, success: {success}, duration: {duration_ms}ms")
    
    def get_current_metrics(self) -> Dict[str, Any]:
        """Get current system metrics"""
        if not self.system_metrics_history:
            return {"error": "No metrics available"}
        
        latest_system = self.system_metrics_history[-1]
        latest_kec = self.kec_metrics_history[-1] if self.kec_metrics_history else None
        latest_health = self.health_history[-1] if self.health_history else None
        
        return {
            "system_metrics": asdict(latest_system),
            "kec_metrics": asdict(latest_kec) if latest_kec else None,
            "health_status": asdict(latest_health) if latest_health else None,
            "monitoring_active": self.is_monitoring,
            "history_sizes": {
                "system_metrics": len(self.system_metrics_history),
                "kec_metrics": len(self.kec_metrics_history),
                "health_history": len(self.health_history)
            }
        }
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get performance summary"""
        if not self.kec_metrics_history:
            return {"error": "No KEC metrics available"}
        
        # Calculate statistics
        total_validations = self.validation_counters['total']
        success_rate = 0.0
        if total_validations > 0:
            success_rate = self.validation_counters['successful'] / total_validations
        
        avg_validation_time = 0.0
        if self.validation_times:
            avg_validation_time = sum(self.validation_times) / len(self.validation_times)
        
        # Get recent trends (last 10 measurements)
        recent_metrics = self.kec_metrics_history[-10:] if len(self.kec_metrics_history) >= 10 else self.kec_metrics_history
        
        return {
            "total_validations": total_validations,
            "success_rate": success_rate,
            "average_validation_time_ms": avg_validation_time,
            "validation_breakdown": {
                "microct": self.validation_counters['microct'],
                "scaffolds": self.validation_counters['scaffolds'],
                "cfd": self.validation_counters['cfd'],
                "pbpk": self.validation_counters['pbpk'],
                "statistical": self.validation_counters['statistical'],
                "sensitivity": self.validation_counters['sensitivity'],
                "benchmarks": self.validation_counters['benchmarks']
            },
            "recent_trends": [asdict(metric) for metric in recent_metrics],
            "thresholds": self.thresholds
        }


# Singleton instance
_system_monitor: Optional[SystemMonitor] = None


def get_system_monitor() -> SystemMonitor:
    """Get or create singleton system monitor"""
    global _system_monitor
    if _system_monitor is None:
        _system_monitor = SystemMonitor()
    return _system_monitor
