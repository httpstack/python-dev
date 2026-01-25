
============================================================================
# Controller with Dependency Injection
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

