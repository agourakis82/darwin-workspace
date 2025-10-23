"""
Hugging Face Adapter - Single point of access to TEI/TGI/Endpoints.

Local-first policy: all operations have fallbacks, never required.
"""
import os
import time
import httpx
from typing import List, Dict, Any, Optional
from pathlib import Path
import yaml
import logging

logger = logging.getLogger(__name__)


class HuggingFaceAdapter:
    """Adapter for TEI (embeddings), TGI (LLM) and Inference Endpoints."""
    
    def __init__(self, config_path: Optional[Path] = None):
        if config_path is None:
            config_path = Path(__file__).parent.parent / "config" / "hf.yaml"
        
        with open(config_path) as f:
            self.cfg = yaml.safe_load(f)
        
        # Expand environment variables
        self.token = os.getenv("HF_TOKEN", "")
        
        if self.cfg.get("tei", {}).get("url"):
            self.cfg["tei"]["url"] = os.path.expandvars(self.cfg["tei"]["url"])
        
        if self.cfg.get("tgi", {}).get("url"):
            self.cfg["tgi"]["url"] = os.path.expandvars(self.cfg["tgi"]["url"])
        
        if self.cfg.get("inference_endpoints", {}).get("segmentation3d", {}).get("url"):
            self.cfg["inference_endpoints"]["segmentation3d"]["url"] = os.path.expandvars(
                self.cfg["inference_endpoints"]["segmentation3d"]["url"]
            )
        
        self.headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}
        
        logger.info(f"HuggingFaceAdapter initialized (enabled={self.cfg.get('enabled', False)})")
    
    def is_enabled(self, service: str) -> bool:
        """Check if service is enabled (tei/tgi/segmentation3d)."""
        if not self.cfg.get("enabled"):
            return False
        
        if service == "tei":
            return self.cfg.get("tei", {}).get("enabled", False)
        elif service == "tgi":
            return self.cfg.get("tgi", {}).get("enabled", False)
        elif service == "segmentation3d":
            return self.cfg.get("inference_endpoints", {}).get("segmentation3d", {}).get("enabled", False)
        
        return False
    
    def tei_embed(self, texts: List[str]) -> List[List[float]]:
        """
        Embed texts using TEI endpoint.
        
        Args:
            texts: List of text strings
            
        Returns:
            List of embeddings (float arrays)
            
        Raises:
            RuntimeError: If TEI disabled or request fails
        """
        if not self.is_enabled("tei"):
            raise RuntimeError("TEI disabled in config/hf.yaml")
        
        url = f'{self.cfg["tei"]["url"]}/embed'
        timeout = self.cfg["tei"]["timeout_s"]
        
        try:
            response = httpx.post(
                url,
                json={"inputs": texts},
                headers=self.headers,
                timeout=timeout
            )
            response.raise_for_status()
            
            result = response.json()
            return result if isinstance(result, list) else result.get("embeddings", [])
            
        except Exception as e:
            logger.error(f"TEI embedding failed: {e}")
            if self.cfg.get("security", {}).get("fallback_local", True):
                logger.warning("TEI failed, but fallback_local=True. Caller should handle fallback.")
            raise
    
    def tgi_generate(
        self,
        prompt: str,
        max_new_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None
    ) -> str:
        """
        Generate text using TGI endpoint.
        
        Args:
            prompt: Input prompt
            max_new_tokens: Max tokens to generate (overrides config)
            temperature: Sampling temperature (overrides config)
            top_p: Nucleus sampling (overrides config)
            
        Returns:
            Generated text
            
        Raises:
            RuntimeError: If TGI disabled or request fails
        """
        if not self.is_enabled("tgi"):
            raise RuntimeError("TGI disabled in config/hf.yaml")
        
        url = f'{self.cfg["tgi"]["url"]}/generate'
        timeout = self.cfg["tgi"]["timeout_s"]
        max_tokens = max_new_tokens or self.cfg["tgi"]["max_new_tokens"]
        temp = temperature if temperature is not None else self.cfg["tgi"]["temperature"]
        top_p_val = top_p if top_p is not None else self.cfg["tgi"]["top_p"]
        
        try:
            response = httpx.post(
                url,
                json={
                    "inputs": prompt,
                    "parameters": {
                        "max_new_tokens": max_tokens,
                        "temperature": temp,
                        "top_p": top_p_val,
                        "return_full_text": False
                    }
                },
                headers=self.headers,
                timeout=timeout
            )
            response.raise_for_status()
            
            data = response.json()
            
            # Handle different response formats
            if isinstance(data, list):
                return data[0].get("generated_text", "")
            return data.get("generated_text", "")
            
        except Exception as e:
            logger.error(f"TGI generation failed: {e}")
            if self.cfg.get("security", {}).get("fallback_local", True):
                logger.warning("TGI failed, but fallback_local=True. Caller should handle fallback.")
            raise
    
    def seg3d_infer(self, payload: Dict[str, Any]) -> Any:
        """
        Run 3D segmentation inference (optional).
        
        Args:
            payload: Model-specific payload
            
        Returns:
            Inference result (model-specific)
            
        Raises:
            RuntimeError: If segmentation3d disabled or request fails
        """
        if not self.is_enabled("segmentation3d"):
            raise RuntimeError("Segmentation3D disabled in config/hf.yaml")
        
        url = self.cfg["inference_endpoints"]["segmentation3d"]["url"]
        timeout = self.cfg["inference_endpoints"]["segmentation3d"]["timeout_s"]
        
        try:
            response = httpx.post(
                url,
                json=payload,
                headers=self.headers,
                timeout=timeout
            )
            response.raise_for_status()
            
            return response.json()
            
        except Exception as e:
            logger.error(f"Seg3D inference failed: {e}")
            raise
    
    def health_check(self) -> Dict[str, Any]:
        """
        Check health of all enabled services.
        
        Returns:
            {
                'tei': {'status': 'ok'|'error'|'disabled', 'latency_ms': float, 'error': str},
                'tgi': {...},
                'seg3d': {...}
            }
        """
        results = {}
        
        # TEI
        if self.is_enabled("tei"):
            try:
                start = time.perf_counter()
                self.tei_embed(["health check"])
                latency = (time.perf_counter() - start) * 1000
                results["tei"] = {"status": "ok", "latency_ms": round(latency, 2)}
            except Exception as e:
                results["tei"] = {"status": "error", "error": str(e)}
        else:
            results["tei"] = {"status": "disabled"}
        
        # TGI
        if self.is_enabled("tgi"):
            try:
                start = time.perf_counter()
                self.tgi_generate("Hello", max_new_tokens=10)
                latency = (time.perf_counter() - start) * 1000
                results["tgi"] = {"status": "ok", "latency_ms": round(latency, 2)}
            except Exception as e:
                results["tgi"] = {"status": "error", "error": str(e)}
        else:
            results["tgi"] = {"status": "disabled"}
        
        # Seg3D
        if self.cfg.get("inference_endpoints", {}).get("segmentation3d", {}).get("enabled"):
            results["seg3d"] = {"status": "not_tested", "reason": "Manual test required"}
        else:
            results["seg3d"] = {"status": "disabled"}
        
        return results

