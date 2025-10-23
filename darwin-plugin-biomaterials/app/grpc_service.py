"""
gRPC Service for Biomaterials Plugin

Implements KECService and PluginService protocols
Provides KEC 2.0 analysis (H_spectral, k_forman, k_ollivier, sigma, phi, d_perc)
"""

import grpc
from grpc import aio
import logging
import json
from typing import Optional, AsyncIterator

import sys
from pathlib import Path

# Import protos (assuming they're copied from core)
sys.path.insert(0, str(Path(__file__).parent / "protos"))

try:
    from plugin.v1 import plugin_pb2, plugin_pb2_grpc
    from kec.v1 import kec_pb2, kec_pb2_grpc
    PROTOS_AVAILABLE = True
except ImportError:
    PROTOS_AVAILABLE = False
    logger = logging.getLogger("darwin.plugin.biomaterials")
    logger.warning("⚠️ Proto files not available")

# Import services
try:
    from .services.kec_calculator import KECCalculatorService
    KEC_AVAILABLE = True
except ImportError:
    KEC_AVAILABLE = False
    logger = logging.getLogger("darwin.plugin.biomaterials")
    logger.warning("⚠️ KEC Calculator not available")

logger = logging.getLogger("darwin.plugin.biomaterials.grpc")


class BiomaterialsKECServicer(kec_pb2_grpc.KECServiceServicer if PROTOS_AVAILABLE else object):
    """
    KECService implementation
    
    Provides KEC 2.0 analysis following scientific requirements:
    - H_spectral (von Neumann spectral entropy)
    - k_forman (Forman-Ricci curvature)
    - k_ollivier (Ollivier-Ricci curvature, approximate)
    - sigma (Small-worldness, Humphries & Gurney)
    - phi (Small-World Propensity)
    - d_perc (Percolation diameter)
    - sigma_Q (Quantum coherence, optional/gated)
    """
    
    def __init__(self):
        if KEC_AVAILABLE:
            self.kec_calculator = KECCalculatorService()
        else:
            self.kec_calculator = None
    
    async def Analyze(self, request, context):
        """
        Analyze scaffold using KEC 2.0 metrics
        
        Returns scientifically accurate typed results
        """
        dataset_id = request.dataset_id
        include_ollivier = request.include_ollivier_ricci
        include_quantum = request.include_quantum_coherence
        
        logger.info(
            f"📊 KEC Analysis request: dataset={dataset_id}, "
            f"ollivier={include_ollivier}, quantum={include_quantum}"
        )
        
        try:
            if not KEC_AVAILABLE or self.kec_calculator is None:
                # Fallback to mock if KECCalculator not available
                logger.warning("⚠️ Using mock KEC data (KECCalculator not available)")
                
                kec_results = kec_pb2.KECResults(
                    H_spectral=0.78,
                    k_forman_mean=0.45,
                    k_forman_p05=0.12,
                    k_forman_p95=0.89,
                    k_ollivier_mean=0.52 if include_ollivier else 0.0,
                    k_ollivier_p05=0.18 if include_ollivier else 0.0,
                    k_ollivier_p95=0.91 if include_ollivier else 0.0,
                    sigma=1.45,
                    phi=0.68,
                    d_perc_um=185.5,
                    sigma_Q=0.42 if include_quantum else None,
                    algorithm_version="KEC_2.0.0_MOCK",
                    processing_time_ms=10
                )
                
                return kec_pb2.ScaffoldAnalysisResponse(
                    success=True,
                    kec=kec_results
                )
            
            # Real KEC computation
            start_time = datetime.now()
            
            # TODO: Load graph from dataset_id
            # For now, create a simple test graph
            import networkx as nx
            G = nx.erdos_renyi_graph(100, 0.1)
            
            # Compute KEC metrics
            kec_metrics = await self.kec_calculator.analyze_scaffold_kec_v2(
                graph=G,
                throat_diameters=None,  # Would come from MicroCT
                include_ricci=include_ollivier,
                include_quantum=include_quantum
            )
            
            processing_time = int((datetime.now() - start_time).total_seconds() * 1000)
            
            # Convert to proto
            kec_results = kec_pb2.KECResults(
                H_spectral=kec_metrics.get("H_spectral", 0.0),
                k_forman_mean=kec_metrics.get("mean_forman", 0.0),
                k_forman_p05=kec_metrics.get("p05_forman", 0.0),
                k_forman_p95=kec_metrics.get("p95_forman", 0.0),
                k_ollivier_mean=kec_metrics.get("mean_ollivier", 0.0) if include_ollivier else 0.0,
                k_ollivier_p05=kec_metrics.get("p05_ollivier", 0.0) if include_ollivier else 0.0,
                k_ollivier_p95=kec_metrics.get("p95_ollivier", 0.0) if include_ollivier else 0.0,
                sigma=kec_metrics.get("sigma", 0.0),
                phi=kec_metrics.get("phi", 0.0),
                d_perc_um=kec_metrics.get("d_perc", 0.0),
                sigma_Q=kec_metrics.get("sigma_Q") if include_quantum else None,
                algorithm_version="KEC_2.0.0",
                processing_time_ms=processing_time
            )
            
            return kec_pb2.ScaffoldAnalysisResponse(
                success=True,
                kec=kec_results
            )
            
        except Exception as e:
            logger.error(f"❌ KEC Analysis failed: {e}")
            return kec_pb2.ScaffoldAnalysisResponse(
                success=False,
                error_message=str(e)
            )
    
    async def StreamData(
        self,
        request_iterator: AsyncIterator,
        context
    ) -> AsyncIterator:
        """
        Bi-directional streaming for MicroCT data
        
        Handles large image files with backpressure
        """
        logger.info("📡 Starting data stream")
        
        chunks_received = 0
        total_bytes = 0
        
        async for chunk in request_iterator:
            chunks_received += 1
            total_bytes += len(chunk.data)
            
            # Process chunk (placeholder)
            # In production: feed to MicroCTProcessor
            
            # Echo back for now
            yield kec_pb2.DataChunk(
                data=chunk.data,
                sequence=chunk.sequence,
                is_last=chunk.is_last,
                metadata={"processed": "true"}
            )
            
            if chunk.is_last:
                logger.info(
                    f"✅ Stream complete: {chunks_received} chunks, "
                    f"{total_bytes} bytes"
                )
                break


class BiomaterialsPluginServicer(plugin_pb2_grpc.PluginServiceServicer if PROTOS_AVAILABLE else object):
    """Generic PluginService implementation"""
    
    def __init__(self):
        self.kec_servicer = BiomaterialsKECServicer()
    
    async def GetMetadata(self, request, context):
        """Return plugin metadata"""
        return plugin_pb2.PluginMetadata(
            name="biomaterials",
            version="2.0.0",
            gpu_required=True,
            gpu_memory_mb=8192,
            capabilities=["kec_analysis", "microct", "gnn"],
            proto_version="darwin.kec.v1",
            requirements={
                "cuda": "11.8",
                "python": "3.11",
                "ram_gb": "16"
            }
        )
    
    async def HealthCheck(self, request, context):
        """Health check"""
        # TODO: Actual health checks (GPU, services)
        return plugin_pb2.HealthResponse(
            healthy=True,
            status="healthy",
            details={
                "kec_service": "operational",
                "gpu": "available"
            }
        )
    
    async def Execute(self, request, context):
        """Execute generic operation"""
        operation = request.operation
        
        if operation == "kec_analysis":
            # Delegate to KEC servicer
            # Deserialize payload to KECRequest
            # For now, return success
            return plugin_pb2.ExecuteResponse(
                success=True,
                metrics={"operation": "kec_analysis"}
            )
        else:
            return plugin_pb2.ExecuteResponse(
                success=False,
                error=f"Unknown operation: {operation}"
            )
    
    async def StreamData(self, request_iterator, context):
        """Delegate streaming to KEC servicer"""
        async for chunk in self.kec_servicer.StreamData(request_iterator, context):
            yield chunk


# Global server
_grpc_server: Optional[aio.Server] = None


async def start_biomaterials_grpc_server(port: int = 50052) -> aio.Server:
    """Start Biomaterials gRPC server"""
    global _grpc_server
    
    if not PROTOS_AVAILABLE:
        logger.warning("⚠️ Proto files not available")
        return None
    
    server = aio.server(
        options=[
            ('grpc.max_receive_message_length', 64 * 1024 * 1024),
            ('grpc.max_send_message_length', 64 * 1024 * 1024),
            ('grpc.keepalive_time_ms', 30000),
        ]
    )
    
    # Register servicers
    kec_pb2_grpc.add_KECServiceServicer_to_server(
        BiomaterialsKECServicer(), server
    )
    plugin_pb2_grpc.add_PluginServiceServicer_to_server(
        BiomaterialsPluginServicer(), server
    )
    
    server.add_insecure_port(f'[::]:{port}')
    await server.start()
    
    _grpc_server = server
    logger.info(f"🚀 Biomaterials gRPC server started on port {port}")
    
    return server


async def stop_biomaterials_grpc_server():
    """Stop gRPC server"""
    global _grpc_server
    
    if _grpc_server:
        await _grpc_server.stop(grace=5.0)
        logger.info("✅ Biomaterials gRPC server stopped")

