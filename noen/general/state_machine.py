from typing import List, Optional


class State:
    def __init__(self) -> None:
        self._should_pop: bool = False
        self._next_state: Optional["State"] = None
        self.post_init()

    def post_init(self) -> None:
        pass

    @property
    def should_pop(self) -> bool:
        return self._should_pop

    @property
    def next_state(self) -> Optional["State"]:
        return self._next_state

    def set_state_flags(self, next_state: Optional["State"] = None, should_pop: bool = False) -> None:
        self._next_state = next_state
        self._should_pop = should_pop

    def on_push(self, old_state: Optional["State"] = None) -> None:
        pass

    def on_pop(self, new_state: Optional["State"]) -> None:
        pass

    def push(self, new_state: "State") -> None:
        self.set_state_flags(new_state)

    def replace(self, new_state: "State") -> None:
        self.set_state_flags(new_state, should_pop=True)

    def pop(self) -> None:
        self.set_state_flags(should_pop=True)

    def update(self, delta: float) -> None:
        pass

class StateMachine:
    def __init__(self) -> None:
        self.stack: List[State] = []

    @property
    def has_states(self) -> bool:
        return len(self.stack) > 0
    
    def push(self, new_state: State) -> None:
        if self.has_states:
            self.stack[-1].on_pop(new_state=new_state)
        self.stack.append(new_state)
        new_state.on_push()

    def pop(self, new_state: Optional[State] = None) -> None:
        if self.has_states:
            old_state: State = self.stack.pop()
            old_state.on_pop(new_state=new_state)
            if new_state:
                self.stack.append(new_state)
                new_state.on_push()
            elif self.has_states:
                self.stack[-1].on_push(old_state=old_state)

    def update(self, delta: float) -> None:
        if self.has_states:
            current_state: State = self.stack[-1]
            current_state.update(delta)
            next_state: Optional[State] = current_state.next_state
            should_pop: bool = current_state.should_pop
            if next_state:
                if should_pop:
                    self.pop(new_state=next_state)
                else:
                    self.push(new_state=next_state)
                current_state.set_state_flags(next_state=None, should_pop=False)
            elif should_pop:
                self.pop()
                current_state.set_state_flags(next_state=None, should_pop=False)