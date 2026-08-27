from .widget import Widget


class Stretch(Widget):
    def __init__(self, parent: Widget):
        super().__init__(parent, False)

        self.type = "stretch"

        self._setup()
