"""
DARWIN Plugin System - Plugin Manager
Gerencia descoberta, carregamento e descarregamento de plugins
"""

import importlib
import logging
from typing import Dict, List, Optional, Tuple
from pathlib import Path
from fastapi import APIRouter

from .base import (
    DarwinPlugin,
    PluginMetadata,
    PluginLoadError,
    PluginUnloadError,
    PluginNotFoundError,
    PluginRequirementError
)

logger = logging.getLogger(__name__)


class PluginManager:
    """
    Gerenciador central de plugins DARWIN

    Responsável por:
    - Descobrir plugins disponíveis
    - Carregar/descarregar plugins dinamicamente
    - Validar requisitos (GPU, RAM, dependências)
    - Registrar routers no FastAPI
    - Fornecer informações sobre plugins

    Usage:
        manager = get_plugin_manager()
        await manager.load_plugin("biomaterials")
        routers = manager.get_all_routers()
    """

    def __init__(self):
        self.plugins: Dict[str, DarwinPlugin] = {}
        self.plugin_dir = Path(__file__).parent
        logger.info("🔌 PluginManager initialized")

    def discover_plugins(self) -> List[str]:
        """
        Descobre plugins disponíveis na pasta plugins/

        Returns:
            Lista de IDs de plugins descobertos

        Example:
            >>> manager.discover_plugins()
            ['biomaterials', 'neuroscience', 'quantum']
        """
        if not self.plugin_dir.exists():
            logger.warning(f"Plugin directory not found: {self.plugin_dir}")
            return []

        plugin_folders = [
            p.name for p in self.plugin_dir.iterdir()
            if p.is_dir()
            and not p.name.startswith("_")
            and not p.name.startswith(".")
            and (p / "plugin.py").exists()
        ]

        logger.info(f"📦 Discovered {len(plugin_folders)} plugins: {plugin_folders}")
        return plugin_folders

    async def load_plugin(self, plugin_id: str) -> bool:
        """
        Carrega um plugin dinamicamente

        Args:
            plugin_id: ID do plugin (nome da pasta)

        Returns:
            True se carregado com sucesso, False caso contrário

        Raises:
            PluginLoadError: Se falhar ao carregar
            PluginRequirementError: Se requisitos não forem atendidos
        """
        try:
            # Check if already loaded
            if plugin_id in self.plugins:
                logger.warning(f"⚠️ Plugin {plugin_id} already loaded")
                return True

            logger.info(f"🔄 Loading plugin: {plugin_id}")

            # Import plugin module
            try:
                module = importlib.import_module(f"app.plugins.{plugin_id}.plugin")
            except ImportError as e:
                raise PluginLoadError(f"Failed to import plugin {plugin_id}: {e}")

            # Find plugin class (convention: PluginIdPlugin)
            # Convert snake_case to CamelCase (e.g., complex_systems -> ComplexSystemsPlugin)
            plugin_class_name = ''.join(word.capitalize() for word in plugin_id.split('_')) + 'Plugin'
            if not hasattr(module, plugin_class_name):
                raise PluginLoadError(
                    f"Plugin class {plugin_class_name} not found in {plugin_id}/plugin.py"
                )

            # Instantiate plugin
            plugin_class = getattr(module, plugin_class_name)
            plugin = plugin_class()

            # Verify it's a DarwinPlugin
            if not isinstance(plugin, DarwinPlugin):
                raise PluginLoadError(
                    f"Plugin class must inherit from DarwinPlugin"
                )

            # Get metadata
            metadata = plugin.get_metadata()

            # Validate requirements
            self._validate_requirements(metadata)

            # Call on_load hook
            await plugin.on_load()

            # Store plugin
            self.plugins[plugin_id] = plugin

            logger.info(f"✅ Loaded plugin: {metadata.name} v{metadata.version}")
            return True

        except PluginRequirementError:
            raise
        except Exception as e:
            logger.error(f"❌ Failed to load plugin {plugin_id}: {e}")
            raise PluginLoadError(f"Failed to load plugin {plugin_id}: {e}")

    def _validate_requirements(self, metadata: PluginMetadata):
        """
        Valida requisitos do plugin (GPU, RAM, etc)

        Args:
            metadata: Metadata do plugin

        Raises:
            PluginRequirementError: Se requisitos não forem atendidos
        """
        # Check GPU requirements
        if metadata.requires_gpu:
            try:
                import torch
                available_gpus = torch.cuda.device_count()

                if available_gpus == 0:
                    raise PluginRequirementError(
                        f"Plugin {metadata.name} requires GPU, but none available"
                    )

                if available_gpus < metadata.requires_gpu_count:
                    raise PluginRequirementError(
                        f"Plugin {metadata.name} requires {metadata.requires_gpu_count} GPUs, "
                        f"but only {available_gpus} available"
                    )

                # Check VRAM
                vram_gb = None
                if available_gpus > 0:
                    try:
                        vram_gb = torch.cuda.get_device_properties(0).total_memory / 1e9
                    except Exception as device_error:
                        logger.debug(f"Unable to read GPU VRAM info: {device_error}")

                if metadata.min_vram_gb > 0:
                    if vram_gb is None:
                        raise PluginRequirementError(
                            f"Plugin {metadata.name} requires {metadata.min_vram_gb}GB VRAM, "
                            "but VRAM information is unavailable"
                        )
                    if vram_gb < metadata.min_vram_gb:
                        raise PluginRequirementError(
                            f"Plugin {metadata.name} requires {metadata.min_vram_gb}GB VRAM, "
                            f"but only {vram_gb:.1f}GB available"
                        )

                log_msg = f"✅ GPU requirements satisfied: {available_gpus} GPUs"
                if vram_gb is not None:
                    log_msg += f", {vram_gb:.1f}GB VRAM"
                logger.info(log_msg)

            except ImportError:
                raise PluginRequirementError(
                    f"Plugin {metadata.name} requires PyTorch for GPU support"
                )

    async def unload_plugin(self, plugin_id: str) -> bool:
        """
        Descarrega um plugin

        Args:
            plugin_id: ID do plugin

        Returns:
            True se descarregado com sucesso

        Raises:
            PluginNotFoundError: Se plugin não estiver carregado
        """
        if plugin_id not in self.plugins:
            raise PluginNotFoundError(f"Plugin {plugin_id} not loaded")

        try:
            plugin = self.plugins[plugin_id]
            metadata = plugin.get_metadata()

            logger.info(f"🔄 Unloading plugin: {metadata.name}")

            # Call on_unload hook
            await plugin.on_unload()

            # Remove from registry
            del self.plugins[plugin_id]

            logger.info(f"🔌 Unloaded plugin: {metadata.name}")
            return True

        except Exception as e:
            logger.error(f"❌ Failed to unload plugin {plugin_id}: {e}")
            raise PluginUnloadError(f"Failed to unload plugin {plugin_id}: {e}")

    def get_plugin(self, plugin_id: str) -> Optional[DarwinPlugin]:
        """
        Retorna instância de um plugin

        Args:
            plugin_id: ID do plugin

        Returns:
            Instância do plugin ou None
        """
        return self.plugins.get(plugin_id)

    def list_plugins(self) -> List[PluginMetadata]:
        """
        Lista todos os plugins carregados

        Returns:
            Lista de metadata dos plugins
        """
        return [p.get_metadata() for p in self.plugins.values()]

    def get_all_routers(self) -> List[Tuple[APIRouter, str]]:
        """
        Retorna todos os routers dos plugins para registro no main.py

        Returns:
            Lista de tuplas (router, prefix)

        Example:
            >>> for router, prefix in manager.get_all_routers():
            ...     app.include_router(router, prefix=prefix)
        """
        routers = []
        for plugin in self.plugins.values():
            metadata = plugin.get_metadata()
            if metadata.enabled:
                router = plugin.get_router()
                routers.append((router, metadata.routes_prefix))
                logger.debug(f"📍 Router registered: {metadata.routes_prefix}")

        return routers

    def get_enabled_plugins(self) -> List[str]:
        """
        Retorna IDs de plugins habilitados

        Returns:
            Lista de plugin IDs
        """
        return [
            plugin_id
            for plugin_id, plugin in self.plugins.items()
            if plugin.get_metadata().enabled
        ]

    def get_stats(self) -> Dict[str, any]:
        """
        Retorna estatísticas do sistema de plugins

        Returns:
            Dict com estatísticas
        """
        return {
            "total_loaded": len(self.plugins),
            "total_enabled": len(self.get_enabled_plugins()),
            "plugins": [
                {
                    "id": metadata.id,
                    "name": metadata.name,
                    "version": metadata.version,
                    "enabled": metadata.enabled,
                    "requires_gpu": metadata.requires_gpu
                }
                for metadata in self.list_plugins()
            ]
        }


# Singleton global
_plugin_manager: Optional[PluginManager] = None


def get_plugin_manager() -> PluginManager:
    """
    Retorna instância singleton do PluginManager

    Returns:
        PluginManager singleton
    """
    global _plugin_manager

    if _plugin_manager is None:
        _plugin_manager = PluginManager()

    return _plugin_manager
