class Template:
    """Template middleware - adds custom header"""
    
    def __init__(self, response):
        """Response injected from container"""
        self.response = response
    
    def handle(self, request, next):
        """
        Middleware handler
        
        Args:
            request: Request object
            next: Next middleware/handler in chain
        """
        # Add custom header
        self.response.set_header("X-Middleware", "template")
        
        # Continue to next middleware/handler
        return next()