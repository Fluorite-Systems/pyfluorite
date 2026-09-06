from .widget import Widget
from ..event import Event

import os
import mmap
import struct
import time


class AccelGraphicsView(Widget):
    def __init__(self, parent: Widget):
        super().__init__(parent, False)

        self.type = "accelgraphicsview"

        self._setup()

        self.view_size_changed = Event(
            self.name, "accelgraphicsview_view_size_changed"
        )
        self.input_event = Event(
            self.name, "accelgraphicsview_input"
        )

        self._connected = False
        self.header_size = 8
        self.buffer_size = -1

    def _connect(self, shm_path: str, buffer_size: int) -> None:

        self.buffer_size = buffer_size

        while not os.path.exists(shm_path):
            time.sleep(0.05)

        self.fd = os.open(shm_path, os.O_RDWR)
        self.mmap = mmap.mmap(self.fd, buffer_size * 2,
                             mmap.MAP_SHARED, mmap.PROT_WRITE)

        self.active_buffer = 0
        self._connected = True

    def _cleanup(self) -> None:
        if self.mmap:
            try:
                self.mmap.close()
            except:
                pass
            self.mmap = None
        if self.fd:
            try:
                os.close(self.fd)
            except:
                pass
            self.fd = None

    def send(self, data: bytes, width: int, height: int) -> None:
        data_size = len(data)

        if data_size > self.buffer_size:
            raise ValueError(
                f"Data too large: {data_size} > max {self.buffer_size}"
            )

        header = struct.pack('II', width, height)

        self.active_buffer = 1 - self.active_buffer
        offset = self.active_buffer * self.buffer_size

        self.mmap.seek(offset)
        self.mmap.write(header)
        self.mmap.write(data)

    def start(self) -> None:
        r = self._call_method("start")["reply"]
        self._connect(r["shm_path"], r["buffer_size"])

    def stop(self) -> None:
        self._call_method("stop")
