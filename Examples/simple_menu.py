from noen.general import Game
from noen.general.speech import speak

from noen.screens import Menu


class MainMenu(Menu):
    def __init__(self) -> None:
        super().__init__("Main Menu")
        self.add_item("Start", lambda: speak("Coming soon..."))
        self.add_item("Options", lambda: speak("Unavailible"))
        self.add_item("Exit", self.pop)


if __name__ == "__main__":
    game = Game()
    game.run(title="Incredible Game!", first_screen=MainMenu())