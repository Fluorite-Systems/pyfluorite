from .widget import Widget


class Icon(Widget):
    def __init__(self, parent: Widget, icon: str):
        super().__init__(parent, False)

        self.type = "icon"
        self.params = {"icon": icon}

        self._setup()
