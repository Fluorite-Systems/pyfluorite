from .widget import Widget


class Terminal(Widget):
    def __init__(self, parent: Widget):
        super().__init__(parent, False)

        self.type = "terminal"
        self.params = {}

        self._setup()
