import argparse
import os
import shutil

def create_project(project_name, sounds_directory=None):
    if not os.path.exists(project_name):
        if not sounds_directory:
            os.makedirs(f"{project_name}/Sounds")
        else:
            shutil.copytree(sounds_directory, f"{project_name}/Sounds")
        with open(f"{project_name}/main.py", "w") as f:
            f.write(f"""from noen.general import Game
from noen.screens import Dialog, DialogElement, Menu, Screen

class Loop(Screen):
    pass



if __name__ == "__main__":
    game = Game()
    game.show("{project_name}", first_screen=Loop)
""")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Noen Project Creation.')
    parser.add_argument('-n', '--name', type=str, help='the name of the project', default="Noen Project")
    parser.add_argument('-s', '--sounds', type=str, help='path to an existing sounds directory to copy into the new project folder', default=None)
    args = parser.parse_args()
    create_project(project_name=args.name, sounds_directory=args.sounds)