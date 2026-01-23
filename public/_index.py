#!/usr/bin/python3
"""
CGI Entry Point

IMPORTANT: For CGI scripts, NO OUTPUT can happen before HTTP headers.
- No print() statements before response.send()
- No debug output to stdout
- Use sys.stderr for logging/debugging
"""

import os
import sys

# Add base path to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app._App import App
from base.routing.Route import Route
from base.http.Request import Request
from base.http.Response import Response


# ============================================================================
# MIDDLEWARE DEFINITIONS
# ============================================================================

def log_middleware(request: Request, response: Response, next):
    """Log to stderr (not stdout, which would break CGI headers)"""
    import sys
    method = request.get_method()
    uri = request.get_uri()
    sys.stderr.write(f"[LOG] {method} {uri}\n")
    return next()


def auth_middleware(request: Request, response: Response, next):
    """Check authentication"""
    auth_header = request.get_header("authorization")
    
    if not auth_header:
        response.set_status_code(401)
        response.set_content_type("text/html")
        response.set_body("<h1>401 Unauthorized</h1><p>Authentication required</p>")
        return response
    
    return next()


# ============================================================================
# CONTROLLERS
# ============================================================================

class HomeController:
    def __init__(self, response: Response):
        self.response = response
    
    def index(self, request: Request):
        self.response.set_content_type("text/html")
        self.response.set_body("""
<!DOCTYPE html>
<html>
<head><title>Framework Demo</title></head>
<body>
    <h1>Welcome to the Framework!</h1>
    <ul>
        <li><a href="/">Home</a></li>
        <li><a href="/about">About</a></li>
        <li><a href="/users/123">User 123</a></li>
    </ul>
</body>
</html>
        """)
        return self.response


class AboutController:
    def __init__(self, response: Response):
        self.response = response
    
    def show(self, request: Request):
        self.response.set_content_type("text/html")
        self.response.set_body("""
<!DOCTYPE html>
<html>
<body>
    <h1>About</h1>
    <p>PHP-inspired Python Framework</p>
    <a href="/">Back</a>
</body>
</html>
        """)
        return self.response


class UserController:
    def __init__(self, response: Response):
        self.response = response
    
    def show(self, request: Request):
        user_id = request.get_param("id")
        self.response.set_content_type("text/html")
        self.response.set_body(f"""
<!DOCTYPE html>
<html>
<body>
    <h1>User Profile</h1>
    <p>User ID: {user_id}</p>
    <a href="/">Back</a>
</body>
</html>
        """)
        return self.response


# ============================================================================
# APPLICATION SETUP
# ============================================================================

# Initialize app (no output during init!)
app = App("/usr/lib/cgi-bin/app/config/app.yaml")

# Register middleware
app.middleware("log", log_middleware)
app.middleware("auth", auth_middleware)

# Apply global middleware
app.router.use("log")

# Register routes
app.route(Route("/", "GET", "HomeController@index"))
app.route(Route("/about", "GET", "AboutController@show"))
app.route(Route("/users/{id}", "GET", "UserController@show"))

# API example
app.get("/api/status", lambda: '{"status": "ok"}')

# Run (this will output headers and body)
app.run()
