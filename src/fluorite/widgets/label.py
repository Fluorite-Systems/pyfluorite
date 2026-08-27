from .widget import Widget


class Label(Widget):
    def __init__(self, parent: Widget,
                 text: str = "", style: str = "normal"):
        super().__init__(parent, False)

        self.type = "label"
        self.params = {
            "text": text,
            "style": style
        }

        self._setup()

    def set_text(self, text: str):
        self._call_method("set_text", text=text)
