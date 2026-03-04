"""a simple example demonstrating a dialog"""
from noen.general import Game

from noen.screens import Button, Checkbox, Dialog, ItemList, TextInput


# To use a Noen dialog, just inherit from the dialog class
# Then, you can use the Dialog.add method to insert various dialog elements in the order you'd like them to appear

class CreationDialog(Dialog):
    def __init__(self) -> None:
        super().__init__(title="Creation")
        self.name = self.add_element(TextInput(name="Name"))
        self.gender = self.add_element(ItemList(name="Gender", items=["Male", "Female", "Other"]))
        self.race = self.add_element(ItemList(name="Race", items=["Human", "Elf", "Dwarf"]))
        self.awesomeness = self.add_element(Checkbox(name="Awesomeness"))
        self.add_element(Button(name="Submit", callback=self.pop))



if __name__ == "__main__":
    game = Game()
    game.run(title="The Character Creation Game", first_screen=CreationDialog())