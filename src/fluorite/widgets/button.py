from .widget import Widget
from ..event import Event


class Button(Widget):
    def __init__(self, parent: Widget,
                 text: str = "", icon: str = "",
                 flat: bool = False,
                 compact: bool = False):
        super().__init__(parent, False)

        self.type = "button"
        self.params = {
            "text": text,
            "icon": icon,
            "flat": flat,
            "compact": compact
        }

        self._setup()

        self.pressed = Event(self.name, "button_pressed")

    def set_text(self, text: str):
        self._call_method("set_text", text=text)
