from ..event import Event

import uuid


class Widget:
    def __init__(self, parent: Widget | None,
                 auto_setup: bool = True, app = None) -> None:

        if not app:
            from ..app import Application
            self._app = Application.instance()
        else:
            self._app = app

        self.parent = parent

        self.name = "none"

        self.children = {}

        self.type = "widget"
        self.params = {} 

        if auto_setup:
            self._setup()

    def _setup(self) -> None:

        self._update_json()

        self.name = f"{self.type}-{str(uuid.uuid4()).split("-")[0]}"

        if self.parent: 
            self._app.widgets[self.name] = self
            self.parent.children[self.name] = self
            self._app._vtree._add_child(self.parent, self)

    def _update_json(self) -> None:

        self._json = {
            "type": self.type
        }
        self._json.update(self.params)

    def _call_method(self, method: str, **kwargs) -> dict:

        r = self._app._socketio.send(
            {
                "uuid": self._app.uuid,
                "type": "call_method",
                "name": self.name,
                "method": method,
                "args": kwargs
            }
        )

        return r if isinstance(r, dict) else {}

    def set_size(self, size: tuple[int, int]):

        self._call_method("set_width", width=size[0])
        self._call_method("set_height", height=size[1])

    def set_width(self, width: int):

        self._call_method("set_width", width=width)

    def set_height(self, height: int):

        self._call_method("set_height", height=height)

    def clear_children(self):

       self._app._vtree._clear_children(self)

    def delete(self, notify_appserver: bool = False):

        print("deleting", self.name)

        for i in dir(self):
            if isinstance(getattr(self, i), Event):
                getattr(self, i).destroy()

        while self.children:
            self.children[next(iter(self.children))].delete()

        if isinstance(self.parent, Widget):
            if self.name in self.parent.children:
                self.parent.children.pop(self.name)

        if self.name in self._app.widgets:
            self._app.widgets.pop(self.name)

        if notify_appserver:
            self._app._socketio.send(
                {
                    "uuid": self._app.uuid,
                    "type": "update_children",
                    "name": self.parent.name,
                    "children": list(self.parent.children.keys())
                }
                
            )
