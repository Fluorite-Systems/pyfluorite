from .widget import Widget


class HLayout(Widget):
    def __init__(self, parent: Widget):
        super().__init__(parent, False)

        self.type = "hlayout"

        self._setup()
