import importlib
import importlib.util
from pathlib import Path
from typing import Dict, Any, Optional
import inspect


class Autoloader:
    """
    Recursively discovers and loads classes from filesystem paths.
    Maps class names to their fully qualified module paths.
    """
    
    def __init__(self, logger=None):
        self.logger = logger
        self.class_map: Dict[str, str] = {}  # Maps class name -> FQN
    
    def register_paths(self, *paths: str) -> "Autoloader":
        """
        Recursively scan paths and register all classes found.
        
        Args:
            *paths: Absolute or relative filesystem paths to scan
            
        Example:
            autoloader.register_paths(
                '/usr/lib/cgi-bin/app/controllers',
                '/usr/lib/cgi-bin/app/models'
            )
        """
        for path_str in paths:
            path = Path(path_str)
            if not path.exists():
                self._log(f"WARNING: Path does not exist: {path_str}")
                continue
            
            self._scan_directory(path)
        
        return self
    
    def _scan_directory(self, path: Path, package_prefix: str = "") -> None:
        """Recursively scan directory for Python classes"""
        try:
            for item in path.iterdir():
                if item.name.startswith('_') or item.name.startswith('.'):
                    continue
                
                if item.is_dir():
                    # Build package prefix
                    new_prefix = f"{package_prefix}.{item.name}" if package_prefix else item.name
                    self._scan_directory(item, new_prefix)
                
                elif item.suffix == '.py' and item.name != '__init__.py':
                    # Found a Python file, extract classes
                    self._extract_classes_from_file(item, package_prefix)
        
        except Exception as e:
            self._log(f"ERROR scanning {path}: {e}")
    
    def _extract_classes_from_file(self, file_path: Path, package_prefix: str) -> None:
        """Extract all classes from a Python file and register them"""
        try:
            # Build module name from file path
            module_name = file_path.stem
            if package_prefix:
                fqn_module = f"{package_prefix}.{module_name}"
            else:
                fqn_module = module_name
            
            # Load the module
            spec = importlib.util.spec_from_file_location(fqn_module, file_path)
            if spec is None or spec.loader is None:
                return
            
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            # Find all classes defined in this module
            for name, obj in inspect.getmembers(module, inspect.isclass):
                # Only register classes defined in this module (not imported ones)
                if obj.__module__ == module.__name__:
                    self.class_map[name] = f"{fqn_module}.{name}"
                    self._log(f"Registered: {name} -> {fqn_module}.{name}")
        
        except Exception as e:
            self._log(f"ERROR extracting classes from {file_path}: {e}")
    
    def resolve_handler(self, handler) -> str:
        """
        Resolve a handler (from routes config) to FQN format.
        
        Converts:
        - "ControllerName@method" -> "app.controllers.routes.ControllerName@method"
        - ["ControllerName", "method"] -> "app.controllers.routes.ControllerName@method"
        
        Returns:
            Fully qualified handler string or original handler if unresolvable
        """
        controller_name = None
        method = None
        
        if isinstance(handler, list) and len(handler) == 2:
            controller_name, method = handler
        elif isinstance(handler, str) and '@' in handler:
            controller_name, method = handler.split('@', 1)
        else:
            # Can't resolve, return as-is
            return handler
        
        # Resolve controller name to FQN
        fqn = self.resolve(controller_name)
        if fqn:
            return f"{fqn}@{method}"
        else:
            self._log(f"WARNING: Could not resolve controller {controller_name}")
            return handler
    
    def resolve(self, class_name: str) -> Optional[str]:
        """
        Resolve a class name to its fully qualified module path.
        
        Args:
            class_name: Simple class name
            
        Returns:
            Fully qualified module path or None if not found
        """
        return self.class_map.get(class_name)
    def get(self, class_name: str) -> Optional[type]:
        """
        Get the actual class object by name.
        
        Args:
            class_name: Simple class name
            
        Returns:
            The class object or None if not found
        """
        fqn = self.resolve(class_name)
        if not fqn:
            return None
        
        try:
            module_path, name = fqn.rsplit('.', 1)
            module = importlib.import_module(module_path)
            return getattr(module, name, None)
        except Exception as e:
            self._log(f"ERROR loading class {class_name}: {e}")
            return None
    
    def get_all(self) -> Dict[str, str]:
        """Return the entire class map"""
        return self.class_map.copy()
    
    def _log(self, message: str) -> None:
        """Log message if logger is available"""
        if self.logger:
            self.logger.log(message)
        else:
            print(message)
