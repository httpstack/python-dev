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
    

    # ---------- Aliases ----------

    def alias(self, alias: str, fqn: str) -> None:
        """Register an alias for a fully qualified name"""
        self._aliases[alias] = fqn

    # ---------- Bindings ----------

    def bind(self, abstract: str, concrete: Any, **params) -> None:
        """Bind abstract to concrete with optional parameters"""
        self._bindings[abstract] = concrete
        if params:
            self._binding_params[abstract] = params

    def singleton(self, abstract: str, concrete: Any, **params) -> None:
        """Register singleton with optional parameters"""
        self._bindings[abstract] = concrete
        self._instances[abstract] = None
        if params:
            self._binding_params[abstract] = params

    def factory(self, abstract: str, concrete: Any, **params) -> None:
        """Register factory (always creates new instance) with optional parameters"""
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

    def make(self, abstract: str, **override_params) -> Any:
        """
        Resolve instance, merging binding params with override params
        
        Example:
            # Register with default params
            container.bind("FileLoader", FileLoader, base_path="/default")
            
            # Make with override
            loader = container.make("FileLoader", base_path="/custom")
        """
        # Check for existing singleton instance
        if abstract in self._instances and self._instances[abstract] is not None:
            return self._instances[abstract]

        # Get binding params (if any) and merge with override
        binding_params = self._binding_params.get(abstract, {}).copy()
        binding_params.update(override_params)
        
        # Resolve with merged params
        instance = self._resolve(abstract, binding_params)

        # Store singleton if registered as such
        if abstract in self._instances:
            self._instances[abstract] = instance

        return instance

    def _resolve(self, abstract: str, params: Dict) -> Any:
        """Resolve the concrete implementation"""
        # Resolve alias
        abstract = self._aliases.get(abstract, abstract)
        
        # Get concrete from bindings
        concrete = self._bindings.get(abstract, abstract)

        # Callable factory (lambda, function)
        if callable(concrete) and not inspect.isclass(concrete):
            # Factory receives container and params
            return concrete(self, **params)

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
        def has_binding(self, abstract: str) -> bool:
            """Check if a binding exists"""
            return abstract in self._bindings

        def is_singleton(self, abstract: str) -> bool:
            """Check if a binding is registered as singleton"""
            return abstract in self._instances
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