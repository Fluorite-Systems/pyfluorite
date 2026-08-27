from .widget import Widget
from ..event import Event

import os
import mmap
import uuid
import struct


class AccelGraphicsView(Widget):
    def __init__(self, parent: Widget,
                 shm: str = str(uuid.uuid4()),
                 buffer_width: int = 1920,
                 buffer_height: int = 1080,
                 connect: bool = True):
        super().__init__(parent, False)

        self.type = "accelgraphicsview"

        self._setup()

        self.view_size_changed = Event(
            self.name, "accelgraphicsview_view_size_changed"
        )

        self.shm = shm

        self._connected = False
        self.buffer_width = buffer_width
        self.buffer_height = buffer_height
        self.max_data_size = buffer_width * buffer_height * 3
        self.header_size = 8  # width (4) + height (4)
        self.buffer_size = self.max_data_size + self.header_size

        if connect:
            self._connect()

    def _connect(self):
        shm_path = f"/dev/shm/{self.shm}"

        self.fd = os.open(shm_path, os.O_RDWR | os.O_CREAT, 0o666)
        os.ftruncate(self.fd, self.buffer_size * 2)
        self.mmap = mmap.mmap(self.fd, self.buffer_size * 2,
                             mmap.MAP_SHARED, mmap.PROT_WRITE)

        self.active_buffer = 0
        self._connected = True

    def _cleanup(self):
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
        try:
            os.unlink(f"/dev/shm/{self.shm}")
        except:
            pass

    def send(self, data: bytes, width: int, height: int):
        """Отправка с заголовком: width (4) + height (4) + data"""
        data_size = len(data)

        if data_size > self.max_data_size:
            raise ValueError(
                f"Data too large: {data_size} > max {self.max_data_size}"
            )

        header = struct.pack('II', width, height)

        self.active_buffer = 1 - self.active_buffer
        offset = self.active_buffer * self.buffer_size

        self.mmap.seek(offset)
        self.mmap.write(header)
        self.mmap.write(data)

    def send_surface(self, surface):
        import pygame
        width, height = surface.get_size()
        data = pygame.image.tobytes(surface, 'RGB')
        return self.send(data, width, height)

    def start(self):
        self._call_method(
            "start",
            shm=self.shm,
            buffer_size=self.buffer_size
        )

    def stop(self):
        self._call_method("stop")
