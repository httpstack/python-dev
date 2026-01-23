# BASE SERVICES FOR THE APPLICATION
# /app/services/base.py

from base.http.Request import Request
from base.routing.Router import Router
from base.http.Response import Response
from base.fs.files import FileLoader


class BaseServices:
    """
    Register all base framework services in the container
    
    This shows two patterns for service registration:
    1. Using factory methods (more flexible, recommended)
    2. Using lambdas (more concise, good for simple cases)
    """
    
    def __init__(self, container):
        self.container = container
        self._register_services()
    
    def _register_services(self):
        """Register all base services"""
        # Get config
        config = self.container.get_property("config", {})
        directories = config.get("directories", {})
        
        # Pattern 1: Using factory methods (RECOMMENDED)
        # This is more testable and easier to debug
        self.container.factory("request", self.make_request)
        self.container.singleton("response", self.make_response)
        
        # Pattern 2: Using lambdas (CONCISE)
        # Good for simple dependencies
        self.container.singleton("fileLoader", lambda c: FileLoader(directories))
        
        # Pattern 3: Router with dependency on request (DEFERRED RESOLUTION)
        # The request will be resolved when router is first created
        self.container.singleton("router", self.make_router)
        
        # You can also register with default params that can be overridden:
        # self.container.singleton("fileLoader", self.make_fileloader, directories=directories)
    
    # ---------- Factory Methods ----------
    
    def make_request(self, container, **params):
        """
        Factory for Request objects
        Registered as factory (not singleton) so each call gets a new instance
        """
        environ = params.get('environ', None)
        return Request(environ)
    
    def make_response(self, container, **params):
        """
        Factory for Response objects
        Registered as singleton but can be reset for reuse
        """
        status_code = params.get('status_code', 200)
        headers = params.get('headers', None)
        body = params.get('body', '')
        return Response(status_code, headers, body)
    
    def make_router(self, container, **params):
        """
        Factory for Router
        Automatically resolves request dependency from container
        """
        # Get request from container (will create new one since it's a factory)
        request = params.get('request') or container.make('request')
        return Router(request)
    
    def make_fileloader(self, container, **params):
        """
        Factory for FileLoader
        Can override directories parameter
        """
        directories = params.get('directories', {})
        return FileLoader(directories)


# Example of registering additional services
class AppServices:
    """
    Example of how to register your own application services
    """
    
    def __init__(self, container):
        self.container = container
        self._register_services()
    
    def _register_services(self):
        # Register your services here
        pass
        # Example:
        # self.container.singleton("database", self.make_database)
        # self.container.singleton("cache", self.make_cache)
    
    def make_database(self, container, **params):
        """Factory for database connection"""
        # Your database setup here
        pass
    
    def make_cache(self, container, **params):
        """Factory for cache"""
        # Your cache setup here
        pass
