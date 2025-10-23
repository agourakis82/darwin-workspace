"""
DARWIN Plugin System - Base Classes
Permite adicionar módulos especializados sem modificar o core
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from pydantic import BaseModel
from fastapi import APIRouter
from datetime import datetime, timezone


class PluginMetadata(BaseModel):
    """Metadata de cada plugin"""
    id: str
    name: str
    version: str
    description: str
    author: str
    requires_gpu: bool = False
    requires_gpu_count: int = 0
    min_vram_gb: int = 0
    dependencies: List[str] = []
    routes_prefix: str  # Ex: "/api/v1/plugins/biomaterials"
    enabled: bool = True
    frontend_route: Optional[str] = None
    created_at: datetime = None

    def __init__(self, **data):
        if 'created_at' not in data:
            data['created_at'] = datetime.now(timezone.utc)
        super().__init__(**data)


class DarwinPlugin(ABC):
    """
    Classe base para todos os plugins DARWIN

    Cada plugin deve herdar desta classe e implementar:
    - get_metadata() - Retorna metadata do plugin
    - get_router() - Retorna FastAPI router
    - on_load() (opcional) - Hook executado quando plugin é carregado
    - on_unload() (opcional) - Hook executado quando plugin é descarregado

    Example:
        class MyPlugin(DarwinPlugin):
            def get_metadata(self):
                return PluginMetadata(
                    id="myplugin",
                    name="My Plugin",
                    version="1.0.0",
                    ...
                )

            def get_router(self):
                router = APIRouter()

                @router.get("/hello")
                async def hello():
                    return {"message": "Hello from plugin!"}

                return router
    """

    @abstractmethod
    def get_metadata(self) -> PluginMetadata:
        """
        Retorna metadata do plugin

        Returns:
            PluginMetadata com informações do plugin
        """
        raise NotImplementedError("Plugin must implement get_metadata()")

    @abstractmethod
    def get_router(self) -> APIRouter:
        """
        Retorna FastAPI router do plugin

        Returns:
            APIRouter com todos os endpoints do plugin
        """
        raise NotImplementedError("Plugin must implement get_router()")

    async def on_load(self):
        """
        Hook executado quando plugin é carregado

        Use para:
        - Inicializar recursos (GPU, DB connections, etc)
        - Carregar modelos ML
        - Setup de serviços
        """
        pass

    async def on_unload(self):
        """
        Hook executado quando plugin é descarregado

        Use para:
        - Cleanup de recursos
        - Fechar conexões
        - Liberar memória GPU
        """
        pass

    def get_frontend_config(self) -> Dict[str, Any]:
        """
        Retorna configuração para frontend

        Returns:
            Dict com configuração de menu, componentes, etc

        Example:
            {
                "menu_item": {
                    "label": "My Plugin",
                    "icon": "Microscope",
                    "href": "/plugins/myplugin",
                    "badge": "Plugin"
                },
                "dashboard_widgets": [
                    "components/plugins/myplugin/Widget1.tsx"
                ]
            }
        """
        return {}

    def get_health_status(self) -> Dict[str, Any]:
        """
        Retorna status de saúde do plugin

        Returns:
            Dict com status e informações de saúde
        """
        metadata = self.get_metadata()
        return {
            "plugin_id": metadata.id,
            "status": "healthy",
            "enabled": metadata.enabled
        }


class PluginException(Exception):
    """Exceção base para erros de plugins"""
    pass


class PluginLoadError(PluginException):
    """Erro ao carregar plugin"""
    pass


class PluginUnloadError(PluginException):
    """Erro ao descarregar plugin"""
    pass


class PluginNotFoundError(PluginException):
    """Plugin não encontrado"""
    pass


class PluginRequirementError(PluginException):
    """Requisitos do plugin não satisfeitos (ex: GPU não disponível)"""
    pass
