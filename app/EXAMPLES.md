

============================================================================
# Full Application Setup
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



============================================================================
# Service Override Patterns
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
