"""
Health Check API Router

Provides health checks for:
- Plugin status
- Hugging Face services (TEI/TGI)
- Dependencies
- System resources
"""
from fastapi import APIRouter, HTTPException
from pathlib import Path
from typing import Dict, Any
import sys
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("")
async def health_check() -> Dict[str, Any]:
    """
    Main health check endpoint.
    
    Returns:
        {
            'status': 'ok'|'degraded'|'error',
            'plugin': 'biomaterials',
            'version': '1.0.0',
            'checks': {
                'config': {...},
                'dependencies': {...},
                'hf_services': {...}
            }
        }
    """
    checks = {}
    
    # Config check
    checks['config'] = _check_config()
    
    # Dependencies
    checks['dependencies'] = _check_dependencies()
    
    # Determine overall status
    all_ok = all(
        check.get('status') == 'ok'
        for check in checks.values()
    )
    
    status = 'ok' if all_ok else 'degraded'
    
    return {
        'status': status,
        'plugin': 'biomaterials',
        'version': '1.0.0',
        'checks': checks
    }


@router.get("/hf")
async def health_check_hf() -> Dict[str, Any]:
    """
    Hugging Face services health check.
    
    Returns:
        {
            'enabled': bool,
            'tei': {'status': 'ok'|'error'|'disabled', 'latency_ms': float},
            'tgi': {...},
            'seg3d': {...}
        }
    """
    try:
        from ..services.hf_adapter import HuggingFaceAdapter
        
        hf = HuggingFaceAdapter()
        health = hf.health_check()
        
        return {
            'enabled': hf.cfg.get('enabled', False),
            **health
        }
        
    except Exception as e:
        logger.error(f"HF health check failed: {e}")
        return {
            'enabled': False,
            'error': str(e),
            'tei': {'status': 'unknown'},
            'tgi': {'status': 'unknown'},
            'seg3d': {'status': 'unknown'}
        }


@router.get("/config")
async def health_check_config() -> Dict[str, Any]:
    """
    Configuration files health check.
    
    Returns:
        {
            'kec_config': {'exists': bool, 'valid': bool},
            'kec_targets': {...},
            'hf': {...}
        }
    """
    return _check_config()


@router.get("/dependencies")
async def health_check_dependencies() -> Dict[str, Any]:
    """
    Python dependencies health check.
    
    Returns:
        {
            'python_version': str,
            'packages': {
                'networkx': {'installed': bool, 'version': str},
                'numpy': {...},
                ...
            }
        }
    """
    return _check_dependencies()


def _check_config() -> Dict[str, Any]:
    """Check configuration files."""
    config_dir = Path(__file__).parent.parent / "config"
    
    results = {
        'status': 'ok',
        'config_dir': str(config_dir),
        'files': {}
    }
    
    for config_file in ['kec_config.yaml', 'kec_targets.yaml', 'hf.yaml']:
        config_path = config_dir / config_file
        
        file_status = {
            'exists': config_path.exists(),
            'valid': False,
            'size_bytes': 0
        }
        
        if config_path.exists():
            try:
                import yaml
                with open(config_path) as f:
                    yaml.safe_load(f)
                file_status['valid'] = True
                file_status['size_bytes'] = config_path.stat().st_size
            except Exception as e:
                file_status['error'] = str(e)
                results['status'] = 'degraded'
        else:
            results['status'] = 'degraded'
        
        results['files'][config_file] = file_status
    
    return results


def _check_dependencies() -> Dict[str, Any]:
    """Check Python dependencies."""
    results = {
        'status': 'ok',
        'python_version': f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
        'packages': {}
    }
    
    required_packages = [
        'networkx',
        'numpy',
        'scipy',
        'yaml',
        'httpx',
        'fastapi',
        'pydantic'
    ]
    
    optional_packages = [
        'porespy',
        'openpnm',
        'GraphRicciCurvature',
        'streamlit',
        'scikit-image',
        'tifffile',
        'pyvista'
    ]
    
    # Check required
    for pkg in required_packages:
        try:
            module = __import__(pkg)
            version = getattr(module, '__version__', 'unknown')
            results['packages'][pkg] = {
                'installed': True,
                'version': version,
                'required': True
            }
        except ImportError:
            results['packages'][pkg] = {
                'installed': False,
                'required': True,
                'error': 'Missing required package'
            }
            results['status'] = 'error'
    
    # Check optional
    for pkg in optional_packages:
        try:
            module = __import__(pkg)
            version = getattr(module, '__version__', 'unknown')
            results['packages'][pkg] = {
                'installed': True,
                'version': version,
                'required': False
            }
        except ImportError:
            results['packages'][pkg] = {
                'installed': False,
                'required': False
            }
    
    return results

