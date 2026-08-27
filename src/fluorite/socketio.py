import socket
import json
import os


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

        data = f"{json.dumps(data, ensure_ascii=False)}\x00".encode("utf-8")
        self.socket.sendall(data)

        reply = self.receive(True)
        return reply
    
    def receive(self, blocking: bool = False) -> dict | None:

        try:

            if blocking:
                self.socket.setblocking(True)

            chunks = []

            while True:
                data = self.socket.recv(1024)
                chunks.append(data)
                if b"\x00" in data:
                    break

                if not data:
                    chunks = None
                    break

            if blocking:
                self.socket.setblocking(False)

            if chunks == None:
                return None

            data = b"".join(chunks).decode("utf-8")
            datas = data.split("\x00")
            r = None

            for i in datas:
                if not i:
                    datas.remove
                    continue
                r = json.loads(i)

            return r

        except BlockingIOError:
            return {}

        except KeyboardInterrupt:
            return None
