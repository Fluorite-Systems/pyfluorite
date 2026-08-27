from .widget import Widget
from ..event import Event


class CheckBox(Widget):
    def __init__(self, parent: Widget,
                 text: str = ""):
        super().__init__(parent, False)

        self.type = "checkbox"
        self.params = {"text": text}

        self._setup()

        self.pressed = Event(self.name, "checkbox_checked")

    def set_text(self, text: str):
        self._call_method("set_text", text=text)
