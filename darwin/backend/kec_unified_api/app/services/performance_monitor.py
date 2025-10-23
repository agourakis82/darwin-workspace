"""
Performance Monitoring System
Comprehensive performance monitoring and optimization

Features:
- Real-time performance metrics
- API endpoint monitoring
- Database query performance
- Memory and CPU usage tracking
- Custom metrics collection
- Performance alerts
- Historical data analysis
"""

import asyncio
import time
import psutil
import threading
from typing import Any, Dict, List, Optional, Callable, Union
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from collections import defaultdict, deque
import logging
import json
from functools import wraps

logger = logging.getLogger(__name__)


@dataclass
class PerformanceMetrics:
    """Performance metrics data structure"""
    timestamp: datetime
    cpu_percent: float
    memory_percent: float
    memory_used_mb: float
    memory_available_mb: float
    disk_usage_percent: float
    disk_free_gb: float
    network_sent_mb: float
    network_recv_mb: float
    active_connections: int
    active_threads: int
    gc_collections: int


@dataclass
class APIMetrics:
    """API endpoint performance metrics"""
    endpoint: str
    method: str
    total_requests: int
    successful_requests: int
    failed_requests: int
    average_response_time: float
    min_response_time: float
    max_response_time: float
    p95_response_time: float
    p99_response_time: float
    requests_per_second: float
    last_request_time: datetime


@dataclass
class DatabaseMetrics:
    """Database performance metrics"""
    total_queries: int
    successful_queries: int
    failed_queries: int
    average_query_time: float
    slow_queries: int
    cache_hit_rate: float
    active_connections: int
    connection_pool_size: int
    last_query_time: datetime


@dataclass
class Alert:
    """Performance alert"""
    alert_id: str
    alert_type: str
    severity: str  # low, medium, high, critical
    message: str
    timestamp: datetime
    metric_name: str
    metric_value: float
    threshold: float
    resolved: bool = False


class MetricsCollector:
    """System metrics collector"""
    
    def __init__(self):
        self.metrics_history: deque = deque(maxlen=1000)  # Keep last 1000 measurements
        self.api_metrics: Dict[str, APIMetrics] = {}
        self.db_metrics: Optional[DatabaseMetrics] = None
        self.custom_metrics: Dict[str, Any] = {}
        self._lock = threading.Lock()
        self._monitoring = False
        self._monitor_thread: Optional[threading.Thread] = None
    
    def start_monitoring(self, interval: int = 10):
        """Start continuous monitoring"""
        if self._monitoring:
            return
        
        self._monitoring = True
        self._monitor_thread = threading.Thread(
            target=self._monitor_loop,
            args=(interval,),
            daemon=True
        )
        self._monitor_thread.start()
        logger.info(f"Performance monitoring started with {interval}s interval")
    
    def stop_monitoring(self):
        """Stop monitoring"""
        self._monitoring = False
        if self._monitor_thread:
            self._monitor_thread.join(timeout=5)
        logger.info("Performance monitoring stopped")
    
    def _monitor_loop(self, interval: int):
        """Main monitoring loop"""
        while self._monitoring:
            try:
                metrics = self._collect_system_metrics()
                with self._lock:
                    self.metrics_history.append(metrics)
                time.sleep(interval)
            except Exception as e:
                logger.error(f"Error in monitoring loop: {e}")
                time.sleep(interval)
    
    def _collect_system_metrics(self) -> PerformanceMetrics:
        """Collect current system metrics"""
        # CPU and Memory
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        
        # Disk usage
        disk = psutil.disk_usage('/')
        
        # Network I/O
        network = psutil.net_io_counters()
        
        # Process information
        process = psutil.Process()
        active_threads = process.num_threads()
        
        # Garbage collection
        import gc
        gc_collections = sum(gc.get_stats())
        
        return PerformanceMetrics(
            timestamp=datetime.now(),
            cpu_percent=cpu_percent,
            memory_percent=memory.percent,
            memory_used_mb=memory.used / (1024 * 1024),
            memory_available_mb=memory.available / (1024 * 1024),
            disk_usage_percent=disk.percent,
            disk_free_gb=disk.free / (1024 * 1024 * 1024),
            network_sent_mb=network.bytes_sent / (1024 * 1024),
            network_recv_mb=network.bytes_recv / (1024 * 1024),
            active_connections=len(psutil.net_connections()),
            active_threads=active_threads,
            gc_collections=gc_collections
        )
    
    def record_api_request(self, endpoint: str, method: str, response_time: float, success: bool):
        """Record API request metrics"""
        key = f"{method}:{endpoint}"
        
        with self._lock:
            if key not in self.api_metrics:
                self.api_metrics[key] = APIMetrics(
                    endpoint=endpoint,
                    method=method,
                    total_requests=0,
                    successful_requests=0,
                    failed_requests=0,
                    average_response_time=0.0,
                    min_response_time=float('inf'),
                    max_response_time=0.0,
                    p95_response_time=0.0,
                    p99_response_time=0.0,
                    requests_per_second=0.0,
                    last_request_time=datetime.now()
                )
            
            metrics = self.api_metrics[key]
            metrics.total_requests += 1
            metrics.last_request_time = datetime.now()
            
            if success:
                metrics.successful_requests += 1
            else:
                metrics.failed_requests += 1
            
            # Update response time statistics
            metrics.min_response_time = min(metrics.min_response_time, response_time)
            metrics.max_response_time = max(metrics.max_response_time, response_time)
            
            # Calculate average response time
            total_time = metrics.average_response_time * (metrics.total_requests - 1) + response_time
            metrics.average_response_time = total_time / metrics.total_requests
    
    def update_database_metrics(self, db_metrics: DatabaseMetrics):
        """Update database performance metrics"""
        with self._lock:
            self.db_metrics = db_metrics
    
    def set_custom_metric(self, name: str, value: Any):
        """Set custom metric"""
        with self._lock:
            self.custom_metrics[name] = {
                'value': value,
                'timestamp': datetime.now()
            }
    
    def get_current_metrics(self) -> Dict[str, Any]:
        """Get current performance metrics"""
        with self._lock:
            current = self.metrics_history[-1] if self.metrics_history else None
            
            return {
                'system_metrics': asdict(current) if current else None,
                'api_metrics': {k: asdict(v) for k, v in self.api_metrics.items()},
                'database_metrics': asdict(self.db_metrics) if self.db_metrics else None,
                'custom_metrics': self.custom_metrics,
                'monitoring_active': self._monitoring
            }
    
    def get_historical_metrics(self, hours: int = 24) -> List[Dict[str, Any]]:
        """Get historical metrics for specified hours"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        with self._lock:
            return [
                asdict(metric) for metric in self.metrics_history
                if metric.timestamp >= cutoff_time
            ]


class PerformanceAlertManager:
    """Performance alert management system"""
    
    def __init__(self):
        self.alerts: List[Alert] = []
        self.alert_rules: Dict[str, Dict[str, Any]] = {}
        self._lock = threading.Lock()
        self._setup_default_rules()
    
    def _setup_default_rules(self):
        """Setup default alert rules"""
        self.alert_rules = {
            'cpu_high': {
                'metric': 'cpu_percent',
                'threshold': 80.0,
                'severity': 'high',
                'message': 'High CPU usage detected'
            },
            'memory_high': {
                'metric': 'memory_percent',
                'threshold': 85.0,
                'severity': 'high',
                'message': 'High memory usage detected'
            },
            'disk_full': {
                'metric': 'disk_usage_percent',
                'threshold': 90.0,
                'severity': 'critical',
                'message': 'Disk space critically low'
            },
            'slow_api': {
                'metric': 'average_response_time',
                'threshold': 5.0,
                'severity': 'medium',
                'message': 'Slow API response time'
            },
            'high_error_rate': {
                'metric': 'error_rate',
                'threshold': 0.1,
                'severity': 'high',
                'message': 'High API error rate'
            }
        }
    
    def add_alert_rule(self, rule_name: str, rule_config: Dict[str, Any]):
        """Add custom alert rule"""
        with self._lock:
            self.alert_rules[rule_name] = rule_config
    
    def check_alerts(self, metrics: Dict[str, Any]):
        """Check metrics against alert rules"""
        with self._lock:
            for rule_name, rule in self.alert_rules.items():
                metric_name = rule['metric']
                threshold = rule['threshold']
                severity = rule['severity']
                message = rule['message']
                
                # Get metric value
                metric_value = self._get_metric_value(metrics, metric_name)
                if metric_value is None:
                    continue
                
                # Check if threshold is exceeded
                if metric_value > threshold:
                    # Check if alert already exists and is unresolved
                    existing_alert = next(
                        (alert for alert in self.alerts 
                         if alert.alert_type == rule_name and not alert.resolved),
                        None
                    )
                    
                    if not existing_alert:
                        # Create new alert
                        alert = Alert(
                            alert_id=f"{rule_name}_{int(time.time())}",
                            alert_type=rule_name,
                            severity=severity,
                            message=message,
                            timestamp=datetime.now(),
                            metric_name=metric_name,
                            metric_value=metric_value,
                            threshold=threshold
                        )
                        self.alerts.append(alert)
                        logger.warning(f"Performance alert: {message} (Value: {metric_value}, Threshold: {threshold})")
                else:
                    # Resolve existing alert if it exists
                    existing_alert = next(
                        (alert for alert in self.alerts 
                         if alert.alert_type == rule_name and not alert.resolved),
                        None
                    )
                    if existing_alert:
                        existing_alert.resolved = True
                        logger.info(f"Performance alert resolved: {message}")
    
    def _get_metric_value(self, metrics: Dict[str, Any], metric_name: str) -> Optional[float]:
        """Extract metric value from metrics dictionary"""
        try:
            # Handle nested metrics
            if '.' in metric_name:
                parts = metric_name.split('.')
                value = metrics
                for part in parts:
                    value = value[part]
                return float(value)
            else:
                return float(metrics.get(metric_name, 0))
        except (KeyError, TypeError, ValueError):
            return None
    
    def get_active_alerts(self) -> List[Alert]:
        """Get all active (unresolved) alerts"""
        with self._lock:
            return [alert for alert in self.alerts if not alert.resolved]
    
    def get_all_alerts(self, hours: int = 24) -> List[Alert]:
        """Get all alerts from specified hours"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        with self._lock:
            return [
                alert for alert in self.alerts
                if alert.timestamp >= cutoff_time
            ]
    
    def resolve_alert(self, alert_id: str):
        """Manually resolve an alert"""
        with self._lock:
            for alert in self.alerts:
                if alert.alert_id == alert_id:
                    alert.resolved = True
                    logger.info(f"Alert {alert_id} manually resolved")
                    break


class PerformanceOptimizer:
    """Performance optimization recommendations"""
    
    def __init__(self, metrics_collector: MetricsCollector):
        self.metrics_collector = metrics_collector
        self.optimization_history: List[Dict[str, Any]] = []
    
    def analyze_performance(self) -> Dict[str, Any]:
        """Analyze current performance and provide recommendations"""
        current_metrics = self.metrics_collector.get_current_metrics()
        recommendations = []
        
        # System metrics analysis
        system_metrics = current_metrics.get('system_metrics')
        if system_metrics:
            # CPU analysis
            if system_metrics['cpu_percent'] > 70:
                recommendations.append({
                    'type': 'cpu_optimization',
                    'severity': 'medium',
                    'message': 'Consider optimizing CPU-intensive operations or scaling horizontally',
                    'current_value': system_metrics['cpu_percent'],
                    'threshold': 70
                })
            
            # Memory analysis
            if system_metrics['memory_percent'] > 80:
                recommendations.append({
                    'type': 'memory_optimization',
                    'severity': 'high',
                    'message': 'High memory usage detected. Consider memory optimization or scaling',
                    'current_value': system_metrics['memory_percent'],
                    'threshold': 80
                })
            
            # Disk analysis
            if system_metrics['disk_usage_percent'] > 85:
                recommendations.append({
                    'type': 'disk_optimization',
                    'severity': 'high',
                    'message': 'Disk space running low. Consider cleanup or storage expansion',
                    'current_value': system_metrics['disk_usage_percent'],
                    'threshold': 85
                })
        
        # API metrics analysis
        api_metrics = current_metrics.get('api_metrics', {})
        for endpoint, metrics in api_metrics.items():
            if metrics['average_response_time'] > 2.0:
                recommendations.append({
                    'type': 'api_optimization',
                    'severity': 'medium',
                    'message': f'Slow API endpoint: {endpoint}',
                    'current_value': metrics['average_response_time'],
                    'threshold': 2.0,
                    'endpoint': endpoint
                })
            
            error_rate = metrics['failed_requests'] / metrics['total_requests'] if metrics['total_requests'] > 0 else 0
            if error_rate > 0.05:
                recommendations.append({
                    'type': 'api_reliability',
                    'severity': 'high',
                    'message': f'High error rate for endpoint: {endpoint}',
                    'current_value': error_rate,
                    'threshold': 0.05,
                    'endpoint': endpoint
                })
        
        # Database metrics analysis
        db_metrics = current_metrics.get('database_metrics')
        if db_metrics:
            if db_metrics['average_query_time'] > 1.0:
                recommendations.append({
                    'type': 'database_optimization',
                    'severity': 'medium',
                    'message': 'Slow database queries detected. Consider query optimization or indexing',
                    'current_value': db_metrics['average_query_time'],
                    'threshold': 1.0
                })
            
            if db_metrics['cache_hit_rate'] < 0.8:
                recommendations.append({
                    'type': 'cache_optimization',
                    'severity': 'low',
                    'message': 'Low cache hit rate. Consider cache optimization',
                    'current_value': db_metrics['cache_hit_rate'],
                    'threshold': 0.8
                })
        
        analysis_result = {
            'timestamp': datetime.now(),
            'recommendations': recommendations,
            'total_recommendations': len(recommendations),
            'critical_recommendations': len([r for r in recommendations if r['severity'] == 'critical']),
            'high_recommendations': len([r for r in recommendations if r['severity'] == 'high']),
            'medium_recommendations': len([r for r in recommendations if r['severity'] == 'medium']),
            'low_recommendations': len([r for r in recommendations if r['severity'] == 'low'])
        }
        
        self.optimization_history.append(analysis_result)
        return analysis_result
    
    def get_optimization_history(self, hours: int = 24) -> List[Dict[str, Any]]:
        """Get optimization analysis history"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        return [
            analysis for analysis in self.optimization_history
            if analysis['timestamp'] >= cutoff_time
        ]


# Global performance monitoring instance
_performance_monitor: Optional['PerformanceMonitor'] = None


class PerformanceMonitor:
    """Main performance monitoring class"""
    
    def __init__(self):
        self.metrics_collector = MetricsCollector()
        self.alert_manager = PerformanceAlertManager()
        self.optimizer = PerformanceOptimizer(self.metrics_collector)
        self._monitoring = False
    
    def start_monitoring(self, interval: int = 10):
        """Start performance monitoring"""
        self.metrics_collector.start_monitoring(interval)
        self._monitoring = True
        logger.info("Performance monitoring started")
    
    def stop_monitoring(self):
        """Stop performance monitoring"""
        self.metrics_collector.stop_monitoring()
        self._monitoring = False
        logger.info("Performance monitoring stopped")
    
    def record_api_request(self, endpoint: str, method: str, response_time: float, success: bool):
        """Record API request metrics"""
        self.metrics_collector.record_api_request(endpoint, method, response_time, success)
    
    def update_database_metrics(self, db_metrics: DatabaseMetrics):
        """Update database metrics"""
        self.metrics_collector.update_database_metrics(db_metrics)
    
    def set_custom_metric(self, name: str, value: Any):
        """Set custom metric"""
        self.metrics_collector.set_custom_metric(name, value)
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get comprehensive performance summary"""
        current_metrics = self.metrics_collector.get_current_metrics()
        active_alerts = self.alert_manager.get_active_alerts()
        optimization_analysis = self.optimizer.analyze_performance()
        
        return {
            'timestamp': datetime.now(),
            'monitoring_active': self._monitoring,
            'current_metrics': current_metrics,
            'active_alerts': [asdict(alert) for alert in active_alerts],
            'optimization_analysis': optimization_analysis,
            'summary': {
                'total_alerts': len(active_alerts),
                'critical_alerts': len([a for a in active_alerts if a.severity == 'critical']),
                'high_alerts': len([a for a in active_alerts if a.severity == 'high']),
                'recommendations': optimization_analysis['total_recommendations']
            }
        }
    
    def get_historical_data(self, hours: int = 24) -> Dict[str, Any]:
        """Get historical performance data"""
        return {
            'system_metrics': self.metrics_collector.get_historical_metrics(hours),
            'alerts': [asdict(alert) for alert in self.alert_manager.get_all_alerts(hours)],
            'optimization_history': self.optimizer.get_optimization_history(hours)
        }


def get_performance_monitor() -> PerformanceMonitor:
    """Get global performance monitor instance"""
    global _performance_monitor
    if _performance_monitor is None:
        _performance_monitor = PerformanceMonitor()
    return _performance_monitor


def monitor_api_performance(endpoint: str = None):
    """Decorator for monitoring API endpoint performance"""
    def decorator(func):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            monitor = get_performance_monitor()
            start_time = time.time()
            success = True
            
            try:
                result = await func(*args, **kwargs)
                return result
            except Exception as e:
                success = False
                raise
            finally:
                response_time = time.time() - start_time
                endpoint_name = endpoint or func.__name__
                monitor.record_api_request(endpoint_name, "POST", response_time, success)
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            monitor = get_performance_monitor()
            start_time = time.time()
            success = True
            
            try:
                result = func(*args, **kwargs)
                return result
            except Exception as e:
                success = False
                raise
            finally:
                response_time = time.time() - start_time
                endpoint_name = endpoint or func.__name__
                monitor.record_api_request(endpoint_name, "GET", response_time, success)
        
        return async_wrapper if asyncio.iscoroutinefunction(func) else sync_wrapper
    return decorator


if __name__ == "__main__":
    # Test performance monitoring
    def test_performance_monitor():
        monitor = PerformanceMonitor()
        monitor.start_monitoring(interval=5)
        
        # Simulate some activity
        time.sleep(10)
        
        # Get performance summary
        summary = monitor.get_performance_summary()
        print(f"Performance summary: {json.dumps(summary, indent=2, default=str)}")
        
        monitor.stop_monitoring()
    
    test_performance_monitor()
