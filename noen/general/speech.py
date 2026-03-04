from accessible_output2.outputs.auto import Auto # type: ignore

_speaker = Auto()

def speak(text: str) -> None:
    _speaker.speak(str(text))