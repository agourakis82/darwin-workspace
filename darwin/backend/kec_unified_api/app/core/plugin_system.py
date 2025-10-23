"""
DARWIN Plugin System - Core Infrastructure
===========================================

Modular plugin architecture supporting:
- Dynamic plugin discovery & loading
- Dependency resolution
- Version compatibility checking
- Lifecycle management (init, shutdown, health)
- API route registration
- Inter-plugin communication
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional, Callable, Set
from pathlib import Path
from enum import Enum
import yaml
import importlib
import logging
from packaging import version
import sys

logger = logging.getLogger(__name__)


class PluginStatus(Enum):
    """Plugin lifecycle status"""
    DISCOVERED = "discovered"
    LOADED = "loaded"
    INITIALIZED = "initialized"
    ACTIVE = "active"
    DISABLED = "disabled"
    ERROR = "error"


@dataclass
class PluginDependency:
    """Plugin dependency specification"""
    name: str
    version_spec: str  # e.g., ">=1.5.0,<2.0.0"
    optional: bool = False


@dataclass
class PluginMetadata:
    """Plugin metadata from plugin.yaml"""
    name: str
    version: str
    darwin_core_version: str
    author: str
    license: str
    description: str
    entry_point: str
    
    # API routes
    api_routes: List[Dict[str, Any]] = field(default_factory=list)
    
    # Dependencies
    plugin_dependencies: List[PluginDependency] = field(default_factory=list)
    python_dependencies: List[str] = field(default_factory=list)
    
    # Capabilities
    capabilities: List[str] = field(default_factory=list)
    
    # Configuration
    config_schema: Optional[Dict[str, Any]] = None
    
    @classmethod
    def from_yaml(cls, yaml_path: Path) -> "PluginMetadata":
        """Load metadata from plugin.yaml"""
        with open(yaml_path) as f:
            data = yaml.safe_load(f)
        
        # Parse plugin dependencies
        plugin_deps = []
        if "dependencies" in data and "plugins" in data["dependencies"]:
            for dep_spec in data["dependencies"]["plugins"]:
                if isinstance(dep_spec, str):
                    # Simple format: "darwin-plugin-pbpk>=1.5.0"
                    name, ver = dep_spec.split(">=") if ">=" in dep_spec else (dep_spec, "0.0.0")
                    plugin_deps.append(PluginDependency(name=name, version_spec=f">={ver}"))
                elif isinstance(dep_spec, dict):
                    # Dict format: {name: ..., version: ..., optional: ...}
                    plugin_deps.append(PluginDependency(**dep_spec))
        
        # Parse Python dependencies
        python_deps = data.get("dependencies", {}).get("python", [])
        
        return cls(
            name=data["name"],
            version=data["version"],
            darwin_core_version=data["darwin_core_version"],
            author=data["author"],
            license=data["license"],
            description=data["description"],
            entry_point=data["entry_point"],
            api_routes=data.get("api_routes", []),
            plugin_dependencies=plugin_deps,
            python_dependencies=python_deps,
            capabilities=data.get("capabilities", []),
            config_schema=data.get("config_schema"),
        )


class BasePlugin(ABC):
    """
    Base class for all DARWIN plugins
    
    All plugins must inherit from this class and implement the abstract methods.
    """
    
    def __init__(self, plugin_path: Path, config: Optional[Dict[str, Any]] = None):
        self.plugin_path = plugin_path
        self.config = config or {}
        self.metadata = self._load_metadata()
        self.status = PluginStatus.DISCOVERED
        self._logger = logging.getLogger(f"plugin.{self.metadata.name}")
    
    def _load_metadata(self) -> PluginMetadata:
        """Load plugin.yaml"""
        yaml_path = self.plugin_path / "plugin.yaml"
        if not yaml_path.exists():
            raise FileNotFoundError(f"plugin.yaml not found in {self.plugin_path}")
        return PluginMetadata.from_yaml(yaml_path)
    
    @abstractmethod
    def initialize(self) -> bool:
        """
        Initialize plugin resources
        
        Returns:
            True if initialization successful, False otherwise
        """
        pass
    
    @abstractmethod
    def shutdown(self):
        """Cleanup plugin resources"""
        pass
    
    @abstractmethod
    def health_check(self) -> bool:
        """
        Check if plugin is healthy
        
        Returns:
            True if healthy, False otherwise
        """
        pass
    
    def get_routes(self):
        """
        Return FastAPI routes for this plugin
        
        Returns:
            List of (path, router) tuples
        """
        return []
    
    def get_capabilities(self) -> List[str]:
        """
        Return list of capabilities provided by this plugin
        
        Returns:
            List of capability names
        """
        return self.metadata.capabilities
    
    def get_info(self) -> Dict[str, Any]:
        """Get plugin information"""
        return {
            "name": self.metadata.name,
            "version": self.metadata.version,
            "author": self.metadata.author,
            "description": self.metadata.description,
            "status": self.status.value,
            "capabilities": self.get_capabilities(),
        }


class PluginRegistry:
    """
    Central registry for all discovered plugins
    """
    
    def __init__(self):
        self._plugins: Dict[str, BasePlugin] = {}
        self._plugin_order: List[str] = []  # For dependency resolution
    
    def register(self, plugin: BasePlugin):
        """Register a plugin"""
        self._plugins[plugin.metadata.name] = plugin
        logger.info(f"Registered plugin: {plugin.metadata.name} v{plugin.metadata.version}")
    
    def get(self, name: str) -> Optional[BasePlugin]:
        """Get a plugin by name"""
        return self._plugins.get(name)
    
    def list(self) -> List[BasePlugin]:
        """List all registered plugins"""
        return list(self._plugins.values())
    
    def remove(self, name: str):
        """Remove a plugin from registry"""
        if name in self._plugins:
            del self._plugins[name]
            logger.info(f"Removed plugin: {name}")


class PluginManager:
    """
    Manages plugin lifecycle: discovery, loading, initialization, activation
    """
    
    def __init__(self, plugin_root: Path, core_version: str = "2.0.0"):
        self.plugin_root = plugin_root
        self.core_version = core_version
        self.registry = PluginRegistry()
        self._initialized = False
    
    def discover_plugins(self) -> List[Path]:
        """
        Auto-discover plugins in plugin_root directory
        
        Returns:
            List of plugin paths
        """
        discovered = []
        
        if not self.plugin_root.exists():
            logger.warning(f"Plugin root does not exist: {self.plugin_root}")
            return discovered
        
        for plugin_dir in self.plugin_root.iterdir():
            if plugin_dir.is_dir() and (plugin_dir / "plugin.yaml").exists():
                discovered.append(plugin_dir)
                logger.info(f"Discovered plugin: {plugin_dir.name}")
        
        return discovered
    
    def load_plugin(self, plugin_path: Path) -> Optional[BasePlugin]:
        """
        Load a plugin from path
        
        Steps:
        1. Load plugin.yaml
        2. Check darwin_core_version compatibility
        3. Import entry point
        4. Instantiate plugin class
        5. Register in registry
        
        Returns:
            Plugin instance or None if loading failed
        """
        try:
            # Load metadata
            metadata = PluginMetadata.from_yaml(plugin_path / "plugin.yaml")
            
            # Check core version compatibility
            if not self._check_version_compatibility(metadata.darwin_core_version, self.core_version):
                logger.error(
                    f"Plugin {metadata.name} requires core version {metadata.darwin_core_version}, "
                    f"but current core is {self.core_version}"
                )
                return None
            
            # Import entry point
            # Format: "module.path:ClassName"
            module_path, class_name = metadata.entry_point.split(":")
            
            # Add plugin path to sys.path temporarily
            plugin_parent = str(plugin_path.parent)
            if plugin_parent not in sys.path:
                sys.path.insert(0, plugin_parent)
            
            # Import module
            module = importlib.import_module(f"{plugin_path.name}.{module_path}")
            plugin_class = getattr(module, class_name)
            
            # Instantiate plugin
            plugin = plugin_class(plugin_path=plugin_path)
            plugin.status = PluginStatus.LOADED
            
            # Register
            self.registry.register(plugin)
            
            logger.info(f"Loaded plugin: {metadata.name} v{metadata.version}")
            return plugin
            
        except Exception as e:
            logger.error(f"Failed to load plugin from {plugin_path}: {e}", exc_info=True)
            return None
    
    def _check_version_compatibility(self, required_version: str, current_version: str) -> bool:
        """
        Check if current version satisfies required version
        
        Format: ">=2.0.0" or ">=2.0.0,<3.0.0"
        """
        try:
            current = version.parse(current_version)
            
            # Parse version spec
            if "," in required_version:
                # Multiple constraints
                specs = required_version.split(",")
            else:
                specs = [required_version]
            
            for spec in specs:
                spec = spec.strip()
                if spec.startswith(">="):
                    required = version.parse(spec[2:])
                    if current < required:
                        return False
                elif spec.startswith(">"):
                    required = version.parse(spec[1:])
                    if current <= required:
                        return False
                elif spec.startswith("<="):
                    required = version.parse(spec[2:])
                    if current > required:
                        return False
                elif spec.startswith("<"):
                    required = version.parse(spec[1:])
                    if current >= required:
                        return False
                elif spec.startswith("=="):
                    required = version.parse(spec[2:])
                    if current != required:
                        return False
            
            return True
            
        except Exception as e:
            logger.error(f"Version compatibility check failed: {e}")
            return False
    
    def resolve_dependencies(self, plugins: List[BasePlugin]) -> List[BasePlugin]:
        """
        Resolve plugin dependencies and return ordered list
        
        Uses topological sort to ensure dependencies are loaded first.
        """
        # Build dependency graph
        graph: Dict[str, Set[str]] = {}
        plugin_map: Dict[str, BasePlugin] = {}
        
        for plugin in plugins:
            graph[plugin.metadata.name] = set()
            plugin_map[plugin.metadata.name] = plugin
            
            for dep in plugin.metadata.plugin_dependencies:
                if not dep.optional:
                    graph[plugin.metadata.name].add(dep.name)
        
        # Topological sort (Kahn's algorithm)
        in_degree = {name: 0 for name in graph}
        for name in graph:
            for dep in graph[name]:
                if dep in in_degree:
                    in_degree[dep] += 1
        
        queue = [name for name in in_degree if in_degree[name] == 0]
        ordered = []
        
        while queue:
            name = queue.pop(0)
            ordered.append(name)
            
            for neighbor in graph[name]:
                if neighbor in in_degree:
                    in_degree[neighbor] -= 1
                    if in_degree[neighbor] == 0:
                        queue.append(neighbor)
        
        # Check for cycles
        if len(ordered) != len(graph):
            logger.error("Circular dependency detected in plugins!")
            return plugins  # Return original order
        
        # Return plugins in dependency order
        return [plugin_map[name] for name in ordered if name in plugin_map]
    
    def initialize_all(self) -> bool:
        """
        Initialize all registered plugins
        
        Returns:
            True if all plugins initialized successfully
        """
        plugins = self.registry.list()
        
        # Resolve dependencies
        ordered_plugins = self.resolve_dependencies(plugins)
        
        success = True
        for plugin in ordered_plugins:
            try:
                logger.info(f"Initializing plugin: {plugin.metadata.name}")
                if plugin.initialize():
                    plugin.status = PluginStatus.INITIALIZED
                    logger.info(f"Initialized plugin: {plugin.metadata.name}")
                else:
                    plugin.status = PluginStatus.ERROR
                    logger.error(f"Failed to initialize plugin: {plugin.metadata.name}")
                    success = False
            except Exception as e:
                plugin.status = PluginStatus.ERROR
                logger.error(f"Error initializing plugin {plugin.metadata.name}: {e}", exc_info=True)
                success = False
        
        self._initialized = success
        return success
    
    def activate_plugin(self, name: str) -> bool:
        """
        Activate a specific plugin
        
        Returns:
            True if activation successful
        """
        plugin = self.registry.get(name)
        if not plugin:
            logger.error(f"Plugin not found: {name}")
            return False
        
        if plugin.status != PluginStatus.INITIALIZED:
            logger.error(f"Plugin {name} must be initialized before activation")
            return False
        
        plugin.status = PluginStatus.ACTIVE
        logger.info(f"Activated plugin: {name}")
        return True
    
    def deactivate_plugin(self, name: str) -> bool:
        """
        Deactivate a specific plugin
        
        Returns:
            True if deactivation successful
        """
        plugin = self.registry.get(name)
        if not plugin:
            logger.error(f"Plugin not found: {name}")
            return False
        
        plugin.status = PluginStatus.DISABLED
        logger.info(f"Deactivated plugin: {name}")
        return True
    
    def shutdown_all(self):
        """Shutdown all plugins"""
        for plugin in self.registry.list():
            try:
                logger.info(f"Shutting down plugin: {plugin.metadata.name}")
                plugin.shutdown()
                plugin.status = PluginStatus.DISABLED
            except Exception as e:
                logger.error(f"Error shutting down plugin {plugin.metadata.name}: {e}")
    
    def health_check_all(self) -> Dict[str, bool]:
        """
        Run health checks on all active plugins
        
        Returns:
            Dict mapping plugin name to health status
        """
        results = {}
        for plugin in self.registry.list():
            if plugin.status == PluginStatus.ACTIVE:
                try:
                    results[plugin.metadata.name] = plugin.health_check()
                except Exception as e:
                    logger.error(f"Health check failed for {plugin.metadata.name}: {e}")
                    results[plugin.metadata.name] = False
        return results
    
    def get_plugin_info(self) -> List[Dict[str, Any]]:
        """Get information about all registered plugins"""
        return [plugin.get_info() for plugin in self.registry.list()]


# Global plugin manager instance
_plugin_manager: Optional[PluginManager] = None


def get_plugin_manager() -> PluginManager:
    """Get the global plugin manager instance"""
    global _plugin_manager
    if _plugin_manager is None:
        raise RuntimeError("PluginManager not initialized. Call initialize_plugin_system() first.")
    return _plugin_manager


def initialize_plugin_system(plugin_root: Path, core_version: str = "2.0.0") -> PluginManager:
    """
    Initialize the plugin system
    
    Args:
        plugin_root: Root directory containing plugins
        core_version: DARWIN core version
    
    Returns:
        PluginManager instance
    """
    global _plugin_manager
    _plugin_manager = PluginManager(plugin_root, core_version)
    
    # Auto-discover and load plugins
    discovered = _plugin_manager.discover_plugins()
    for plugin_path in discovered:
        _plugin_manager.load_plugin(plugin_path)
    
    # Initialize all plugins
    _plugin_manager.initialize_all()
    
    return _plugin_manager



