from typing import Optional, Dict, Any, Callable, List, Union
from dataclasses import dataclass, field

@dataclass
class Route:
    uri: str
    method: str
    handler: Union[List[Union[Callable, str]], Callable, str]
    middleware: Optional[List[Callable]] = field(default_factory=list)
    params: Dict[str, Any] = field(default_factory=dict)