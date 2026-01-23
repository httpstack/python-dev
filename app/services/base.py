# BASE SERVICES FOR THE APPLICATION
# /app/services/base.py

from base.http.Request import Request
from base.routing.Router import Router
from base.http.Response import Response
from base.fs.files import FileLoader

# Alternative: More explicit version with type hints
class BaseServices:
    def __init__(self, container):
        self.container = container
        self._register_services()
        self.app = self.container.make("app")
    
    def _register_services(self):
        """Register all base services"""
        
        # Get config
        config = self.container.get_property("config", {})
        directories = config.get("directories", {})
        
        # Register services
        services = [
            # (name, factory, is_singleton, params)
            ("router", self.make_router, True, {}),
            ("fileLoader", self.make_fileloader, True, {"directories": directories}),
            ("request", self.make_request, False, {}),
            ("response", self.make_response, False, {}),
        ]
        
        for name, factory, is_singleton, params in services:
            if is_singleton:
                self.container.singleton(name, factory, **params)
            else:
                self.container.factory(name, factory, **params)
    
    
    def make_router(self, container, **params):
        request = container.make('request')
        return Router(request)
    
    def make_fileloader(self, container, **params):
        directories = params.get('directories', {})
        return FileLoader(directories)
    
    def make_response(self, container, **params):
        return Response()
    
    def make_request(self, container, **params):
        return Request()