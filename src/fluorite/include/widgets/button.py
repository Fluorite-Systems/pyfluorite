from .include.widgets.widget import Widget


class Button(Widget):
    def __init__(self, app, parent: Widget = None,
                 text: str = "", icon: str = ""):
        super().__init__(app, parent)

        self.type = "button"

        self._setup()
