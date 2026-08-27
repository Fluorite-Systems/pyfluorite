from .widget import Widget
from ..event import Event


class RadioButton(Widget):
    def __init__(self, parent: Widget,
                 text: str = "", selected: bool = False):
        super().__init__(parent, False)

        self.type = "radiobutton"
        self.params = {"text": text}
        
        self._setup()

        self.selected = Event(self.name, "radiobutton_selected")

        if selected:
            self.select()

    def set_text(self, text: str):
        self._call_method("set_text", text=text)

    def select(self):
        self._call_method("select")
