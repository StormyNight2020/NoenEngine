from dataclasses import dataclass
from enum import Enum
from re import search
from typing import Any, Callable, List, Optional, TypeVar, Union


import pyperclip # type:ignore

from noen.general.event import Event
from noen.general.input import Input, Keys
from noen.general.speech import speak
from noen.general.state_machine import State

from .screen import Screen

T = TypeVar("T", bound="Element")
substitutions = {
    " ": "Space",
    ".": "Period",
    ",": "Comma",
    "?": "Question",
    "!": "Bang",
    "_": "Line",
    "-": "Dash",
    ":": "Colon",
    ";": "Semi",
    "'": "Apostrophe",
    '"': "Quote",
    "^": "Caret",
    "(": "Left Paren",
    ")": "Right Paren",
    "[": "Left Bracket",
    "]": "Right Bracket",
    "{": "Left Brace",
    "}": "Right Brace",
    "\\": "backslash",
    "|": "bar",
}  # to handle the characters that NVDA will not speak by default


class KeyEcho(Enum):
    characters = 0
    words = 1
    none = 2


@dataclass
class Selection:
    start: Optional[int] = None
    end: Optional[int] = None

    def length(self):
        if self.start is None or self.end is None:
            return 0
        return self.end - self.start


class Dialog(Screen):
    def __init__(self, title: str, allow_escape: bool = True, remember_position: bool = True) -> None:
        super().__init__()
        self.title = title
        self.elements: List[Element] = []
        self.position = 0
        self.allow_escape: bool = allow_escape
        self.remember_position = remember_position
        self.on_open: Event = Event()
        self.on_close: Event = Event()
        self.on_move: Event[[Element], None] = Event[[Element], None]()
        self.on_select: Event[[Element], None] = Event[[Element], None]()

    @property
    def current_element(self) -> Optional["Element"]:
        if self.position < 0 or self.position >= len(self.elements):
            return None
        return self.elements[self.position]

    def on_push(self, old_state: Optional["State"] = None) -> None:
        super().on_push(old_state)
        self.on_open.evoke()
        if not self.remember_position:
            self.position = 0
        if self.current_element:
            self.current_element.on_focus()
            speak(f"{self.title} Dialog; {str(self.current_element)}")
        else:
            speak(f"{self.title} Dialog")

    def add_element(self, element: T) -> T:
        self.elements.append(element)
        return element

    def adjust_position(self, amount: int) -> None:
        previous_element = self.current_element
        self.position += amount
        if self.position < 0:
            self.position += len(self.elements)
        if self.position >= len(self.elements):
            self.position -= len(self.elements)
        if previous_element:
            previous_element.on_focus_loss()
        if self.current_element:
            self.current_element.on_focus()
            self.on_move.evoke(self.current_element)
            self.speak_current_element()

    def set_position(self, new_position: int) -> None:
        self.adjust_position(new_position - self.position)

    def speak_current_element(self) -> None:
        element = self.current_element
        if element:
            text = str(element)
            if element.shortcut:
                text += f" ({element.shortcut})"
            speak(text)

    def evaluate_choice(self, element: Optional["Element"] = None) -> None:
        if element and element.callback:
            self.on_select.evoke(element)
            element.callback()

    def check_input(self) -> None:
        super().check_input()
        if self.current_element:
            self.current_element.check_input()
        if Input.is_pressed(Keys.KEY_ESCAPE) and self.allow_escape:
            self.pop()
        if (Input.is_down(Keys.KEY_LEFT_SHIFT) or Input.is_down(Keys.KEY_RIGHT_SHIFT)) and Input.is_pressed(Keys.KEY_TAB):
            self.adjust_position(-1)
        elif Input.is_pressed(Keys.KEY_TAB):
            self.adjust_position(1)
        if Input.is_pressed(Keys.KEY_ENTER):
            self.evaluate_choice(self.current_element)

    def on_pop(self, new_state: Optional["State"] = None) -> None:
        self.on_close.evoke()
        if self.current_element:
            self.current_element.on_focus_loss()
        super().on_pop(new_state)


class Element:
    def __init__(self, name: str="Element", value: Any = None, shortcut: str = "", callback: Optional[Callable] = None) -> None:
        self._name: Union[str, Callable] = name
        self.value: Any = value
        self.shortcut: str = shortcut
        self.callback: Optional[Callable] = callback

    @property
    def name(self) -> str:
        return (
            self._name() if callable(self._name) else self._name
        )

    @name.setter
    def name(self, value: Union[str, Callable]):
        self._name = value

    def on_focus(self) -> None:
        pass

    def on_focus_loss(self) -> None:
        pass

    def check_input(self) -> None:
        pass

    def get_value(self) -> Any:
        return self.value

    def __repr__(self) -> str:
        return self.name


class Button(Element):
    def __init__(self, name: str, callback: Optional[Callable] = None, active: bool = True):
        super().__init__(name=name, callback=callback)
        self.active: bool = active

    def check_input(self) -> None:
        if Input.is_pressed(Keys.KEY_SPACE) and self.active:
            if self.callback:
                self.callback()

    def __repr__(self) -> str:
        return f"{self.name} Button" if self.active else f"{self.name} Button (Dimmed)"


class TextInput(Element):
    def __init__(self, name: str, callback: Optional[Callable] = None, value: str = "", valid_characters: str = r"[a-zA-Z0-9 .,/<>?;:\"\'`!@#$%^&*()\[\]{}_+=|\\-]", key_echo: KeyEcho = KeyEcho.characters) -> None:
        super().__init__(name=name, callback=callback, value=value)
        self.valid_characters: str = valid_characters
        self.cursor: int = 0
        self.key_echo: KeyEcho = key_echo
        self.selection: Selection = Selection()

    @property
    def selected_text(self) -> Optional[str]:
        return (
            self.value[self.selection.start : self.selection.end]
            if self.selection
            else None
        )

    def on_focus(self) -> None:
        self.cursor = len(self.value)
        self.selection = Selection(start=0, end=len(self.value))

    def clear_selection(self) -> None:
        if self.selection:
            self.selection = None # type: ignore
            speak("Selection Cleared")

    def insert_character(self, character) -> None:
        if self.selection:
            self.value = (
                self.value[: self.selection.start] + self.value[self.selection.end :]
            )
            self.clear_selection()
            self.cursor = len(self.value)
        self.value = self.value[: self.cursor] + character + self.value[self.cursor :]
        self.cursor += 1
        if self.key_echo == KeyEcho.characters:
            self.speak_character(character)

    def delete_character(self) -> None:
        if len(self.value) > 0 and self.cursor > 0:
            character = self.value[self.cursor - 1]
            # if self.cursor >= len(self.text): self.text = self.text[:-1]
            self.value = self.value[: self.cursor - 1] + self.value[self.cursor :]
            self.cursor -= 1
            self.speak_character(character)

    def delete_all(self, quiet=True) -> None:
        self.value = ""
        self.cursor = 0
        if not quiet:
            speak("Text Deleted")

    def speak_character(self, character) -> None:
        message = ""
        if character.isupper():
            message += "Cap "
        if character in substitutions:
            message += substitutions[character]
        else:
            message += character
        speak(message)

    def adjust_cursor(self, amount: int, quiet=False) -> None:
        if (
            self.value
            and self.cursor + amount >= 0
            and self.cursor + amount <= len(self.value)
        ):
            self.cursor += amount
            self.clear_selection()
            current_character = (
                self.value[self.cursor] if self.cursor < len(self.value) else "blank"
            )
            if not quiet:
                self.speak_character(current_character)

    def set_cursor(self, new_position: int) -> None:
        self.adjust_cursor(new_position - self.cursor)

    def check_input(self) -> None:
        character_pressed = Input.get_character_pressed()
        if character_pressed > 0 and search(self.valid_characters, chr(character_pressed)):
            self.insert_character(chr(character_pressed))

        if Input.is_pressed(Keys.KEY_F1):
            self.key_echo = KeyEcho((self.key_echo.value + 1) % len(KeyEcho))
            speak(f"Echoing {KeyEcho(self.key_echo).name}")
        if Input.is_pressed(Keys.KEY_F5):
            self.selection = Selection(start=self.cursor)
            speak("Selection started")
        if Input.is_pressed(Keys.KEY_F6) and self.selection:
            self.selection.end = self.cursor
            speak("Selection ended")
        if Input.is_pressed(Keys.KEY_BACKSPACE):
            if not self.selection or self.selection.length() <= 0:
                self.delete_character()
            else:
                self.value = self.value[:self.selection.start] + self.value[self.selection.end:]
                self.cursor = 0
        if Input.is_pressed(Keys.KEY_DELETE):
            self.delete_all(False)
        if Input.is_pressed(Keys.KEY_LEFT):
            if Input.is_down(Keys.KEY_LEFT_CONTROL) or Input.is_down(Keys.KEY_RIGHT_CONTROL):
                i = self.cursor
                for i in range(self.cursor-1, -1, -1):
                    if self.value[i] == " ":
                        break
                speak(self.value[i:self.cursor])
                self.adjust_cursor(i - self.cursor, True)
            else:
                self.adjust_cursor(-1)
        if Input.is_pressed(Keys.KEY_RIGHT):
            if Input.is_down(Keys.KEY_LEFT_CONTROL) or Input.is_down(Keys.KEY_RIGHT_CONTROL):
                i = self.cursor + 1
                for i in range(self.cursor + 1, len(self.value)):
                    if self.value[i] == " ":
                        break
                speak(self.value[self.cursor + 1 if self.cursor > 0 else 0:i])
                self.adjust_cursor(i - self.cursor, True)
            else:
                self.adjust_cursor(1)
        if Input.is_pressed(Keys.KEY_HOME):
            self.set_cursor(0)
        if Input.is_pressed(Keys.KEY_END):
            self.set_cursor(len(self.value))
        if Input.is_pressed(Keys.KEY_UP) or Input.is_pressed(Keys.KEY_DOWN):
            speak(self.value)
        if Input.is_pressed(Keys.KEY_V) and (Input.is_down(Keys.KEY_LEFT_CONTROL) or Input.is_down(Keys.KEY_RIGHT_CONTROL)):
            self.value = pyperclip.paste()
            speak("Pasted")

    def __repr__(self) -> str:
        text = f"{self.name}: {self.value} "
        if self.selection:
            text += "(Selected) "
        text += "(editable)"
        return text


class Label(Element):
    def __init__(self, name: str, callback: Optional[Callable] = None, value: str="Label") -> None:
        super().__init__(name=name, callback=callback, value=value)

    def __repr__(self) -> str:
        return f"{self.name}: {self.value}"


class ItemList(Element):
    def __init__(self, name: str, callback: Optional[Callable] = None, items: Union[list, Callable] = None, position: int = 0, ):
        super().__init__(name=name, callback=callback)
        self._items: Union[list, Callable] = items if items is not None else []
        self.position: int = position
        self.on_move = Event()

    @property
    def items(self) -> list:
        if callable(self._items):
            return self._items()
        return self._items

    @property
    def current_item(self) -> Any:
        if self.position < len(self.items):
            return self.items[self.position]
        return None

    def get_value(self) -> Any:
        return self.current_item

    def adjust_position(self, amount: int) -> None:
        if self.position + amount >= 0 and self.position + amount < len(self.items):
            self.position += amount
            if self.current_item:
                    self.on_move.evoke(self.current_item)
                    speak(f"{self.current_item} ({self.position+1} of {len(self.items)}",
                )

    def set_position(self, new_position: int) -> None:
        self.adjust_position(new_position - self.position)

    def check_input(self) -> None:
        if Input.is_pressed(Keys.KEY_DOWN) or Input.is_pressed(Keys.KEY_KP_2):
            if Input.is_down(Keys.KEY_LEFT_CONTROL) or Input.is_down(Keys.KEY_RIGHT_CONTROL):
                self.adjust_position(len(self.items) // 10 or 1)
            else:
                self.adjust_position(1)
        if Input.is_pressed(Keys.KEY_UP) or Input.is_pressed(Keys.KEY_KP_5):
            if Input.is_down(Keys.KEY_LEFT_CONTROL) or Input.is_down(Keys.KEY_RIGHT_CONTROL):
                self.adjust_position(len(self.items)//-10 or -1)
            else:
                self.adjust_position(-1)
        if Input.is_pressed(Keys.KEY_HOME) and self.items:
            self.set_position(0)
        if Input.is_pressed(Keys.KEY_END) and self.items:
            self.set_position(len(self.items) - 1)

    def on_focus(self) -> None:
        if self.position >= len(self.items):
            self.position = 0

    def __repr__(self) -> str:
        if not self.items:
            return f"{self.name}: Empty"
        return f"{self.name}: {self.items[self.position]} (List Item {self.position+1} of {len(self.items)}"


"""class Browser(List):
    directory = field(default=os.path.dirname(os.path.abspath(sys.argv[0])), repr=False)
    valid_extensions: list = field(factory=list, repr=False)
    subdirectories = field(factory=list, repr=False)
    files = field(factory=list, repr=False)

    @property
    def current_item(self):
        return (self.subdirectories + self.files)[self.position]

    @property
    def current_path(self):
        return os.path.join(self.directory, self.current_item)

    def __attrs_post_init__(self):
        self.inner_items = self.get_items

    def get_directory(self):
        files = []
        subdirectories = []
        for item in os.listdir(self.directory):
            item_path = os.path.join(self.directory, item)
            if os.path.isfile(item_path):
                if (
                    not self.valid_extensions
                    or os.path.splitext(item)[-1] in self.valid_extensions
                ):
                    print("Hello!")
                    files.append(item)
            elif os.path.isdir(item_path):
                subdirectories.append(item)
        self.subdirectories = subdirectories
        self.files = files

    def get_items(self):
        self.get_directory()
        items = []
        for subdirectory in self.subdirectories:
            items.append(f"{subdirectory} (Directory)")
        for file in self.files:
            items.append(f"{file} (File)")
        return items

    def select(self, item):
        path = os.path.join(self.directory, self.current_item)
        if os.path.isdir(path):
            self.directory = path
            self.position = 0
            ed.dispatch("SPEAK", str(self))

    def check_input(self):
        List.check_input(self)
        if KeyboardHandler().is_pressed("backspace"):
            self.directory = os.path.dirname(self.directory)
            self.position = 0
            ed.dispatch("SPEAK", str(self))
        elif KeyboardHandler().is_pressed("backslash"):
            self.select(self.current_item)
"""

class Checkbox(Element):
    def check_input(self) -> None:
        if Input.is_pressed(Keys.KEY_SPACE):
            self.toggle()

    def toggle(self) -> None:
        if self.value:
            self.value = False
            speak("Not Checked")
        else:
            self.value = True
            speak("Checked")

    def __repr__(self) -> str:
        return f"{self.name}: {'checked' if self.value else 'not checked'}"


class Slider(Element):
    def __init__(self, name: str, callback: Optional[Callable] = None, value: int = 0, minimum_value: int = 0, maximum_value: int = 0, increment: int = 1, mini_adjust: int = 0, macro_adjust: int = 0, micro_adjust: int = 0) -> None:
        super().__init__(name=name, callback=callback, value=value if value is not None else minimum_value)
        self.minimum_value: int = minimum_value
        self.maximum_value: int = maximum_value
        self.increment: int = increment
        self.mini_adjust: int = mini_adjust
        self.macro_adjust: int = macro_adjust
        self.micro_adjust: int = micro_adjust

    def adjust(self, direction: int) -> None:
        previous_value = self.value
        increment = self.increment * direction
        if (
            self.value + increment >= self.minimum_value
            and self.value + increment <= self.maximum_value
        ):
            self.value += increment
            if previous_value != self.value:
                speak(str(self.value))

    def check_input(self) -> None:
        if Input.is_pressed(Keys.KEY_LEFT):
            if self.mini_adjust and (Input.is_down(Keys.KEY_LEFT_CONTROL) or Input.is_down(Keys.KEY_RIGHT_CONTROL)):
                self.adjust(self.increment // -10)
            else:
                self.adjust(self.increment * -1)
        if Input.is_pressed(Keys.KEY_RIGHT):
            if self.mini_adjust and (Input.is_down(Keys.KEY_LEFT_CONTROL) or Input.is_down(Keys.KEY_RIGHT_CONTROL)):
                self.adjust(self.increment // 10)
            else:
                self.adjust(self.increment)

    def __repr__(self) -> str:
        return f"{self.name} Slider: {self.value}"