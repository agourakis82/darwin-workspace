"""
Biomaterials Plugin - GPU Manager
Gerencia alocação e uso de GPUs para processamento de Micro-CT, GNN, etc
"""

import logging
from typing import Optional, Dict, Any, List
from enum import Enum

logger = logging.getLogger(__name__)

# Check if PyTorch is available
try:
    import torch
    TORCH_AVAILABLE = True
except ImportError:
    torch = None
    TORCH_AVAILABLE = False
    logger.warning("⚠️ PyTorch not available - GPU acceleration disabled")


class GPUTask(str, Enum):
    """Tipos de tarefas que usam GPU"""
    MICROCT_PROCESSING = "microct_processing"
    KEC_ANALYSIS = "kec_analysis"
    PERCOLATION_SIMULATION = "percolation_simulation"
    GNN_TRAINING = "gnn_training"
    GNN_INFERENCE = "gnn_inference"
    MESH_GENERATION = "mesh_generation"
    VISUALIZATION = "visualization"


class BiomaterialsGPUManager:
    """
    Gerenciador de GPU para plugin Biomaterials

    Features:
    - Auto-detecção de GPUs disponíveis
    - Alocação inteligente de tarefas
    - Monitoramento de VRAM
    - Cleanup automático
    - Suporte multi-GPU (2x RTX 4000 ADA)

    Usage:
        manager = BiomaterialsGPUManager()
        await manager.initialize()

        device = manager.get_device(GPUTask.GNN_INFERENCE)
        # Use device for PyTorch operations
    """

    def __init__(self):
        self.initialized = False
        self.devices: List[torch.device] = []
        self.num_gpus = 0
        self.vram_per_gpu: List[float] = []  # GB
        self.vram_available: List[float] = []  # GB
        self.gpu_names: List[str] = []

        # Task assignment strategy (multi-GPU)
        self.task_assignment = {
            GPUTask.MICROCT_PROCESSING: 0,      # GPU 0
            GPUTask.KEC_ANALYSIS: 0,             # GPU 0
            GPUTask.PERCOLATION_SIMULATION: 0,   # GPU 0
            GPUTask.GNN_TRAINING: 0,             # GPU 0 (primary)
            GPUTask.GNN_INFERENCE: 1,            # GPU 1 (if available)
            GPUTask.MESH_GENERATION: 1,          # GPU 1 (if available)
            GPUTask.VISUALIZATION: 1,            # GPU 1 (if available)
        }

    async def initialize(self):
        """
        Inicializa GPU manager

        Detecta GPUs disponíveis e configura alocação de tarefas
        """
        if not TORCH_AVAILABLE:
            logger.warning("⚠️ PyTorch not available - running in CPU mode")
            self.initialized = True
            return

        try:
            # Detect GPUs
            if torch.cuda.is_available():
                self.num_gpus = torch.cuda.device_count()

                for i in range(self.num_gpus):
                    device = torch.device(f"cuda:{i}")
                    self.devices.append(device)

                    # Get GPU properties
                    props = torch.cuda.get_device_properties(i)
                    vram_gb = props.total_memory / 1e9
                    gpu_name = props.name

                    self.vram_per_gpu.append(vram_gb)
                    self.vram_available.append(vram_gb)
                    self.gpu_names.append(gpu_name)

                    logger.info(
                        f"🎮 GPU {i}: {gpu_name} - {vram_gb:.1f}GB VRAM"
                    )

                # Adjust task assignment if only 1 GPU
                if self.num_gpus == 1:
                    logger.info("📌 Single GPU mode - all tasks on GPU 0")
                    for task in GPUTask:
                        self.task_assignment[task] = 0
                else:
                    logger.info(f"📌 Multi-GPU mode ({self.num_gpus} GPUs) - distributed workload")

                self.initialized = True
                logger.info(f"✅ GPU Manager initialized with {self.num_gpus} GPUs")

            else:
                logger.warning("⚠️ No CUDA GPUs available - running in CPU mode")
                self.devices.append(torch.device("cpu"))
                self.initialized = True

        except Exception as e:
            logger.error(f"❌ Failed to initialize GPU manager: {e}")
            # Fallback to CPU
            if torch is not None:
                self.devices.append(torch.device("cpu"))
            self.initialized = True

    def get_device(self, task: GPUTask) -> Any:
        """
        Retorna device ideal para uma tarefa

        Args:
            task: Tipo de tarefa (GPUTask enum)

        Returns:
            torch.device ou None se PyTorch não disponível
        """
        if not TORCH_AVAILABLE:
            return None

        if not self.initialized:
            logger.warning("⚠️ GPU Manager not initialized - using CPU")
            return torch.device("cpu")

        if not self.devices:
            return torch.device("cpu")

        # Get assigned GPU for task
        gpu_id = self.task_assignment.get(task, 0)

        # Ensure GPU exists
        if gpu_id >= len(self.devices):
            gpu_id = 0

        device = self.devices[gpu_id]
        logger.debug(f"🎯 Task {task.value} assigned to {device}")
        return device

    def get_primary_device(self) -> Any:
        """
        Retorna device primário (GPU 0 ou CPU)

        Returns:
            torch.device
        """
        if not TORCH_AVAILABLE:
            return None

        return self.devices[0] if self.devices else torch.device("cpu")

    def is_available(self) -> bool:
        """
        Verifica se GPU está disponível

        Returns:
            True se pelo menos 1 GPU disponível
        """
        if not TORCH_AVAILABLE:
            return False

        return self.num_gpus > 0

    def get_stats(self) -> Dict[str, Any]:
        """
        Retorna estatísticas de uso de GPU

        Returns:
            Dict com informações sobre GPUs
        """
        stats = {
            "torch_available": TORCH_AVAILABLE,
            "initialized": self.initialized,
            "num_gpus": self.num_gpus,
            "gpus": []
        }

        if TORCH_AVAILABLE and self.initialized:
            for i in range(self.num_gpus):
                # Get current memory usage
                if torch.cuda.is_available():
                    allocated = torch.cuda.memory_allocated(i) / 1e9
                    reserved = torch.cuda.memory_reserved(i) / 1e9
                    free = self.vram_per_gpu[i] - reserved
                else:
                    allocated = 0
                    reserved = 0
                    free = 0

                stats["gpus"].append({
                    "id": i,
                    "name": self.gpu_names[i] if i < len(self.gpu_names) else "Unknown",
                    "vram_total_gb": self.vram_per_gpu[i] if i < len(self.vram_per_gpu) else 0,
                    "vram_allocated_gb": allocated,
                    "vram_reserved_gb": reserved,
                    "vram_free_gb": free,
                    "utilization_percent": (reserved / self.vram_per_gpu[i] * 100) if i < len(self.vram_per_gpu) and self.vram_per_gpu[i] > 0 else 0
                })

        return stats

    async def cleanup(self):
        """
        Cleanup de recursos GPU

        Libera cache e memória alocada
        """
        if not TORCH_AVAILABLE or not self.initialized:
            return

        try:
            if torch.cuda.is_available():
                for i in range(self.num_gpus):
                    with torch.cuda.device(i):
                        torch.cuda.empty_cache()
                        torch.cuda.synchronize()

                logger.info("🧹 GPU cache cleared")

        except Exception as e:
            logger.error(f"❌ Failed to cleanup GPU: {e}")

    def allocate_memory(self, task: GPUTask, size_gb: float) -> bool:
        """
        Verifica se há memória disponível para alocar

        Args:
            task: Tarefa que precisa de memória
            size_gb: Tamanho em GB necessário

        Returns:
            True se há memória disponível
        """
        if not TORCH_AVAILABLE or not self.initialized:
            return False

        gpu_id = self.task_assignment.get(task, 0)

        if gpu_id >= len(self.vram_available):
            return False

        available = self.vram_available[gpu_id]

        if available >= size_gb:
            logger.debug(
                f"✅ Memory allocation OK: {size_gb:.2f}GB on GPU {gpu_id} "
                f"({available:.2f}GB available)"
            )
            return True
        else:
            logger.warning(
                f"⚠️ Insufficient memory: need {size_gb:.2f}GB, "
                f"only {available:.2f}GB available on GPU {gpu_id}"
            )
            return False

    def get_multi_gpu_config(self) -> Optional[Dict[str, Any]]:
        """
        Retorna configuração para PyTorch DistributedDataParallel

        Returns:
            Dict com configuração DDP ou None se não aplicável
        """
        if not TORCH_AVAILABLE or self.num_gpus < 2:
            return None

        return {
            "world_size": self.num_gpus,
            "backend": "nccl",  # NVIDIA Collective Communications Library
            "init_method": "env://",
            "device_ids": list(range(self.num_gpus))
        }


# Singleton global para o plugin
_gpu_manager: Optional[BiomaterialsGPUManager] = None


def get_gpu_manager() -> BiomaterialsGPUManager:
    """
    Retorna instância singleton do GPU Manager

    Returns:
        BiomaterialsGPUManager
    """
    global _gpu_manager

    if _gpu_manager is None:
        _gpu_manager = BiomaterialsGPUManager()

    return _gpu_manager
