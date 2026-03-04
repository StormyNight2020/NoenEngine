from dataclasses import dataclass, field
from typing import List

from pyray import KeyboardKey as Keys  # type:ignore
from raylib import (  # type:ignore
    GetCharPressed,
    IsKeyDown,
    IsKeyPressed,
    IsKeyReleased,
    IsKeyUp,
)


@dataclass
class Action:
    name: str = "Action"
    description: str = "An action"
    once: bool = True
    key: str = "Enter"
    alt: bool = False
    control: bool = False
    shift: bool = False
    callback: str = ""

    @property
    def is_active(self) -> bool:
        alt = Input.is_down(Keys.KEY_LEFT_ALT) or Input.is_down(Keys.KEY_RIGHT_ALT)
        control = Input.is_down(Keys.KEY_LEFT_CONTROL) or Input.is_down(Keys.KEY_RIGHT_CONTROL)
        shift = Input.is_down(Keys.KEY_LEFT_SHIFT) or Input.is_down(Keys.KEY_RIGHT_SHIFT)
        key_value = Input.get_key_from_string(self.key)
        key = False if not key_value else (Input.is_pressed(key_value) if self.once else Input.is_down(key_value))
        return key and (not self.alt or alt) and (not self.control or control) and (not self.shift or shift)


@dataclass
class ActionMap:
    name: str
    description: str
    actions: List[Action] = field(default_factory=list)
    active: bool = False
    base: bool = False

    def add_action(self, action: Action) -> None:
        self.actions.append(action)


class Input:
    @staticmethod
    def is_down(key: Keys) -> bool:
        """return whether or not the given key is down"""
        return IsKeyDown(key) # type:ignore

    @staticmethod
    def is_pressed(key: Keys) -> bool:
        """return whether or not the given key is pressed"""
        return IsKeyPressed(key) # type:ignore

    @staticmethod
    def is_released(key: Keys) -> bool:
        """return whether or not the given key is released"""
        return IsKeyReleased(key) # type:ignore

    @staticmethod
    def is_up(key: Keys) -> bool:
        """return whether or not the given key is up"""
        return IsKeyUp(key) # type:ignore

    @staticmethod
    def get_key_from_string(key: str) -> Keys|None: # type:ignore
        """return the key from the given string"""
        return getattr(Keys, f"KEY_{key.upper()}", None)

    @staticmethod
    def get_character_pressed() -> int: # type:ignore
        """returns the ascii value of the character that is pressed"""
        return GetCharPressed() # type:ignore


__all__ = [
    "Input",
    "Keys"
]
