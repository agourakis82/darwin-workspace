"""
Biomaterials Master's Research Plugin

Pipeline completo para análise de scaffolds e design para bioimpressão:
Micro-CT → KEC Analysis → Percolation Theory → GNN Prediction → 3D Visualization → STL Export

Features:
- Upload e processamento de imagens Micro-CT (CUDA-accelerated)
- Cálculo de KEC (Kinetic Energy Coefficient)
- Simulação de teoria de percolação
- Predição GNN de estruturas ótimas de scaffold
- Visualização 3D interativa
- Export para bioimpressão (STL/OBJ/G-code)
- Notebooks didáticos Jupyter integrados

Hardware requirements:
- GPU: 1-2x NVIDIA (RTX 4000 ADA ideal)
- VRAM: 16GB+ por GPU
- RAM: 32GB+ (64GB+ recomendado)
"""

import logging
import os
from typing import Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException

from ..base import DarwinPlugin, PluginMetadata
from .services.gpu_manager import BiomaterialsGPUManager, get_gpu_manager
from .services import (
    MicroCTProcessor,
    KECAnalyzer,
    PercolationAnalyzer,
    GNNPredictor,
    ScaffoldScoringEngine,
)

_PLUGIN_INSTANCE: "BiomaterialsPlugin | None" = None


def get_current_plugin() -> Optional["BiomaterialsPlugin"]:
    return _PLUGIN_INSTANCE

logger = logging.getLogger(__name__)


class BiomaterialsPlugin(DarwinPlugin):
    """
    Plugin para análise de biomateriais e design de scaffolds

    Este plugin implementa todo o pipeline de pesquisa do mestrado:

    1. **Micro-CT Processing**: Upload e processamento de imagens médicas
    2. **KEC Analysis**: Cálculo de coeficientes cinéticos
    3. **Percolation Theory**: Simulação e mapeamento
    4. **GNN Prediction**: Predição de estruturas ótimas com Graph Neural Networks
    5. **3D Visualization**: Renderização interativa de scaffolds
    6. **Export**: STL/OBJ para bioimpressoras 3D
    7. **Notebooks**: Jupyter notebooks didáticos

    Usage:
        # Loaded automatically by PluginManager
        plugin = BiomaterialsPlugin()
        await plugin.on_load()
        router = plugin.get_router()
    """

    def __init__(self):
        global _PLUGIN_INSTANCE
        self.gpu_manager: BiomaterialsGPUManager = None
        self.router = APIRouter()

        # Service instances (initialized on load)
        self.microct_processor = None
        self.kec_analyzer = None
        self.percolation_engine = None
        self.gnn_predictor = None
        self.mesh_generator = None
        self.scaffold_scoring = None

        logger.info("🧬 BiomaterialsPlugin instance created")
        _PLUGIN_INSTANCE = self

    def get_metadata(self) -> PluginMetadata:
        """
        Retorna metadata do plugin

        Returns:
            PluginMetadata com informações completas
        """
        return PluginMetadata(
            id="biomaterials",
            name="Biomaterials Master's Research",
            version="1.0.0",
            description=(
                "Complete pipeline for scaffold analysis and bioprinting design: "
                "Micro-CT → KEC → Percolation → GNN → 3D Visualization → STL Export"
            ),
            author="Dr. Demetrios Chiuratto Agourakis",
            requires_gpu=True,
            requires_gpu_count=1,  # Mínimo 1, ideal 2
            min_vram_gb=16,  # 20GB com RTX 4000 ADA
            dependencies=[
                "torch>=2.0.0",
                "torch-geometric>=2.3.0",
                "SimpleITK>=2.2.0",
                "cupy-cuda12x>=12.0.0",
                "scikit-image>=0.21.0",
                "trimesh>=3.20.0",
                "pyvista>=0.40.0",
                "numpy>=1.24.0",
                "scipy>=1.10.0"
            ],
            routes_prefix="/api/v1/plugins/biomaterials",
            enabled=True,
            frontend_route="/plugins/biomaterials"
        )

    def get_router(self) -> APIRouter:
        """
        Retorna FastAPI router com todos os endpoints do plugin

        Returns:
            APIRouter configurado
        """
        # Import routers dynamically to avoid circular imports
        from .routers import (
            microct,
            kec_analysis,
            percolation,
            gnn_prediction,
            visualization,
            notebooks,
            scaffold_analysis  # NEW: Quick analysis endpoint
        )

        # Register all sub-routers
        self.router.include_router(
            microct.router,
            prefix="/microct",
            tags=["Plugin: Micro-CT"]
        )
        self.router.include_router(
            kec_analysis.router,
            prefix="/kec",
            tags=["Plugin: KEC Analysis"]
        )
        self.router.include_router(
            percolation.router,
            prefix="/percolation",
            tags=["Plugin: Percolation Theory"]
        )
        self.router.include_router(
            gnn_prediction.router,
            prefix="/gnn",
            tags=["Plugin: GNN Prediction"]
        )
        self.router.include_router(
            visualization.router,
            prefix="/viz",
            tags=["Plugin: 3D Visualization"]
        )
        self.router.include_router(
            notebooks.router,
            prefix="/notebooks",
            tags=["Plugin: Jupyter Notebooks"]
        )
        self.router.include_router(
            scaffold_analysis.router,
            prefix="",  # No prefix - directly under /api/v1/plugins/biomaterials
            tags=["Plugin: Scaffold Analysis"]
        )

        # Plugin-level health check
        @self.router.get("/health", summary="Biomaterials Plugin Health Check")
        async def health_check():
            """
            Verifica saúde do plugin Biomaterials

            Returns:
                Status de todos os componentes
            """
            gpu_stats = self.gpu_manager.get_stats() if self.gpu_manager else {}

            return {
                "status": "healthy",
                "plugin": "biomaterials",
                "version": self.get_metadata().version,
                "gpu": {
                    "available": self.gpu_manager.is_available() if self.gpu_manager else False,
                    "num_gpus": self.gpu_manager.num_gpus if self.gpu_manager else 0,
                    **gpu_stats
                },
                "services": {
                    "microct_processor": self.microct_processor is not None,
                    "kec_analyzer": self.kec_analyzer is not None,
                    "percolation_engine": self.percolation_engine is not None,
                    "gnn_predictor": self.gnn_predictor is not None,
                    "mesh_generator": self.mesh_generator is not None
                },
                "features": [
                    "microct_upload",
                    "microct_processing_cuda",
                    "kec_analysis",
                    "percolation_simulation",
                    "gnn_scaffold_prediction",
                    "3d_visualization",
                    "stl_export",
                    "obj_export",
                    "jupyter_notebooks",
                    "multi_gpu_support"
                ]
            }

        # Plugin stats endpoint
        @self.router.get("/stats", summary="Plugin Statistics")
        async def get_stats():
            """
            Retorna estatísticas de uso do plugin

            Returns:
                Dict com estatísticas
            """
            return {
                "plugin_id": "biomaterials",
                "gpu_stats": self.gpu_manager.get_stats() if self.gpu_manager else {},
                "services_loaded": {
                    "microct_processor": self.microct_processor is not None,
                    "kec_analyzer": self.kec_analyzer is not None,
                    "percolation_engine": self.percolation_engine is not None,
                    "gnn_predictor": self.gnn_predictor is not None,
                    "mesh_generator": self.mesh_generator is not None
                }
            }

        logger.info("📍 Biomaterials routes registered")
        return self.router

    async def on_load(self):
        """
        Hook executado quando plugin é carregado

        Inicializa:
        - GPU Manager
        - Todos os serviços (lazy loading)
        - Cache de modelos GNN
        """
        try:
            logger.info("🔄 Loading Biomaterials plugin...")

            # 1. Initialize GPU Manager
            self.gpu_manager = get_gpu_manager()
            await self.gpu_manager.initialize()

            if self.gpu_manager.is_available():
                logger.info(
                    f"✅ GPU initialized: {self.gpu_manager.num_gpus} GPUs, "
                    f"{self.gpu_manager.vram_per_gpu[0]:.1f}GB VRAM"
                )
            else:
                logger.warning("⚠️ No GPU available - running in CPU mode (slow)")

            # 2. Initialize services (lazy - only when needed)
            # Services will be initialized on first request to save memory
            logger.info("📦 Services will be initialized on first use (lazy loading)")

            # Initialize core services required for Micro-CT + KEC pipeline
            persist_masks_env = os.getenv("BIOMATERIALS_PERSIST_MASKS", "1").strip().lower()
            persist_masks = persist_masks_env not in {"0", "false", "no"}
            retention_env = os.getenv("BIOMATERIALS_MASK_RETENTION_DAYS")
            mask_retention_days: Optional[int] = None
            if retention_env:
                try:
                    mask_retention_days = int(retention_env)
                except ValueError:
                    logger.warning(
                        "Invalid BIOMATERIALS_MASK_RETENTION_DAYS=%s; falling back to no retention window",
                        retention_env,
                    )
            self.microct_processor = MicroCTProcessor(
                persist_masks=persist_masks,
                mask_retention_days=mask_retention_days,
                use_gpu=self.gpu_manager.is_available(),
            )
            self.kec_analyzer = KECAnalyzer(self.microct_processor)
            self.percolation_engine = PercolationAnalyzer(self.microct_processor)
            self.gnn_predictor = GNNPredictor(self.microct_processor, self.percolation_engine)
            self.scaffold_scoring = ScaffoldScoringEngine(
                self.microct_processor,
                self.percolation_engine,
                self.gnn_predictor,
            )

            logger.info("✅ Micro-CT and KEC services ready")

            logger.info("✅ Biomaterials plugin loaded successfully")

        except Exception as e:
            logger.error(f"❌ Failed to load Biomaterials plugin: {e}")
            raise

    async def on_unload(self):
        """
        Hook executado quando plugin é descarregado

        Cleanup:
        - Libera GPU cache
        - Fecha conexões
        - Libera memória
        """
        try:
            logger.info("🔄 Unloading Biomaterials plugin...")

            # Cleanup GPU
            if self.gpu_manager:
                await self.gpu_manager.cleanup()

            # Cleanup services
            if self.microct_processor:
                self.microct_processor.shutdown()
            self.microct_processor = None
            self.kec_analyzer = None
            self.percolation_engine = None
            self.gnn_predictor = None
            self.scaffold_scoring = None
            self.percolation_engine = None
            self.gnn_predictor = None
            self.mesh_generator = None

            global _PLUGIN_INSTANCE
            _PLUGIN_INSTANCE = None

            logger.info("✅ Biomaterials plugin unloaded successfully")

        except Exception as e:
            logger.error(f"❌ Failed to unload Biomaterials plugin: {e}")

    def get_frontend_config(self) -> Dict[str, Any]:
        """
        Retorna configuração para frontend

        Returns:
            Dict com menu item e componentes
        """
        return {
            "menu_item": {
                "label": "Biomaterials Research",
                "icon": "Microscope",
                "href": "/plugins/biomaterials",
                "badge": "Plugin",
                "description": "Micro-CT → KEC → Percolation → GNN → 3D Scaffold"
            },
            "dashboard_widgets": [
                {
                    "id": "biomaterials_quick_upload",
                    "title": "Quick Micro-CT Upload",
                    "component": "components/plugins/biomaterials/QuickUploadWidget.tsx",
                    "size": "small"
                },
                {
                    "id": "biomaterials_recent_scaffolds",
                    "title": "Recent Scaffolds",
                    "component": "components/plugins/biomaterials/RecentScaffoldsWidget.tsx",
                    "size": "medium"
                }
            ],
            "pages": [
                {
                    "path": "/plugins/biomaterials",
                    "title": "Biomaterials Pipeline",
                    "component": "app/(app)/plugins/biomaterials/page.tsx"
                },
                {
                    "path": "/plugins/biomaterials/notebooks",
                    "title": "Master's Notebooks",
                    "component": "app/(app)/plugins/biomaterials/notebooks/page.tsx"
                }
            ]
        }
