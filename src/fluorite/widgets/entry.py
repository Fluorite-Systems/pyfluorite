from .widget import Widget


class Entry(Widget):
    def __init__(self, parent: Widget):
        super().__init__(parent, False)

        self.type = "entry"

        self._setup()

    def set_text(self, text: str):

        self._call_method("set_text", text=text)
