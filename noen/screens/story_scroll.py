from typing import Optional

from .screen import Screen
from noen.general.input import Input, Keys
from noen.general.speech import speak
from noen.general.state_machine import State


class StoryScroll(Screen):
    def __init__(self, lines):
        super().__init__()
        self.lines = lines
        self.current_line_index = 0

    def on_push(self, old_state: Optional[State] = None) -> None:
        super().on_push(old_state)
        self.play("story_scroll/open.wav")
        speak(self.lines[self.current_line_index])

    def check_input(self) -> None:
        super().check_input()
        if Input.is_pressed(Keys.KEY_SPACE):
            speak(self.lines[self.current_line_index])
        if Input.is_pressed(Keys.KEY_ENTER):
            self.current_line_index += 1
            if len(self.lines) > self.current_line_index:
                self.play("story_scroll/write.wav")
                speak(self.lines[self.current_line_index])
            else:
                self.play("story_scroll/close.wav")
                self.pop()
