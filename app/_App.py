#!/usr/bin/python3


#ADD BASE PATH TO SYS.PATH

import yaml
import importlib
from pathlib import Path
from typing import Dict, Any

from base.di.Container import Container
from base.fs.files import FileLoader
from base.routing.Router import Router
from base.routing.Route import Route
from base.http.Response import Response
from base.http.Request import Request
class App:
    """
    Main Application Class
    Handles configuration, dependency injection, and service initialization
    """
    
    def __init__(self, config_path: str = ""):
        # Parse config first
        self.settings = self._parse_config(config_path)
        
        # Create container
        self.container = Container()
        self.con
        """
        self.container.singleton("app", self)
        self.container.singleton("container", self.container)
        self.container.add_property("config", self.settings)
        self.container.factory("request", Request)
        self.container.singleton("router", lambda c: Router(c.make("request")))
        self.container.singleton("response", Response)
        self.container.singleton("fileLoader", lambda c: FileLoader(self.settings.get("directories", {})))
        self.router = self.make("router")
        self.request = self.make("request")
        self.response = self.make("response")
        """
        
        # Register core services
       # self._register_core_services()

    def route(self, rte:Route):
        self.router.add_route(rte)
        return self
    
    def _register_core_services(self) -> None:
        """Register core framework services"""
        # Store config as property
        try:
            BaseServices = importlib.import_module("app.services.base").BaseServices
            # BaseServices receives container and can register more services
            BaseServices(self.container)
        except ImportError as e:
            print(f"Warning: Could not load base services: {e}")

    def make(self, abstract: str, **params) -> Any:
        """
        Convenience method to make services from container
        
        Example:
            loader = app.make("FileLoader", base_path="/custom")
        """
        return self.container.make(abstract, **params)
    
    def _parse_config(self, path: str) -> Dict[str, Any]:
        """Parse YAML configuration file"""
        if not path:
            return {}
        
        file = Path(path)
        if not file.exists():
            print(f"Warning: Config file not found: {path}")
            return {}
        
        content = file.read_text()
        try:
            config = yaml.safe_load(content)
            if not config:
                return {}
            
            # Get application config and merge with root-level config
            app_config = config.get("application", {})
            
            # Add directories from YAML to the config
            if "directories" in config:
                app_config["directories"] = config["directories"]
            
            # Add any other root-level keys (except 'application')
            for key, value in config.items():
                if key != "application" and key not in app_config:
                    app_config[key] = value
            
            return app_config
            
        except yaml.YAMLError as e:
            print(f"Error parsing config file: {e}")
            return {}
    def run(self):
        #self.router.dispatch(self)
        pass
   