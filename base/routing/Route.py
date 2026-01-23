from typing import Any, List, Optional, Dict
import re

class Route:
    """Represents a single route"""
    def __init__(
        self,
        uri: str,
        method: str,
        handler: Any,
        middleware: Optional[List[str]] = None,
        name: Optional[str] = None
    ):
        self.uri = uri
        self.method = method.upper()
        self.handler = handler
        self.name = name
        self.middleware = middleware or []
        self.pattern = self._compile_pattern(uri)
        self.param_names = self._extract_params(uri)
    
    def _compile_pattern(self, uri: str) -> re.Pattern:
        """Convert route URI to regex pattern"""
        # Replace {param} with named capture group
        pattern = re.sub(r'\{(\w+)\}', r'(?P<\1>[^/]+)', uri)
        # Ensure exact match
        pattern = f"^{pattern}$"
        return re.compile(pattern)
    
    def _extract_params(self, uri: str) -> List[str]:
        """Extract parameter names from URI"""
        return re.findall(r'\{(\w+)\}', uri)
    
    def matches(self, uri: str, method: str) -> Optional[Dict[str, str]]:
        """Check if this route matches the given URI and method"""
        if self.method != method.upper():
            return None
        
        match = self.pattern.match(uri)
        if match:
            return match.groupdict()
        return None