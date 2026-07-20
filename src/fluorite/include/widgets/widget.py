class Widget:
    def __init__(self, app, parent: Widget = None):

        self._app = app
        self.parent = parent

        self.type = "widget"

    def _setup(self):

        self._app._vtree._add_child(self.parent, self)
