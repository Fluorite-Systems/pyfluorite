from .widget import Widget


class FLayout(Widget):
    def __init__(self, parent: Widget):
        super().__init__(parent, False)

        self.type = "flayout"

        self._setup()
