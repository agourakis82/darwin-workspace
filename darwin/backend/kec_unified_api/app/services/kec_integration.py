"""
KEC 2.0 Integration Service

Este serviço integra o KEC 2.0 (Curvatura, Entropia, Coerência) ao backend principal,
permitindo a análise de scaffolds biomédicos com métricas rigorosas.
"""

import logging
import time
import networkx as nx
import numpy as np
from typing import Dict, Any, Optional, Tuple, List

# Configuração de logging
logger = logging.getLogger("DARWIN.KEC")

# Importar KEC 2.0 (com tratamento de erro)
try:
    from .kec_algorithms_v2 import KEC2Algorithms
    HAS_KEC_V2 = True
    logger.info("✅ KEC 2.0 importado com sucesso")
except ImportError:
    HAS_KEC_V2 = False
    logger.error("❌ Falha ao importar KEC 2.0")

# Importar MicroCT Processor (com tratamento de erro)
try:
    from .microct_processor import MicroCTProcessor, MicroCTData
    HAS_MICROCT = True
    logger.info("✅ MicroCT Processor importado com sucesso")
except ImportError:
    HAS_MICROCT = False
    logger.error("❌ Falha ao importar MicroCT Processor")

class KECIntegrationService:
    """Serviço de integração do KEC 2.0."""
    
    def __init__(self):
        self.kec_available = HAS_KEC_V2
        self.microct_available = HAS_MICROCT
        
        if self.microct_available:
            self.microct_processor = MicroCTProcessor(voxel_size_um=10.0)
        else:
            self.microct_processor = None
    
    def is_available(self) -> bool:
        """Verifica se o KEC 2.0 está disponível."""
        return self.kec_available
    
    def is_microct_available(self) -> bool:
        """Verifica se o MicroCT Processor está disponível."""
        return self.microct_available
    
    async def analyze_scaffold_kec_v2(
        self,
        graph: nx.Graph,
        throat_diameters: Optional[Dict[Tuple[int, int], float]] = None,
        include_ricci: bool = False,
        include_quantum: bool = False
    ) -> Dict[str, Any]:
        """
        Análise completa usando KEC 2.0 algorithms (scientific rigorous).

        Args:
            graph: NetworkX graph do scaffold
            throat_diameters: Diâmetros das gargantas (para d_perc)
            include_ricci: Calcular Ollivier-Ricci (lento)
            include_quantum: Calcular coerência quântica (experimental)

        Returns:
            Dict com todas as métricas KEC 2.0

        Reference: Paper KEC 2.0 - Agourakis (2025)
        """
        if not self.kec_available:
            logger.error("KEC 2.0 não disponível")
            return {
                "error": "KEC 2.0 not available",
                "status": "failed"
            }

        try:
            start_time = time.time()

            logger.info(f"Calculando KEC 2.0: n={graph.number_of_nodes()}, m={graph.number_of_edges()}")

            # Calcular todas as métricas KEC 2.0
            metrics = KEC2Algorithms.calculate_all_kec_metrics(
                graph,
                throat_diameters=throat_diameters,
                include_ricci=include_ricci,
                include_quantum=include_quantum
            )

            # Adicionar informações do grafo
            metrics["graph_info"] = {
                "n_nodes": graph.number_of_nodes(),
                "n_edges": graph.number_of_edges(),
                "is_connected": nx.is_connected(graph),
                "average_degree": float(np.mean([d for _, d in graph.degree()])),
                "density": nx.density(graph),
                "clustering_coefficient": nx.average_clustering(graph)
            }

            execution_time = (time.time() - start_time) * 1000.0
            metrics["execution_time_ms"] = execution_time

            # Validação contra literatura
            metrics["validation"] = self._validate_kec_metrics(metrics)

            logger.info(f"KEC 2.0 calculado em {execution_time:.1f}ms")

            return metrics

        except Exception as e:
            logger.error(f"Erro no cálculo KEC 2.0: {e}")
            return {
                "error": str(e),
                "status": "failed"
            }
    
    def _validate_kec_metrics(self, metrics: Dict[str, Any]) -> Dict[str, Any]:
        """
        Valida métricas KEC contra valores de referência da literatura.

        Reference: Paper KEC 2.0 - Literatura values
        """
        validation = {
            "overall_quality": "unknown",
            "checks": []
        }

        # Check 1: Entropia Espectral
        H = metrics.get("H_spectral", 0)
        if H > 1.0:
            validation["checks"].append({
                "metric": "H_spectral",
                "value": H,
                "status": "good",
                "note": "High entropy - well connected"
            })
        elif H > 0.5:
            validation["checks"].append({
                "metric": "H_spectral",
                "value": H,
                "status": "acceptable",
                "note": "Moderate entropy"
            })
        else:
            validation["checks"].append({
                "metric": "H_spectral",
                "value": H,
                "status": "low",
                "note": "Low entropy - possible bottlenecks"
            })

        # Check 2: Small-Worldness
        sigma = metrics.get("sigma", 0)
        if sigma > 2.0:
            validation["checks"].append({
                "metric": "sigma",
                "value": sigma,
                "status": "excellent",
                "note": "Clear small-world structure"
            })
        elif sigma > 1.0:
            validation["checks"].append({
                "metric": "sigma",
                "value": sigma,
                "status": "good",
                "note": "Small-world present"
            })
        else:
            validation["checks"].append({
                "metric": "sigma",
                "value": sigma,
                "status": "poor",
                "note": "Not small-world"
            })

        # Check 3: SWP
        phi = metrics.get("swp_phi", 0)
        if phi > 0.8:
            validation["checks"].append({
                "metric": "swp_phi",
                "value": phi,
                "status": "excellent",
                "note": "Excellent coherence"
            })
        elif phi > 0.6:
            validation["checks"].append({
                "metric": "swp_phi",
                "value": phi,
                "status": "good",
                "note": "Good coherence"
            })
        elif phi > 0.4:
            validation["checks"].append({
                "metric": "swp_phi",
                "value": phi,
                "status": "acceptable",
                "note": "Moderate coherence"
            })
        else:
            validation["checks"].append({
                "metric": "swp_phi",
                "value": phi,
                "status": "poor",
                "note": "Low coherence"
            })

        # Check 4: Forman Curvature
        forman_curvature = metrics.get("forman_curvature", {})
        neg_frac = forman_curvature.get("negative_fraction", 0)
        if neg_frac < 0.10:
            validation["checks"].append({
                "metric": "forman_negative_fraction",
                "value": neg_frac,
                "status": "excellent",
                "note": "Very few bottlenecks"
            })
        elif neg_frac < 0.15:
            validation["checks"].append({
                "metric": "forman_negative_fraction",
                "value": neg_frac,
                "status": "good",
                "note": "Acceptable bottlenecks"
            })
        else:
            validation["checks"].append({
                "metric": "forman_negative_fraction",
                "value": neg_frac,
                "status": "warning",
                "note": "Many bottlenecks detected"
            })

        # Check 5: Percolation
        d_perc = metrics.get("d_perc", 0)
        if d_perc > 40:
            validation["checks"].append({
                "metric": "d_perc",
                "value": d_perc,
                "status": "excellent",
                "note": "Good percolation for bone (>40 μm)"
            })
        elif d_perc > 0:
            validation["checks"].append({
                "metric": "d_perc",
                "value": d_perc,
                "status": "acceptable",
                "note": f"Percolation present ({d_perc:.1f} μm)"
            })
        else:
            validation["checks"].append({
                "metric": "d_perc",
                "value": d_perc,
                "status": "warning",
                "note": "No percolation detected"
            })

        # Overall quality assessment
        excellent_count = sum(1 for c in validation["checks"] if c["status"] == "excellent")
        good_count = sum(1 for c in validation["checks"] if c["status"] in ["excellent", "good"])

        if excellent_count >= 3:
            validation["overall_quality"] = "excellent"
        elif good_count >= 4:
            validation["overall_quality"] = "good"
        elif good_count >= 3:
            validation["overall_quality"] = "acceptable"
        else:
            validation["overall_quality"] = "needs_improvement"

        return validation
    
    async def process_microct_image(self, image: np.ndarray) -> Dict[str, Any]:
        """
        Processa uma imagem MicroCT e extrai o grafo de poros.
        
        Args:
            image: Imagem MicroCT (array 3D binário)
            
        Returns:
            Dict com resultados do processamento
        """
        if not self.microct_available:
            logger.error("MicroCT Processor não disponível")
            return {
                "error": "MicroCT Processor not available",
                "status": "failed"
            }
        
        try:
            start_time = time.time()
            
            # Processar imagem
            microct_data = self.microct_processor.process_microct_image(image)
            
            # Extrair grafo de poros
            graph, throat_diameters = self.microct_processor.extract_pore_network(microct_data)
            
            # Calcular métricas KEC
            kec_metrics = await self.analyze_scaffold_kec_v2(
                graph,
                throat_diameters=throat_diameters,
                include_ricci=False,
                include_quantum=False
            )
            
            execution_time = (time.time() - start_time) * 1000.0
            
            return {
                "status": "success",
                "execution_time_ms": execution_time,
                "microct_info": {
                    "shape": image.shape,
                    "porosity": microct_data.porosity,
                    "voxel_size_um": self.microct_processor.voxel_size_um
                },
                "graph_info": {
                    "n_nodes": graph.number_of_nodes(),
                    "n_edges": graph.number_of_edges(),
                    "is_connected": nx.is_connected(graph)
                },
                "kec_metrics": kec_metrics
            }
        
        except Exception as e:
            logger.error(f"Erro no processamento MicroCT: {e}")
            return {
                "error": str(e),
                "status": "failed"
            }
    
    async def generate_synthetic_scaffold(
        self,
        size: Tuple[int, int, int] = (100, 100, 100),
        porosity: float = 0.7,
        structure_type: str = "blobs"
    ) -> Dict[str, Any]:
        """
        Gera um scaffold sintético e calcula suas métricas KEC.
        
        Args:
            size: Tamanho do scaffold (nx, ny, nz)
            porosity: Porosidade alvo
            structure_type: Tipo de estrutura ("blobs", "cylinders", "spheres", "lattice")
            
        Returns:
            Dict com scaffold e métricas
        """
        if not self.microct_available:
            logger.error("MicroCT Processor não disponível")
            return {
                "error": "MicroCT Processor not available",
                "status": "failed"
            }
        
        try:
            start_time = time.time()
            
            # Gerar scaffold
            scaffold = self.microct_processor.generate_synthetic_scaffold(
                size=size,
                porosity=porosity,
                structure_type=structure_type
            )
            
            # Processar scaffold
            result = await self.process_microct_image(scaffold)
            
            # Adicionar informações do scaffold
            result["scaffold_info"] = {
                "size": size,
                "target_porosity": porosity,
                "structure_type": structure_type,
                "actual_porosity": float(np.sum(scaffold)) / scaffold.size
            }
            
            execution_time = (time.time() - start_time) * 1000.0
            result["execution_time_ms"] = execution_time
            
            return result
        
        except Exception as e:
            logger.error(f"Erro na geração de scaffold sintético: {e}")
            return {
                "error": str(e),
                "status": "failed"
            }

# Instância global do serviço
kec_integration_service = KECIntegrationService()



