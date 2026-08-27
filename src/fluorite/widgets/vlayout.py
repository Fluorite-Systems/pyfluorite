from .widget import Widget


class VLayout(Widget):
    def __init__(self, parent: Widget):
        super().__init__(parent, False)

        self.type = "vlayout"

        self._setup()
