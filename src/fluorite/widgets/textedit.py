from .widget import Widget


class TextEdit(Widget):
    def __init__(self, parent: Widget,
                 text: str = ""):
        super().__init__(parent, False)

        self.type = "textedit"
        self.params = {"text": text}

        self._setup()

    def set_text(self, text: str) -> None:
        "Set text to widget"

        self._call_method("set_text", text=text)

    def get_text(self) -> str:
        "Get text from widget"

        r = self._call_method("get_text")
        return r["text"] if "text" in r else ""
