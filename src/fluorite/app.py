from . import vtree, socketio
from .widgets.widget import Widget

import os


class SingletonMeta(type):
    _instances = {}

    def __call__(cls, *args, **kwargs):
        if cls in cls._instances:
            raise Exception(
                f"{cls.__name__} singleton already exists"
            )
        
        instance = cls.__new__(cls, *args, **kwargs)
        
        cls._instances[cls] = instance
        
        for base in cls.__mro__:
            if base.__name__ == 'Application':
                cls._instances[base] = instance

        cls.__init__(instance, *args, **kwargs)
        
        return instance

    def instance(cls):
        if cls not in cls._instances:
            raise RuntimeError(
                f"Create {cls.__name__} instance before calling instance()"
            )
        return cls._instances[cls]


class Application(metaclass=SingletonMeta):
    def __init__(self, name: str = "App", package: str = "none",
                 window_size: tuple[int, int] = (400, 350),
                 window_type: str = "normal")-> None:

        self._precheck()

        self.name = name
        self.package = package

        self._window_size = window_size
        self._window_type = window_type

        self._socketio = socketio.SocketIO()

        self._vtree = vtree.VirtualTree(self)

        self.widgets = {}
        self._event_handlers = []

        self._alive = False

        self._init()

    def _precheck(self) -> None:

        if not "XDG_RUNTIME_DIR" in os.environ:
            raise RuntimeError("XDG_RUNTIME_DIR is not set")

    def _init(self) -> None:

        r = self._socketio.send(
            {
                "type": "init_client",
                "title": self.name,
                "package": self.package,
                "width": self._window_size[0],
                "height": self._window_size[1],
                "windowtype": self._window_type
            }
        )

        if r:
            self.uuid = r["uuid"]
        else:
            raise RuntimeError("appserver returned empty answer to init_client")

        self.root_widget = Widget(None, False, self)

    def append_title(self, title: str) -> None:

        self._socketio.send(
            {
                "type": "append_title",
                "uuid": self.uuid,
                "title": title     
            }
        )

    def spawn_effect(self, type: str = "confetti") -> None:

        self._socketio.send(
            {
                "type": "spawn_effect",
                "uuid": self.uuid,
                "effect": type            
            }
        )

    def process_event(self, event: dict | None) -> None:

        if event is None:
            self._alive = False
            return

        if "type" not in event:
            return

        if event["type"] in ["files_choosen"] and "name" not in event:
            event["name"] = None

        kwargs = {k: v for k, v in event.items() if k not in ["type", "name"]}

        for h in self._event_handlers:
            if h.type == event["type"] and h.name == event["name"]:
                if kwargs:
                    h.trigger(**kwargs)
                else:
                    h.trigger()

    def mainloop(self) -> None:

        self._alive = True
        
        while self._alive:
            self.tick(True)

    def tick(self, blocking: bool = False) -> None:

        data = self._socketio.receive(blocking)
        self.process_event(data)

