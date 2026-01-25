# ============================================================================
# Route Registration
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

