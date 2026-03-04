from typing import Optional

from noen.audio.sound_manager import Point, Sound, SoundManager, SoundPath
from noen.general.game import Game
from noen.general.state_machine import State

class Screen(State):
    def play(
        self,
        path: SoundPath,
        looping: bool = False,
        position: Optional[Point] = None,
        pan: Optional[float] = None,
        pitch: Optional[float] = None,
        volume: Optional[float] = None,
        persist: bool = False,
    ) -> Optional[Sound]:
        """Plays and returns the sound from the given path if it exists.

        Args:
            path (str): the name of the sound to play
            looping (bool): Whether or not the sound plays repeatedly. Defaults to False.
                        position (Point, optional): Coordinates representing the sound's positioning in the stereo field. When set to None, the sound is stationary. Defaults to None.
            pan (float, optional): A scalar representing the sound's positioning in the stereo field rangeing from -1 to 1. (-1 is hard left, 0 is center, and 1 is hard right) Defaults to None.
            pitch (float, optional): A scalar value acting as a multiplier to the sound's pitch. (0.5 is half speed, 1.0 is the original speed, 2.0 is double speed, ETC) Defaults to None.
            volume (float, optional): A scalar value acting as a multiplier to the sound's volume. (0.5 is half volume, 1.0 is the original volume, 2.0 is doubled volume, ETC) Defaults to None.
            persist (bool, optional): Whether or not the sound should be destroyed after playback. ( set to True for sounds requiring mannual control/manipulation, and leave set to False for oneshots. Defaults to False.

        Returns:
            Optional[Sound]: The newly created sound object.
        """
        return Game().sound_manager.play(path, looping, position, pan, pitch, volume, persist) if Game().sound_manager else None # type: ignore

    def check_input(self) -> None:
        pass

    def update(self, delta):
        self.check_input()