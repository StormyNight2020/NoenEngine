from typing import Callable, List, Optional

from .screen import Screen

from noen.general.event import Event
from noen.general.input import Input, Keys
from noen.general.speech import speak
from noen.general.state_machine import State


class Menu(Screen):
    def __init__(self, title: str, allow_escape: bool = True, number_items: bool = True, remember_position: bool = True) -> None:
        super().__init__()
        self.title = title
        self.options: List[MenuItem] = []
        self.position = -1
        self.allow_escape = allow_escape
        self.remember_position = remember_position
        self.number_items = number_items

        # events
        self.on_open: Event = Event()
        self.on_close: Event = Event()
        self.on_move: Event[[MenuItem], None] = Event[[MenuItem], None]()
        self.on_select: Event[[MenuItem], None] = Event[[MenuItem], None]()

    @property
    def current_item(self) -> Optional["MenuItem"]:
        if self.position < 0 or self.position >= len(self.options):
            return None
        return self.options[self.position]

    def on_push(self, old_state: Optional["State"] = None):
        super().on_push(old_state)
        if not self.remember_position:
            self.position = -1
        if self.title:
            speak(self.title)
        self.on_open.evoke()

    def add_item(self, text: str, callback: Optional[Callable] = None) -> "MenuItem":
        new_item = MenuItem(self, text, callback)
        self.options.append(new_item)
        return new_item

    def adjust_position(self, amount) -> None:
        if self.position+amount >= 0 and self.position+amount < len(self.options):
            self.position += amount
            if self.current_item:
                self.speak_current_item()
                self.on_move.evoke(self.current_item)

    def set_position(self, new_position: int) -> None:
            self.adjust_position(new_position-self.position)

    def speak_current_item(self) -> None:
        text = ""
        if self.current_item and callable(self.current_item.option):
            text = self.current_item.option()
        elif self.current_item:
            text = self.current_item.option
        if self.number_items:
            index = self.position + 1
            text += f" ({index} of {len(self.options)})"
        speak(text)

    def evaluate_choice(self) -> None:
        if self.position > -1:
            option = self.options[self.position]
            if option.callback is not None:
                self.on_select.evoke(option)
                option.callback()

    def check_input(self) -> None:
        super().check_input()
        if Input.is_pressed(Keys.KEY_ESCAPE) and self.allow_escape:
            self.pop()
        if Input.is_pressed(Keys.KEY_UP) or Input.is_pressed(Keys.KEY_KP_5):
            if Input.is_down(Keys.KEY_LEFT_CONTROL) or Input.is_down(Keys.KEY_RIGHT_CONTROL):
                self.adjust_position(len(self.options)//-10 or -1)
            else:
                self.adjust_position(-1)
        if Input.is_pressed(Keys.KEY_DOWN) or Input.is_pressed(Keys.KEY_KP_2):
            if Input.is_down(Keys.KEY_LEFT_CONTROL) or Input.is_down(Keys.KEY_RIGHT_CONTROL):
                self.adjust_position(len(self.options)//10 or 1)
            else:
                self.adjust_position(1)
        if Input.is_pressed(Keys.KEY_HOME):
            self.set_position(0)
        if Input.is_pressed(Keys.KEY_END):
            self.set_position(len(self.options)-1)
        if Input.is_pressed(Keys.KEY_ENTER):
            self.evaluate_choice()

    def on_pop(self, new_state) -> None:
        super().on_pop(new_state)
        self.on_close.evoke()


class MenuItem:
    def __init__(self, menu: Menu, option: str, callback: Optional[Callable] = None) -> None:
        self.menu: Menu = menu
        self.option: str = option
        self.callback: Optional[Callable] = callback