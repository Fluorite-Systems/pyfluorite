from .widget import Widget

class Container(Widget):
    def __init__(self, parent: Widget, direction: str = "ver"):
        super().__init__(parent, False)

        self.type = "container"
        self.params = {
            "direction": direction
        }

        self._setup()
