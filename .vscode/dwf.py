#!/usr/bin/python3
"""
USAGE EXAMPLES - Comprehensive Guide to the Framework

This file demonstrates:
1. Service Registration Patterns
2. Route Registration
3. Middleware Usage
4. Dependency Injection
5. Parameter Override Patterns
"""

import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from base.http.Request import Request
from base.http.Response import Response
from base.di.Container import Container
from base.routing.Route import Route
from base.routing.Router import Router
#from base.http.Request import Request
#from base.http.Response import Response
from app.App import App


# ============================================================================
# EXAMPLE 1: Container Usage Patterns
# ============================================================================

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


# ============================================================================
# EXAMPLE 2: Route Registration
# ============================================================================

def example_routes():
    """Different ways to register routes"""
    
    app = App()
    
    # Method 1: Using Route objects (most explicit)
    app.route(Route("/", "GET", "HomeController@index"))
    app.route(Route("/about", "GET", "AboutController@show"))
    app.route(Route("/users/{id}", "GET", "UserController@show"))
    
    # Method 2: Using fluent interface
    (app.route(Route("/posts", "GET", "PostController@index"))
        .route(Route("/posts/{id}", "GET", "PostController@show"))
        .route(Route("/posts", "POST", "PostController@store")))
    
    # Method 3: Using convenience methods
    app.get("/api/status", lambda: "OK")
    app.post("/api/login", "AuthController@login")
    app.get("/api/users/{id}", "UserController@show")
    
    # Method 4: With middleware
    app.get("/dashboard", "DashboardController@index", middleware=["auth", "verified"])
    app.post("/admin/settings", "AdminController@update", middleware=["auth", "admin"])
    
    print(f"Total routes: {len(app.router.get_routes())}")


# ============================================================================
# EXAMPLE 3: Middleware
# ============================================================================

def example_middleware():
    """Shows middleware registration and usage"""
    
    app = App()
    
    # Register middleware
    # -------------------
    
    # Simple middleware
    def log_middleware(request: Request, response: Response, next):
        """Log all requests"""
        print(f"[LOG] {request.get_method()} {request.get_uri()}")
        return next()
    
    # Auth middleware
    def auth_middleware(request: Request, response: Response, next):
        """Check if user is authenticated"""
        token = request.get_header("authorization")
        if not token:
            response.set_status_code(401)
            response.set_body("Unauthorized")
            return response
        
        # User is authenticated, continue
        return next()
    
    # Admin middleware
    def admin_middleware(request: Request, response: Response, next):
        """Check if user is admin"""
        # In real app, check user role from token/session
        is_admin = True  # Placeholder
        
        if not is_admin:
            response.set_status_code(403)
            response.set_body("Forbidden")
            return response
        
        return next()
    
    # Register middleware
    app.middleware("log", log_middleware)
    app.middleware("auth", auth_middleware)
    app.middleware("admin", admin_middleware)
    
    # Apply middleware to routes
    # --------------------------
    
    # Global middleware (runs on all routes)
    app.router.use("log")
    
    # Route-specific middleware
    app.get("/", lambda: "Home")  # Only log middleware
    app.get("/dashboard", "DashboardController@index", middleware=["auth"])
    app.get("/admin", "AdminController@index", middleware=["auth", "admin"])
    
    print("Middleware registered and applied to routes")


# ============================================================================
# EXAMPLE 4: Full Application Setup
# ============================================================================

def example_full_app():
    """Complete application example"""
    
    # Initialize app with config
    app = App("/path/to/config.yaml")
    
    # Register middleware
    app.middleware("auth", lambda request, response, next: next())
    app.middleware("cors", lambda request, response, next: next())
    
    # Register global middleware
    app.router.use("cors")
    
    # Define routes
    app.get("/", lambda: "Welcome!")
    app.get("/about", "PageController@about")
    
    # API routes with auth
    app.get("/api/user", "UserController@show", middleware=["auth"])
    app.post("/api/user", "UserController@update", middleware=["auth"])
    
    # Admin routes
    app.get("/admin/dashboard", "AdminController@dashboard", middleware=["auth", "admin"])
    
    # Run the application
    app.run()


# ============================================================================
# EXAMPLE 5: Service Override Patterns
# ============================================================================

def example_service_overrides():
    """Shows how to override service parameters"""
    
    app = App()
    
    # Scenario 1: FileLoader with custom directories
    # ----------------------------------------------
    
    # Default usage (uses config directories)
    loader1 = app.make("fileLoader")
    
    # Override directories for specific use case
    custom_dirs = {
        "templates": "/custom/templates",
        "cache": "/tmp/cache"
    }
    loader2 = app.make("fileLoader", directories=custom_dirs)
    
    
    # Scenario 2: Multiple routers for different purposes
    # ---------------------------------------------------
    
    # Main router (singleton)
    main_router = app.make("router")
    
    # API router with different request
    api_request = Request({"REQUEST_URI": "/api/v1", "REQUEST_METHOD": "GET"})
    api_router = app.make("router", request=api_request)
    
    
    # Scenario 3: Custom response with specific settings
    # --------------------------------------------------
    
    # Default response
    response1 = app.make("response")
    
    # Response with custom status and headers
    response2 = app.make("response", 
                         status_code=201,
                         headers={"Content-Type": "application/json"},
                         body='{"success": true}')


# ============================================================================
# EXAMPLE 6: Controller with Dependency Injection
# ============================================================================

class UserController:
    """Example controller with dependency injection"""
    
    def __init__(self, fileLoader, response):
        """Constructor injection - dependencies auto-resolved"""
        self.fileLoader = fileLoader
        self.response = response
    
    def show(self, request: Request):
        """Method injection - request auto-injected"""
        user_id = request.get_param("id")
        
        # Use injected services
        template = self.fileLoader.load_file("users/show.html")
        
        self.response.set_body(f"User {user_id}: {template}")
        return self.response


def example_controller_di():
    """Shows how controllers get dependencies injected"""
    
    app = App()
    
    # Register the controller route
    # The container will automatically inject dependencies
    app.get("/users/{id}", "UserController@show")
    
    # When the route is hit, the container:
    # 1. Creates UserController instance
    # 2. Injects fileLoader and response from container
    # 3. Calls the show method
    # 4. Injects request parameter into show method


# ============================================================================
# RUN EXAMPLES
# ============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("EXAMPLE 1: Container Patterns")
    print("=" * 60)
    example_container_patterns()
    
    print("\n" + "=" * 60)
    print("EXAMPLE 2: Route Registration")
    print("=" * 60)
    example_routes()
    
    print("\n" + "=" * 60)
    print("EXAMPLE 3: Middleware")
    print("=" * 60)
    example_middleware()
    
    print("\n" + "=" * 60)
    print("EXAMPLE 5: Service Overrides")
    print("=" * 60)
    example_service_overrides()
    
    print("\n" + "=" * 60)
    print("All examples completed!")
    print("=" * 60)
