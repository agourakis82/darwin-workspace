"""
KEC Fingerprint for similarity search via TEI embeddings.

Converts KEC + morphometry metrics into text fingerprints,
then embeds them using Hugging Face TEI for similarity search.
"""
from pathlib import Path
from typing import Dict, List, Optional
import sys
import logging

logger = logging.getLogger(__name__)

# Add plugins to path
plugins_path = Path(__file__).parent.parent / "plugins"
if str(plugins_path) not in sys.path:
    sys.path.insert(0, str(plugins_path))


def kec_fingerprint(kec: Dict, morph: Dict) -> str:
    """
    Create a text fingerprint of KEC + morphometry metrics.
    
    Args:
        kec: KEC metrics dict with entropy/curvature/coherence
        morph: Morphometry dict with porosity, pore size, etc.
        
    Returns:
        Human-readable fingerprint string for embedding
        
    Example:
        "H_vN:1.2345 | sigma:2.150 | swp:0.773 | forman_mean:-0.45 | 
         porosity:0.7200 | avg_pore_um:125.3 | d_perc_um:100"
    """
    components = []
    
    # Entropy
    if "entropy" in kec:
        H_vN = kec["entropy"].get("H_spectral", kec["entropy"].get("H_vN", 0))
        components.append(f'H_vN:{H_vN:.4f}')
    
    # Coherence
    if "coherence" in kec:
        sigma = kec["coherence"].get("sigma", 0)
        swp = kec["coherence"].get("swp", kec["coherence"].get("small_world_propensity", 0))
        components.append(f'sigma:{sigma:.4f}')
        components.append(f'swp:{swp:.4f}')
    
    # Curvature
    if "curvature" in kec:
        forman_stats = kec["curvature"].get("forman_stats", {})
        forman_mean = forman_stats.get("mean", 0)
        components.append(f'forman_mean:{forman_mean:.4f}')
    
    # Morphometry
    if morph:
        porosity = morph.get("porosity", 0)
        components.append(f'porosity:{porosity:.4f}')
        
        avg_pore = morph.get("avg_pore_diameter_um", morph.get("average_pore_diameter_um", 0))
        components.append(f'avg_pore_um:{avg_pore:.1f}')
        
        d_perc = morph.get("d_perc_um", morph.get("percolation_diameter_um", -1))
        components.append(f'd_perc_um:{d_perc}')
    
    return " | ".join(components)


def embed_kec_fingerprint(
    kec: Dict,
    morph: Dict,
    hf_config_path: Optional[Path] = None
) -> List[float]:
    """
    Embed KEC fingerprint using TEI.
    
    Args:
        kec: KEC metrics
        morph: Morphometry metrics
        hf_config_path: Path to hf.yaml (optional)
        
    Returns:
        Embedding vector (float array, typically 1024-dim for BGE-large)
        
    Raises:
        RuntimeError: If TEI disabled or fails
    """
    from biomaterials.services.hf_adapter import HuggingFaceAdapter
    
    if hf_config_path is None:
        hf_config_path = Path(__file__).parent.parent / "plugins" / "biomaterials" / "config" / "hf.yaml"
    
    hf = HuggingFaceAdapter(hf_config_path)
    fingerprint = kec_fingerprint(kec, morph)
    
    try:
        embeddings = hf.tei_embed([fingerprint])
        return embeddings[0]
    except Exception as e:
        logger.error(f"Failed to embed KEC fingerprint: {e}")
        logger.warning("Falling back to None (caller should handle)")
        return None


def batch_embed_scaffolds(
    scaffolds: List[Dict],  # Each: {'kec': {...}, 'morph': {...}}
    hf_config_path: Optional[Path] = None
) -> List[List[float]]:
    """
    Batch embed multiple scaffolds for comparative analysis.
    
    Args:
        scaffolds: List of {kec, morph} dicts
        hf_config_path: Path to hf.yaml (optional)
        
    Returns:
        List of embedding vectors (one per scaffold)
        
    Raises:
        RuntimeError: If TEI disabled or fails
    """
    from biomaterials.services.hf_adapter import HuggingFaceAdapter
    
    if hf_config_path is None:
        hf_config_path = Path(__file__).parent.parent / "plugins" / "biomaterials" / "config" / "hf.yaml"
    
    hf = HuggingFaceAdapter(hf_config_path)
    fingerprints = [kec_fingerprint(s["kec"], s["morph"]) for s in scaffolds]
    
    try:
        return hf.tei_embed(fingerprints)
    except Exception as e:
        logger.error(f"Failed to batch embed scaffolds: {e}")
        logger.warning("Falling back to empty list (caller should handle)")
        return []

