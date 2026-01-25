# ============================================================================
# Middleware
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
