# ============================================================================
# Container Usage Patterns
# ============================================================================
import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from base.http.Request import Request
from base.http.Response import Response
from base.di.Container import Container
from base.routing.Route import Route
from base.routing.Router import Router
from app.App import App

def example_container_patterns():
    """Shows different ways to register and resolve services"""
    
    container = Container()
    
    # Pattern 1: Factory Methods (Recommended for complex services)
    # ---------------------------------------------------------
    def make_database(c, **params):
        type = "MySql"
        host = params.get('host', 'localhost')
        port = params.get('port', 3306)
        user = params.get('user', 'pycgi')
        password = params.get('password', 'bf6912')
        db = params.get('db', 'httpstack')
        
        return f"Database({type}, {host}:{port}, {user}, {password}, {db})"
    
    container.factory("database", make_database, host="localhost", port=3306)
    
    # Later, use with defaults
    db1 = container.make("database")
    print(f"DB1: {db1}")  # Database(localhost:3306)
    
    # Or override params
    db2 = container.make("database", host="production.db", port=3306)
    print(f"DB2: {db2}")  # Database(production.db:3306)
    
    
    # Pattern 2: Lambdas (Good for simple services)
    # ---------------------------------------------------------
    container.singleton("cache", lambda c: {"type": "redis", "ttl": 3600})
    cache = container.make("cache")
    print(f"Cache: {cache}")
    
    
    # Pattern 3: Singletons with Dependencies
    # ---------------------------------------------------------
    # Request is a factory (new instance each time)
    container.factory("request", lambda c: Request())
    
    # Router is a singleton that depends on request
    def make_router(c, **params):
        request = params.get('request') or c.make('request')

        return Router(request)
    
    container.singleton("router", make_router)
    
    # First call creates and caches the router
    router1 = container.make("router")
    
    # Second call returns the same instance
    router2 = container.make("router")
    
    print(f"Same router? {router1 is router2}")  # True
    
    
    # Pattern 4: Override at make time
    # ---------------------------------------------------------
    custom_request = Request()
    custom_router = container.make("router", request=custom_request)
    print(f"Custom router with custom request: {custom_router}")

