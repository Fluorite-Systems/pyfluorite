from .widget import Widget
from ..event import Event


class CheckBox(Widget):
    def __init__(self, parent: Widget, value: int = 0,
                 min_value: int = 0, max_value: int = 0,
                 orientation: str = "hor"):
        super().__init__(parent, False)

        self.type = "slider"
        self.params = {
            "value": value,
            "min_value": min_value,
            "max_value": max_value,
            "orientation": orientation
        }

        self._setup()

        self.value_changed = Event(self.name, "slider_value_changed")

    def set_value(self, value: int):

        self._call_method("set_value", value=value)

    def set_min_value(self, min_value: int):
    
        self._call_method("set_min_value", min_value=min_value)

    def set_max_value(self, max_value: int):
    
        self._call_method("set_max_value", max_value=max_value)

    def set_orientation(self, orientation: str):
    
        self._call_method("set_orientation", orientation=orientation)