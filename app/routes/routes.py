from base.http.Request import Request
from base.routing.Route import Route
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any, Callable, Union


@dataclass
class Route:
    uri: str
    method: str
    handler: Union[List[Union[Callable, str]], Callable, str]
    params: Dict[str, Any] = field(default_factory=dict)
        
        
         #by default the route will be a regular route, middleware controllers
        #will use global functions instead of class@method dependncies.


class Router:
    def __init__(self,request:Request):
        self.request = request
        self.routes = []
        self.middleware = []
        
    def add_route(self, route:Route):
        self.routes.append(route)
