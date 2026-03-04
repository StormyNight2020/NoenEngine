from pathlib import Path
from re import search
from typing import Any, Dict, List, Optional

import os

from noen.audio import soundobj
Point = List[float] | List[int]
SoundData = Any
SoundPath = str


class Sound:
    def __init__(
        self,
        handle: soundobj.Sound | None = None,
        path: SoundPath = "",
        looping: bool = False,
        persist: bool = False,
        pitch: float = 1.0,
        position: Optional[Point] = None,
        volume: float = 1.0,
    ):
        self.path: SoundPath = path
        self.handle: soundobj.Sound | None = handle
        self.persist: bool = persist
        self._pitch: float = pitch
        self._position: Optional[Point] = position
        self._looping: bool = looping
        self._volume: float = volume or 1
        self._paused: bool = False

    @property
    def active(self) -> bool:
        return bool(self.handle) and (self.handle.is_playing or self._paused)

    @property
    def is_paused(self) -> bool:
        return self._paused

    @property
    def is_playing(self) -> bool:
        return self.handle.is_playing if self.handle else False

    @property
    def looping(self) -> bool:
        return self._looping

    @looping.setter
    def looping(self, new_value: bool) -> None:
        self._looping = new_value
        if self.handle:
            self.handle.looping = new_value

    @property
    def pitch(self) -> float:
        return self._pitch

    @pitch.setter
    def pitch(self, new_value: float) -> None:
        if self.handle:
            self.handle.pitch = new_value
        self._pitch = new_value

    @property
    def position(self) -> Optional[Point]:
        return self._position

    @position.setter
    def position(self, new_position: Point) -> None:
        x, y, z = new_position
        if self.handle:
            self.handle.position = (x, y, z)
        self._position = new_position

    @property
    def volume(self) -> float:
        return self._volume

    @volume.setter
    def volume(self, new_value: float) -> None:
        if self.handle:
            self.handle.volume = new_value
        self._volume = new_value

    def destroy(self) -> None:
        if self.handle:
            self.handle.stop()
            self.handle = None

    def pause(self) -> None:
        if self.handle and self.handle.is_playing:
            self.handle.pause()
            self._paused = True

    def play(self) -> None:
        if self.handle:
            self.handle.play()
            self._paused = False

    def __del__(self) -> None:
        self.destroy()


class SoundCache:
    def __init__(self, engine: soundobj.Engine) -> None:
        self.engine: soundobj.Engine = engine
        self.sounds: Dict[SoundPath, SoundPath] = {}
        self.total_size: float = 0

    def load_sound_data_from_path(self, path: SoundPath) -> Optional[SoundPath]:
        if os.path.exists(path):
            self.sounds[path] = path
            return path
        return None

    def fetch_or_load_sound_data_from_path(
        self, path: SoundPath
    ) -> Optional[SoundPath]:
        if path not in self.sounds:
            return self.load_sound_data_from_path(path=path)
        return self.sounds.get(path)

    def deinitialize(self) -> None:
        pass

    def initialize(self) -> None:
        pass

    def wipe_sound(self, path: SoundPath) -> None:
        if path in self.sounds:
            self.sounds.pop(path)

    def wipe_path(self, path: SoundPath) -> None:
        for sound_path in self.sounds.copy():
            if sound_path.startswith(path):
                self.wipe_sound(path=sound_path)

    def wipe_all(self) -> None:
        self.sounds = {}
        self.total_size = 0


class SoundManager:
    def __init__(
        self,
        engine: soundobj.Engine,
        default_extension: str = ".wav",
    ):
        """a manager to handle sound playback and caching."""
        self.default_extension: str = default_extension
        self.engine: soundobj.Engine = engine
        self.cache: SoundCache = SoundCache(engine=engine)
        self.active_sounds: List[Sound] = []
        self.orientation: int = 0

    def preload_path(
        self, path: SoundPath, exclude: str = "", extension: Optional[str] = None
    ) -> None:
        """Preload the sounds from the given path if it exists."""
        if os.path.exists(path):
            for root, _, files in os.walk(path):
                for file in files:
                    if not exclude or not search(exclude, file):
                        self.cache.load_sound_data_from_path(
                            path=os.path.join(root, file)
                        )

    def unload_path(self, path: SoundPath) -> None:
        self.cache.wipe_path(path=path)

    def play(
        self,
        path: SoundPath,
        looping: bool = False,
        position: Optional[Point] = None,
        pan: Optional[float] = None,
        pitch: float = 1.0,
        volume: float = 1.0,
        persist: bool = False,
    ) -> Optional[Sound]:
        """Plays and returns the sound from the given path if it exists.

        Args:
            path (str): the name of the sound to play
            looping (bool): Whether or not the sound plays repeatedly. Defaults to False.
                        position (Point, optional): Coordinates representing the sound's positioning in the stereo field. When set to None, the sound is stationary. Defaults to None.
            pan (float, optional): A scalar representing the sound's positioning in the stereo field rangeing from -1 to 1. (-1 is hard left, 0 is center, and 1 is hard right) Defaults to None.
            pitch (floatoptional): A scalar value acting as a multiplier to the sound's pitch. (0.5 is half speed, 1.0 is the original speed, 2.0 is double speed, ETC) Defaults to 1.
            volume (float): A scalar value acting as a multiplier to the sound's volume. (0.5 is half volume, 1.0 is the original volume, 2.0 is doubled volume, ETC) Defaults to 1.
            persist (bool, optional): Whether or not the sound should be destroyed after playback. ( set to True for sounds requiring mannual control/manipulation, and leave set to False for oneshots. Defaults to False.

        Returns:
            Optional[Sound]: The newly created sound object.
        """
        path = path if Path(path).suffix else path + self.default_extension
        sound_data: Optional[SoundData] = self.cache.fetch_or_load_sound_data_from_path(path=path)
        sound = None
        if sound_data:
            handle = soundobj.Sound(engine=self.engine, source=path)
            handle.looping = looping
            handle.pitch = pitch or 1.0
            handle.volume = volume or 1.0
            if position:
                x, y, z = position
                handle.position = (x, y, z)
                handle.spatialization_enabled = True
            else:
                handle.spatialization_enabled = False
            if pan is not None:
                handle.pan = pan

            sound = Sound(
                path=path,
                handle=handle,
                looping=looping,
                persist=persist,
                pitch=pitch,
                position=position,
                volume=volume,
            )
            self.active_sounds.append(sound)
            sound.play()
        return sound

    def destroy_all(self) -> None:
        for sound in self.active_sounds:
            sound.destroy()
        self.active_sounds = []

    def set_listener_orientation(self, value: List[float]) -> None:
        x, y, z = value[:3]
        self.engine.set_listener_direction(0, x, y, z)

    def set_listener_position(self, new_position: List[float]) -> None:
        x, y, z = new_position
        self.engine.set_listener_position(0, x, y, z)

    def update(self) -> None:
        for sound in self.active_sounds.copy():
            if not sound.active:
                if not sound.persist:
                    sound.destroy()
                self.active_sounds.remove(sound)
