from typing import Callable


class Event:
    def __init__(self, name: str, type: str):

        from .app import Application

        self.app = Application.instance()
        self.name = name
        self.type = type

        self._handlers = []

        self.app._event_handlers.append(self)

    def destroy(self):

        self._handlers = []
        self.app._event_handlers.remove(self)

    def subscribe(self, callback: Callable):

        print("subscribed to", callback)

        self._handlers.append(callback)

    def unsubcribe(self, callback: Callable):

        if callback in self._handlers:
            self._handlers.remove(callback)
        else:
            raise ValueError(f"{callback} is not subscribed to this event")

    def trigger(self, *args, **kwargs):

        for h in self._handlers:
            h(*args, **kwargs)
