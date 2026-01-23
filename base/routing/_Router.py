from base.routing.Route import Route
from typing import List, Optional, Dict, Callable, Any
import re

class Router:
    def __init__(self, request) -> None:
        self._routes = []
        self._request = request
    def add_route(self, route: Route) -> None:
        self._routes.append(route)
        
    def get_routes(self) -> List[Route]:
            return self._routes
    
    def find_route(self, uri: str, method: str) -> Optional[Route]:
        for route in self._routes:
            regex = re.sub(r":(\w+)", r"[^/]+", route.uri)
            pattern = f"^{regex}$"
            matches = re.match(pattern, uri)

            if re.match(pattern, uri) and route.method.lower() == method.lower():
                route.params = matches.groupdict() if matches else {}
                return route
        
        return None
    
    def dispatch(self, app) -> Any:
        route =  self.find_route(self._request.get_uri(), self._request.get_method())
        if route is None:
            raise FileNotFoundError(f"No route found for {self._request.get_uri()} with method {self._request.get_method()}")
        app.response.set_status(200)
        app.response.set_content_type("text/html")
        app.response.set_body(f"Dispatched to {route.handler}")
        app.response.send()