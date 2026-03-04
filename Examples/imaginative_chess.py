"""an incredible game demonstrating basic Noen functionality"""
from typing import List, Tuple

from noen.general import Game
from noen.general.input import Input, Keys
from noen.general.speech import speak

from noen.screens import Menu, Screen


# to create a menu, inherit from Noen's menu class and use the Menu.add method to add menu items in the order you'd like them to appear
# The Menu.add method takes the menu item you'd like to add and an optional callback to be called when the item is activated

class MainMenu(Menu):
    def __init__(self) -> None:
        super().__init__(title="Main Menu")
        self.add_item(text="Start", callback=lambda: self.push(Loop()))
        self.add_item(text="Stop", callback=self.pop)


# A common Noen idiom is to create a Screen called loop that handles your game's main loop.
# The Screen.post_init method is an easy way to handle any one-time initialization without bothering with a constructor
# The Screen.check_input method is called once at the top of each frame and is intended to be used for checking for keyboard input

class Loop(Screen):
    def post_init(self) -> None:
        self.position: List[int] = [1, 1]
        speak("Welcome to this great game. Use your arrow keys to move around and use the spacebar for loads of fun.")

    def move(self, direction: Tuple[int, int]) -> None:
        x_adjustment, y_adjustment = direction
        if self.position[0] + x_adjustment > 0 and self.position[0] + x_adjustment <= 8:
            self.position[0] += x_adjustment
        if self.position[1] + y_adjustment > 0 and self.position[1] + y_adjustment <= 8:
            self.position[1] += y_adjustment
        letters = "-abcdefgh"
        speak(f"{letters[self.position[0]]}{self.position[1]}")

    def check_input(self) -> None:
        super().check_input()
        if Input.is_pressed(Keys.KEY_SPACE):
            speak("You place a piece. Maybe you capture something, or maybe you don't. Use your imagination.")
        if Input.is_pressed(Keys.KEY_UP):
            self.move((0, 1))
        if Input.is_pressed(Keys.KEY_DOWN):
            self.move((0, -1))
        if Input.is_pressed(Keys.KEY_LEFT):
            self.move((-1, 0))
        if Input.is_pressed(Keys.KEY_RIGHT):
            self.move((1, 0))
        if Input.is_pressed(Keys.KEY_ESCAPE):
            self.pop()


# Starting a Noen application is very simple.
# Fetch the instance of the Game singleton and call the Game.show method.
# The Game.show method can take a variety of arguments, but the mandatory/most important ones are the title of the game window and the first screen to be loaded.


if __name__ == "__main__":
    game = Game()
    game.run(title="Imaginative Chess!", first_screen=MainMenu())