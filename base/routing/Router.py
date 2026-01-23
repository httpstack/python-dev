from typing import List, Callable, Any, Dict, Optional
from base.routing.Route import Route
import re
from base.logging.Logger import Logger
import yaml
from pathlib import Path

class Router:
    def __init__(self, request, routes_path=None):
        self.routes = []
        self.middleware = {}
        self.global_middleware = []
        self.request = request
        self.log = Logger(level="INFO", file="/usr/lib/cgi-bin/app/logs/app.log")
        if routes_path:
            self.log.log(routes_path)
            self._load_routes(routes_path)
    
    def _load_routes(self, path):
        """Load routes from YAML file"""
        file = Path(path)
        if not file.exists():
            return
        
        try:
            content = file.read_text()
            routes_config = yaml.safe_load(content)
            
            # Load routes
            for route_data in routes_config.get('routes', []):
                self.add_route(
                    uri=route_data['uri'],
                    method=route_data.get('method', 'GET'),
                    handler=route_data['handler'],
                    middleware=route_data.get('middleware', [])
                )
        except Exception as e:
            print(f"Error loading routes: {e}")
    
    def add_route(self, uri, method, handler, middleware=None):
        """Add a route"""
        route = Route(
            uri=uri,
            method=method,
            handler=handler,
            middleware=middleware,
        )
        self.routes.append(route)
    
    def register_middleware(self, name, handler):
        """Register middleware by name"""
        self.middleware[name] = handler
    
    def use(self, middleware_name: str) -> "Router":
        """Apply global middleware to all routes"""
        if middleware_name not in self.middleware:
            self.log.log(f"WARNING: Middleware '{middleware_name}' not registered")
        else:
            if middleware_name not in self.global_middleware:
                self.global_middleware.append(middleware_name)
        return self
    
    def find_route(self, uri, method):
        """Find matching route and extract parameters"""
        for route in self.routes:
            match = route.matches(uri, method)
            if match is not None:
                return route, match
        
        return None, None
    
    def get_routes(self):
        """Get all routes for debugging"""
        return [{
            'uri': r.uri,
            'method': r.method,
            'handler': r.handler,
            'middleware': r.middleware
        } for r in self.routes]
    
    def dispatch(self, container):
        """Dispatch the request through middleware and handler"""
        res = container.make("response")
        res.set_header("ViewInit", "Test")
        
        uri = self.request.get_uri()
        method = self.request.get_method()
        
        # Find matching route
        route, params = self.find_route(uri, method)
        
        if not route:
            response = container.make('response')
            response.set_status_code(404)
            response.set_content_type("text/html")
            response.set_body("<h1>404 - Not Found</h1>")
            return response
        
        # Set route params on request
        if params:
            self.request.set_path_params(params)
        
        # Build complete middleware chain: global + route-specific
        middleware_chain = []
        
        # Add global middleware first
        for mw_name in self.global_middleware:
            if mw_name in self.middleware:
                middleware_chain.append(self.middleware[mw_name])
        
        # Add route-specific middleware
        for mw_name in route.middleware:
            if mw_name in self.middleware:
                middleware_chain.append(self.middleware[mw_name])
        
        # Execute middleware chain and handler
        def execute_chain(index=0):
            if index < len(middleware_chain):
                # Execute middleware
                mw = middleware_chain[index]
                # Check if middleware has a handle method or is callable
                if hasattr(mw, 'handle'):
                    return mw.handle(self.request, container, lambda: execute_chain(index + 1))
                elif callable(mw):
                    return mw(self.request, container, lambda: execute_chain(index + 1))
            else:
                # All middleware done, execute handler
                return self._call_handler(route.handler, self.request, params or {}, container)
        
        return execute_chain()
    
    def _call_handler(self, handler, request, params, container):
        """Call the controller handler"""
        # Parse "ControllerName@method"
        if isinstance(handler, str) and '@' in handler:
            controller_name, method = handler.split('@')
            
            # Get controller from container
            controller = container.make(controller_name)
            handler_method = getattr(controller, method)
            
            # Call with request + route params
            return handler_method(container, request, **params)
        
        # Handle list format [ControllerName, method]
        if isinstance(handler, list) and len(handler) == 2:
            controller_name, method = handler
            self.log.log(controller_name)
            controller = container.make(controller_name)
            handler_method = getattr(controller, method)
            return handler_method(container, request, **params)
        
        # If callable (lambda or function), just call it
        if callable(handler):
            return handler(container, request, **params)
        
        # Fallback
        raise ValueError(f"Unable to resolve handler: {handler}")