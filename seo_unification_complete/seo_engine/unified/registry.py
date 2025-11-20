"""
Plugin registry for modular SEO analysis
This allows any module to register itself and be auto-discovered
"""
from typing import Dict, Callable, Any, List
from dataclasses import dataclass
from ..utils.logger import get_logger

@dataclass
class ModuleInfo:
    """Information about a registered module"""
    name: str
    description: str
    analyze_func: Callable
    priority: int = 50  # Lower runs first
    enabled: bool = True
    dependencies: List[str] = None
    
    def __post_init__(self):
        if self.dependencies is None:
            self.dependencies = []

class PluginRegistry:
    """Global registry for SEO analysis modules"""
    
    def __init__(self):
        self.modules: Dict[str, ModuleInfo] = {}
        self.logger = get_logger()
    
    def register(
        self,
        name: str,
        description: str,
        analyze_func: Callable,
        priority: int = 50,
        enabled: bool = True,
        dependencies: List[str] = None
    ):
        """Register a new analysis module"""
        module_info = ModuleInfo(
            name=name,
            description=description,
            analyze_func=analyze_func,
            priority=priority,
            enabled=enabled,
            dependencies=dependencies or []
        )
        
        self.modules[name] = module_info
        self.logger.debug(f"Registered module: {name}")
    
    def get_module(self, name: str) -> ModuleInfo:
        """Get module info by name"""
        return self.modules.get(name)
    
    def list_modules(self, enabled_only: bool = False) -> List[ModuleInfo]:
        """List all registered modules"""
        modules = list(self.modules.values())
        
        if enabled_only:
            modules = [m for m in modules if m.enabled]
        
        # Sort by priority
        modules.sort(key=lambda m: m.priority)
        
        return modules
    
    def enable_module(self, name: str):
        """Enable a module"""
        if name in self.modules:
            self.modules[name].enabled = True
    
    def disable_module(self, name: str):
        """Disable a module"""
        if name in self.modules:
            self.modules[name].enabled = False
    
    def analyze_all(self, domain: str, soup, raw_html: str, context: Dict) -> Dict[str, Any]:
        """
        Run all enabled modules and collect results
        
        Args:
            domain: Domain being analyzed
            soup: BeautifulSoup object
            raw_html: Raw HTML string
            context: Shared context dict (contains basic metrics, etc)
        
        Returns:
            Dict with results from all modules
        """
        results = {}
        modules = self.list_modules(enabled_only=True)
        
        self.logger.info(f"Running {len(modules)} analysis modules...")
        
        for module in modules:
            try:
                self.logger.debug(f"Running module: {module.name}")
                
                # Check dependencies
                for dep in module.dependencies:
                    if dep not in results:
                        self.logger.warning(
                            f"Module {module.name} depends on {dep} which hasn't run yet"
                        )
                
                # Run analysis
                result = module.analyze_func(domain, soup, raw_html, context)
                results[module.name] = result
                
            except Exception as e:
                self.logger.error(f"Module {module.name} failed: {str(e)}")
                results[module.name] = {
                    'error': str(e),
                    'status': 'failed'
                }
        
        return results

# Global registry instance
_registry = PluginRegistry()

def get_registry() -> PluginRegistry:
    """Get the global plugin registry"""
    return _registry

def register_module(
    name: str,
    description: str,
    priority: int = 50,
    enabled: bool = True,
    dependencies: List[str] = None
):
    """
    Decorator to register a module's analyze function
    
    Usage:
        @register_module('my_module', 'Does cool stuff', priority=10)
        def analyze(domain, soup, raw_html, context):
            return {'result': 'data'}
    """
    def decorator(func: Callable):
        get_registry().register(
            name=name,
            description=description,
            analyze_func=func,
            priority=priority,
            enabled=enabled,
            dependencies=dependencies
        )
        return func
    
    return decorator
