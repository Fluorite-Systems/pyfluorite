from .include import vtree, socketio

import os


class Application:
    def __init__(self) -> None:

        self._precheck()

        self._socketio = socketio.SocketIO()

        self._vtree = vtree.VirtualTree()

    def _precheck(self) -> None:

        if not "XDG_RUNTIME_DIR" in os.environ:
            raise RuntimeError("XDG_RUNTIME_DIR is not set")

    def load_layout(self) -> None:

        ...

    def append_title(self) -> None:

        ...

    def mainloop(self) -> None:
        ...
