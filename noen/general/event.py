from typing import Any,  Callable, Dict, Generic, List, TypeVar, ParamSpec

# P is a parameter specification - it captures all the parameters
P = ParamSpec('P')
# R is the return type of the callbacks
R = TypeVar('R')

class Event(Generic[P, R]):
    def __init__(self) -> None:
        self.properties: Dict[str, Any] = {}
        self._callbacks: List[Callable[P, R]] = []
    
    def subscribe(self, callback: Callable[P, R]) -> None:
        """Subscribe a callback to this event."""
        self._callbacks.append(callback)
    
    def unsubscribe(self, callback: Callable[P, R]) -> None:
        """Unsubscribe a callback from this event."""
        if callback in self._callbacks:
            self._callbacks.remove(callback)
    
    def evoke(self, *args: P.args, **kwargs: P.kwargs) -> List[R]:
        """Evoke all callbacks with the provided arguments and return their results."""
        return [callback(*args, **kwargs) for callback in self._callbacks]