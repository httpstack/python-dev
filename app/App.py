#!/usr/bin/python3
import yaml
from pathlib import Path
from typing import Any, Callable, List, Optional, Dict
from base.di.Container import Container
from base.logging.Logger import Logger
from base.routing.Route import Route
from base.routing.Router import Router
from base.http.Request import Request

from app.controllers.routes.Home import Home

class App:
    def __init__(self, yaml_path: str = ""):
        self.log = Logger(level="INFO", file="/usr/lib/cgi-bin/app/logs/app.log")
        self.settings = self._parse_config(yaml_path)
        
        self.container = Container()
        self.container.singleton("database", make_database)
        self.container.factory("active_record", make_active_record)
        self.middleware_handlers = {}
        self.global_middleware = []
        self._register_services()
        self.router = self.container.make("router")

    def get_container(self):
        """Get the DI container"""
        return self.container

    def make(self, service_name: str, **kwargs) -> Any:
        """Resolve a service from the container"""
        return self.container.make(service_name, **kwargs)

    def _parse_config(self, path: str) -> dict:
        """Parse YAML configuration file"""
        if not path:
            return {}
        
        file = Path(path)
        if not file.exists():
            return {}
        
        try:
            content = file.read_text()
            return yaml.safe_load(content) or {}
        except Exception:
            return {}
    
    def _register_services(self):
        """Register all services from YAML into Container"""
        log = Logger(level="INFO", file="/usr/lib/cgi-bin/app/logs/app.log")
        
        # Register the App, the config and the container itself
        self.container.singleton(App, self)
        self.container.add_property("app_config", self.settings)
        self.container.singleton(Container, self.container)
        
        # Register default services
        self.container.factory("request", lambda c: Request())
        self.container.singleton("router", lambda c: Router(c.make("request")))
        
        # Register all services from YAML into Container
        services = self.settings.get('services', {})
        
        for name, config in services.items():
            service_type = config.get('type', 'singleton')
            class_path = config.get('class')
            params = config.get('params', {})
            
            # Create factory function for this service
            def make_service(container, class_path=class_path, params=params):
                # Import class
                module_path, class_name = class_path.rsplit('.', 1)
                module = __import__(module_path, fromlist=[class_name])
                cls = getattr(module, class_name)
                
                # Resolve parameters
                resolved = {}
                for param_name, param_value in params.items():
                    if isinstance(param_value, str):
                        if param_value.startswith('@config.'):
                            # Get from config
                            config_path = param_value[8:].split('.')
                            value = self.settings
                            for key in config_path:
                                if isinstance(value, dict) and key in value:
                                    value = value[key]
                                else:
                                    value = None
                                    break

                            if isinstance(value, dict):
                                self.log.log(f"WARNING: Config path {param_value} resolved to a DICT, not a value.")
                            resolved[param_name] = value
                        elif param_value.startswith('@service.'):
                            # Get from container
                            service_name = param_value[9:]
                            resolved[param_name] = container.make(service_name)
                        else:
                            resolved[param_name] = param_value
                    else:
                        resolved[param_name] = param_value

                return cls(**resolved)
            
            # Register in container
            if service_type == 'singleton':
                self.container.singleton(name, make_service)
            else:
                self.container.factory(name, make_service)

    # ========== Route Registration Methods ==========

    def route(self, route: Route) -> "App":
        """Register a Route object (supports fluent interface)"""
        self.router.add_route(route.uri, route.method, route.handler, middleware=route.middleware)
        return self

    def get(self, uri: str, handler: Any, middleware: Optional[List[str]] = None, name: Optional[str] = None) -> "App":
        """Register a GET route"""
        route = Route(uri, "GET", handler, middleware=middleware, name=name)
        return self.route(route)

    def post(self, uri: str, handler: Any, middleware: Optional[List[str]] = None, name: Optional[str] = None) -> "App":
        """Register a POST route"""
        route = Route(uri, "POST", handler, middleware=middleware, name=name)
        return self.route(route)

    def put(self, uri: str, handler: Any, middleware: Optional[List[str]] = None, name: Optional[str] = None) -> "App":
        """Register a PUT route"""
        route = Route(uri, "PUT", handler, middleware=middleware, name=name)
        return self.route(route)

    def patch(self, uri: str, handler: Any, middleware: Optional[List[str]] = None, name: Optional[str] = None) -> "App":
        """Register a PATCH route"""
        route = Route(uri, "PATCH", handler, middleware=middleware, name=name)
        return self.route(route)

    def delete(self, uri: str, handler: Any, middleware: Optional[List[str]] = None, name: Optional[str] = None) -> "App":
        """Register a DELETE route"""
        route = Route(uri, "DELETE", handler, middleware=middleware, name=name)
        return self.route(route)
    # ========== Middleware Methods ==========

    def middleware(self, name: str, handler: Callable) -> "App":
        """Register a named middleware handler"""
        self.middleware_handlers[name] = handler
        # Also register in router if it has a use method
        if hasattr(self.router, 'register_middleware'):
            self.router.register_middleware(name, handler)
        return self

    def use(self, middleware_name: str) -> "App":
        """Apply global middleware to all routes"""
        if middleware_name in self.middleware_handlers:
            self.global_middleware.append(middleware_name)
            if hasattr(self.router, 'use'):
                self.router.use(middleware_name)
        return self

    # ========== Application Lifecycle ==========

    def run(self):
        """Run the application and dispatch the request"""
        self.router.dispatch(self.container)
        
# Add to App._register_services() method:

# Register Database
def make_database(container, **params):
    host = params.get('host', 'localhost')
    user = params.get('user', 'pycgi')
    password = params.get('password', 'bf6912')
    database = params.get('database', 'httpstack')
    port = params.get('port', 3306)
    
    from base.db.Database import Database
    return Database(host=host, user=user, password=password, database=database, port=port)



# Create factory for ActiveRecord tables
def make_active_record(container, **params):
    table_name = params.get('table', '')
    primary_key = params.get('primary_key', 'id')
    db = container.make('database')
    
    from base.db.ActiveRecord import ActiveRecord
    return ActiveRecord(db, table_name, primary_key)

    self.container.factory("active_record", make_active_record)