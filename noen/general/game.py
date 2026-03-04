from typing import List, Optional, TYPE_CHECKING

from pyray import KeyboardKey # type:ignore

from raylib import (  # type:ignore
    BeginDrawing,
    CloseWindow,
    EndDrawing,
    GetFrameTime,
    InitWindow,
    LOG_ERROR,
    SetExitKey,
    SetTargetFPS,
    SetTraceLogLevel,
    WindowShouldClose,
)

from noen.audio.sound_manager import SoundManager
from noen.audio.soundobj import Engine

if TYPE_CHECKING:
    from noen.screens.screen import Screen

from noen.utils.singleton import Singleton

from .input import Input, Keys
from .state_machine import StateMachine


class Game(metaclass=Singleton):
    def __init__(self, fps: int = 60, dimensions: Optional[List[int]] = None) -> None:
        """an object to manage the game loop"""
        self.dimensions: List[int] = dimensions or [800, 600]
        self.fps: int = fps
        self.sound_manager: Optional[SoundManager] = None
        self.state_machine: StateMachine = StateMachine()

    def run(self, first_screen: "Screen", title: str = "Game") -> None:
        """starts the game loop and pushes the first screen"""
        SetTraceLogLevel(LOG_ERROR)
        InitWindow(*self.dimensions, title.encode("utf-8"))
        SetExitKey(KeyboardKey.KEY_NULL)
        SetTargetFPS(self.fps)
        engine = Engine()
        engine.start()
        self.sound_manager = SoundManager(engine=engine)
        self.state_machine.push(first_screen)
        self._run()

    def _run(self) -> None:
        while self.state_machine.has_states and not WindowShouldClose():
            BeginDrawing()
            self.state_machine.update(GetFrameTime())
            EndDrawing()

        self.sound_manager.engine.stop()
        CloseWindow()