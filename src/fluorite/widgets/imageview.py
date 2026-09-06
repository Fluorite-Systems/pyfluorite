from .widget import Widget


class ImageView(Widget):
    def __init__(self, parent: Widget, source: str = "",
                 keep_aspect_ratio: bool = True,
                 full_cover: bool = False):
        super().__init__(parent, False)

        self.type = "imageview"
        self.params = {
            "source": source,
            "quality": "high",
            "keep_aspect_ratio": keep_aspect_ratio,
            "full_cover": full_cover
        }

        self._setup()

    def set_source(self, source: str):

        self._call_method("set_source", source=source)