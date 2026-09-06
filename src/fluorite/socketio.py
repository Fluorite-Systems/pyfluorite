import socket
import json
import os
import struct
from .messagepack import MsgPackEncoder, MsgPackDecoder


class SocketIO:
    def __init__(self):

        self.socket = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.socket.setblocking(False)

        self._connect()

    def _connect(self):

        try:

            self.socket.connect(
                os.path.join(os.environ["XDG_RUNTIME_DIR"], "flos.socket")
            )

        except FileNotFoundError:
            raise RuntimeError("Appserver socket is unaccesible")

    def send(self, data: dict):

        print(data if data["type"] in ["add_children"] else data["type"])

        data = MsgPackEncoder.pack(data)

        prefix = struct.pack(">I", len(data))

        self.socket.sendall(prefix + data)

        reply = self.receive(True)
        return reply
    
    def receive(self, blocking: bool = True) -> dict | None:

        original_blocking = self.socket.getblocking()

        try:

            self.socket.setblocking(blocking)

            data_lenght_b = self.socket.recv(4, socket.MSG_WAITALL)

            if not data_lenght_b:
                return None

            if len(data_lenght_b) < 4:
                return None

            data_lenght = struct.unpack(">I", data_lenght_b)[0]

            if not blocking:
                self.socket.setblocking(True)

            data = self.socket.recv(data_lenght, socket.MSG_WAITALL)

            if len(data) < data_lenght:
                return None

            return MsgPackDecoder.unpack(data)

        except BlockingIOError:
            return {}

        except (BrokenPipeError, ConnectionResetError, OSError):
            return None

        except KeyboardInterrupt:
            return None

        finally:
            try:
                self.socket.setblocking(original_blocking)
            except OSError:
                pass
