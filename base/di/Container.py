import yaml
import inspect
import importlib
from typing import Any, Callable, Dict, Optional

class AppException(Exception):
    pass                 



class Container:
    def __init__(self):
        self._bindings: Dict[str, Any] = {}
        self._instances: Dict[str, Any] = {}
        self._aliases: Dict[str, str] = {}
        self._props: Dict[str, Any] = {}
        self._binding_params: Dict[str, Dict] = {}  # Store params for bindings
        self._is_singleton: Dict[str, bool] = {}  # Track singleton status
    
    # ---------- Aliases ----------

    def alias(self, alias: Any, fqn: Any) -> None:
        """Register an alias for a fully qualified name
        
        Args:
            alias: String or class to use as alias
            fqn: String or class to resolve to
        """
        alias_key = self._normalize_key(alias)
        fqn_key = self._normalize_key(fqn)
        self._aliases[alias_key] = fqn_key

    # ---------- Bindings ----------

    def _normalize_key(self, key: Any) -> str:
        """Convert class or string to normalized key"""
        if inspect.isclass(key):
            return key.__name__
        return str(key)

    def bind(self, abstract: Any, concrete: Any, **params) -> None:
        """Bind abstract to concrete with optional parameters
        
        Args:
            abstract: String key or class (e.g., "Request" or Request)
            concrete: Implementation (string FQN, class, callable, or instance)
        """
        key = self._normalize_key(abstract)
        self._bindings[key] = concrete
        self._is_singleton[key] = False
        if params:
            self._binding_params[key] = params

    def singleton(self, abstract: Any, concrete: Any, **params) -> None:
        """Register singleton with optional parameters
        
        Args:
            abstract: String key or class (e.g., "Request" or Request)
            concrete: Implementation (string FQN, class, callable, or instance)
        """
        key = self._normalize_key(abstract)
        self._bindings[key] = concrete
        # If concrete is an instance object (not a string, class, or factory function), store it directly
        # Check if it's an instance by seeing if it's a class or string - if neither, it's likely an instance
        is_instance = not isinstance(concrete, str) and not inspect.isclass(concrete) and not (callable(concrete) and (inspect.isfunction(concrete) or inspect.ismethod(concrete) or inspect.isbuiltin(concrete)))
        if is_instance:
            self._instances[key] = concrete
        else:
            self._instances[key] = None
        self._is_singleton[key] = True
        if params:
            self._binding_params[key] = params

    def factory(self, abstract: Any, concrete: Any, **params) -> None:
        """Register factory (always creates new instance) with optional parameters
        
        Args:
            abstract: String key or class (e.g., "Request" or Request)
            concrete: Implementation (string FQN, class, callable, or instance)
        """
        self.bind(abstract, concrete, **params)

    # ---------- Properties ----------

    def add_property(self, name: str, value: Any) -> None:
        """Add a property to the container"""
        self._props[name] = value

    def remove_property(self, name: str) -> None:
        """Remove a property from the container"""
        self._props.pop(name, None)

    def get_property(self, name: str, default: Any = None) -> Any:
        """Get a property from the container"""
        return self._props.get(name, default)
    
    def get_props(self) -> Dict[str, Any]:
        """Get all properties"""
        return dict(self._props)

    def has_property(self, name: str) -> bool:
        """Check if property exists"""
        return name in self._props

    # ---------- Make / Resolve ----------

    def make(self, abstract: Any, **override_params) -> Any:
        """
        Resolve instance, merging binding params with override params
        
        Args:
            abstract: String key or class (e.g., "Request" or Request)
        
        Example:
            # Register with default params
            container.bind("FileLoader", FileLoader, base_path="/default")
            
            # Make with override
            loader = container.make("FileLoader", base_path="/custom")
            
            # Or using class reference
            loader = container.make(FileLoader, base_path="/custom")
        """
        key = self._normalize_key(abstract)
        
        # Check for existing singleton instance
        if key in self._instances and self._instances[key] is not None:
            return self._instances[key]

        # Get binding params (if any) and merge with override
        binding_params = self._binding_params.get(key, {}).copy()
        binding_params.update(override_params)
        
        # Resolve with merged params
        instance = self._resolve(key, binding_params)

        # Store singleton if registered as such
        if key in self._instances:
            self._instances[key] = instance

        return instance

    def _resolve(self, abstract: str, params: Dict) -> Any:
        """Resolve the concrete implementation"""
        # Resolve alias
        abstract = self._aliases.get(abstract, abstract)
        
        # Get concrete from bindings
        concrete = self._bindings.get(abstract, abstract)

        # Callable factory (lambda, function, or method)
        if callable(concrete) and not inspect.isclass(concrete):
            # Check signature to determine how to call
            sig = inspect.signature(concrete)
            param_names = list(sig.parameters.keys())
            
            # If first param is named 'container' or 'c', pass container
            if param_names and param_names[0] in ('container', 'c', 'cont'):
                return concrete(self, **params)
            else:
                # Otherwise just pass params
                return concrete(**params)

        # Already an object instance
        if not isinstance(concrete, str) and not inspect.isclass(concrete):
            return concrete

        # String (FQN) or class → build it
        return self._build(concrete, params)

    # ---------- Build / Autowire ----------

    def _build(self, concrete: Any, params: Dict) -> Any:
        """Build an instance with dependency injection"""
        # If string, resolve to actual class
        if isinstance(concrete, str):
            concrete = self._resolve_fqn(concrete)

        # Must be a class
        if not inspect.isclass(concrete):
            raise AppException(f"Cannot build non-class {concrete}")

        # Get constructor signature
        ctor = concrete.__init__
        sig = inspect.signature(ctor)

        args = []
        kwargs = {}
        
        for name, param in sig.parameters.items():
            if name == "self":
                continue

            # 1. Check if param was explicitly provided
            if name in params:
                if param.kind in (param.POSITIONAL_OR_KEYWORD, param.POSITIONAL_ONLY):
                    args.append(params[name])
                else:
                    kwargs[name] = params[name]
                continue

            # 2. Check if param has type annotation (for DI)
            if param.annotation is not inspect.Parameter.empty:
                try:
                    # Try to resolve from container
                    dep = self.make(param.annotation.__name__)
                    if param.kind in (param.POSITIONAL_OR_KEYWORD, param.POSITIONAL_ONLY):
                        args.append(dep)
                    else:
                        kwargs[name] = dep
                    continue
                except AppException:
                    # If can't resolve, fall through to default check
                    pass

            # 3. Use default value if available
            if param.default is not inspect.Parameter.empty:
                if param.kind in (param.POSITIONAL_OR_KEYWORD, param.POSITIONAL_ONLY):
                    args.append(param.default)
                else:
                    kwargs[name] = param.default
                continue

            # 4. Can't resolve this parameter
            raise AppException(f"Unresolvable parameter '{name}' in {concrete}")

        return concrete(*args, **kwargs)

    # ---------- Callable Resolution ----------

    def call(self, handler: Any, **parameters) -> Any:
        """
        Call a handler with dependency injection
        
        Example:
            container.call([MyController, "index"], request=request, response=response)
        """
        callable_fn = self.make_callable(handler)
        sig = inspect.signature(callable_fn)

        args = []
        kwargs = {}
        
        for name, param in sig.parameters.items():
            # 1. Explicitly provided parameter
            if name in parameters:
                if param.kind in (param.POSITIONAL_OR_KEYWORD, param.POSITIONAL_ONLY):
                    args.append(parameters[name])
                else:
                    kwargs[name] = parameters[name]
                continue

            # 2. Type annotation (DI)
            if param.annotation is not inspect.Parameter.empty:
                try:
                    dep = self.make(param.annotation.__name__)
                    if param.kind in (param.POSITIONAL_OR_KEYWORD, param.POSITIONAL_ONLY):
                        args.append(dep)
                    else:
                        kwargs[name] = dep
                    continue
                except AppException:
                    pass

            # 3. Default value
            if param.default is not inspect.Parameter.empty:
                if param.kind in (param.POSITIONAL_OR_KEYWORD, param.POSITIONAL_ONLY):
                    args.append(param.default)
                else:
                    kwargs[name] = param.default
                continue

            # 4. Can't resolve
            raise AppException(f"Unresolvable argument '{name}' for callable")

        return callable_fn(*args, **kwargs)

    def make_callable(self, handler: Any) -> Callable:
        """
        Convert handler to callable
        
        Supports:
            - Function: my_function
            - Array: [ClassName, "method"]
            - String: "ClassName@method"
            - FQN: "app.controllers.HomeController"
        """
        # Already callable
        if callable(handler):
            return handler

        # Array/tuple: [Class, "method"]
        if isinstance(handler, (list, tuple)) and len(handler) == 2:
            cls_or_name, method = handler
            
            # If it's a string, resolve it
            if isinstance(cls_or_name, str):
                instance = self.make(cls_or_name)
            # If it's a class, instantiate it
            elif inspect.isclass(cls_or_name):
                instance = self.make(cls_or_name.__name__)
            # Already an instance
            else:
                instance = cls_or_name
            
            if not hasattr(instance, method):
                raise AppException(f"Method '{method}' not found on {cls_or_name}")
            
            return getattr(instance, method)

        # String: "Class@method"
        if isinstance(handler, str) and "@" in handler:
            cls_name, method = handler.split("@", 1)
            instance = self.make(cls_name)
            
            if not hasattr(instance, method):
                raise AppException(f"Method '{method}' not found on {cls_name}")
            
            return getattr(instance, method)

        # Fully qualified function or class
        if isinstance(handler, str):
            symbol = self._resolve_fqn(handler)
            if callable(symbol):
                return symbol
            raise AppException(f"Symbol '{handler}' is not callable")
        
        raise AppException(f"Cannot make callable from {handler}")

    def has_binding(self, abstract: str) -> bool:
        """Check if a binding exists"""
        return abstract in self._bindings

    def is_singleton(self, abstract: str) -> bool:
        """Check if a binding is registered as singleton"""
        return self._is_singleton.get(abstract, False)
    
    # ---------- FQN Resolver ----------

    def _resolve_fqn(self, ref: str) -> Any:
        """Resolve a fully qualified name to a class/function"""
        if "." not in ref:
            # Try as binding first
            if ref in self._bindings:
                return self._bindings[ref]
            
            # Try globals
            try:
                return globals()[ref]
            except KeyError:
                raise AppException(f"Symbol '{ref}' not found")

        # Module.Class or Module.function
        module_path, attr = ref.rsplit(".", 1)
        try:
            module = importlib.import_module(module_path)
            return getattr(module, attr)
        except (ImportError, AttributeError) as e:
            raise AppException(f"Cannot resolve '{ref}': {e}") from e
    
    # ADD THESE METHODS TO YOUR Container CLASS

    def _get_name(self, key):
        """Convert key to display name (handles class objects)"""
        return key.__name__ if hasattr(key, '__name__') else str(key)

    def get_bindings(self):
        """Get all registered service names"""
        return [self._get_name(name) for name in self._bindings.keys()]

    def get_singletons(self):
        """Get all singleton service names"""
        return [self._get_name(name) for name, is_singleton in self._is_singleton.items() if is_singleton]

    def get_factories(self):
        """Get all factory service names"""
        return [self._get_name(name) for name, is_singleton in self._is_singleton.items() if not is_singleton]

    def get_instances(self):
        """Get all instantiated singletons"""
        return {self._get_name(name): instance for name, instance in self._instances.items() if instance is not None}

    def get_service_info(self):
        """Get detailed info about all services"""
        info = []
        for name in self._bindings.keys():
            display_name = self._get_name(name)
            is_singleton = self._is_singleton.get(name, False)
            service_type = "singleton" if is_singleton else "factory"
            instantiated = self._instances.get(name) is not None if is_singleton else None
            
            info.append({
                'name': display_name,
                'type': service_type,
                'instantiated': instantiated
            })
        return info

    def dump(self):
        """Dump container contents for debugging"""
        return {
            'bindings': self.get_bindings(),
            'singletons': self.get_singletons(),
            'factories': self.get_factories(),
            'properties': list(self._props.keys()),
            'instantiated': list(self.get_instances().keys()),
            'service_info': self.get_service_info()
        }
