import struct


class MsgPackEncoder:
    @classmethod
    def pack(cls, obj) -> bytes:
        if obj is None:
            return b"\xc0"
        
        if isinstance(obj, bool):
            return b"\xc3" if obj else b"\xc2"
        
        if isinstance(obj, int):
            return cls._pack_int(obj)
            
        if isinstance(obj, str):
            return cls._pack_str(obj)
            
        if isinstance(obj, list) or isinstance(obj, tuple):
            return cls._pack_array(obj)
            
        if isinstance(obj, dict):
            return cls._pack_map(obj)
            
        raise TypeError(f"Type {type(obj)} is not supported")

    @classmethod
    def _pack_int(cls, n: int) -> bytes:
        if 0 <= n <= 127:
            return bytes([n])
        if -32 <= n < 0:
            return bytes([0xe0 | (n + 32)])
        
        if 0 <= n <= 0xff:
            return struct.pack(">BB", 0xcc, n)
        if 0 <= n <= 0xffff:
            return struct.pack(">BH", 0xcd, n)
        if 0 <= n <= 0xffffffff:
            return struct.pack(">BI", 0xce, n)
        if 0 <= n <= 0xffffffffffffffff:
            return struct.pack(">BQ", 0xcf, n)
            
        if -0x80 <= n <= 0x7f:
            return struct.pack(">Bb", 0xd0, n)
        if -0x8000 <= n <= 0x7fff:
            return struct.pack(">Bh", 0xd1, n)
        if -0x80000000 <= n <= 0x7fffffff:
            return struct.pack(">Bi", 0xd2, n)
        if -0x8000000000000000 <= n <= 0x7fffffffffffffff:
            return struct.pack(">Bq", 0xd3, n)
            
        raise ValueError("Value is too high")

    @classmethod
    def _pack_str(cls, s: str) -> bytes:
        encoded = s.encode("utf-8")
        length = len(encoded)
        
        if length <= 31:
            header = bytes([0xa0 | length])
        elif length <= 0xff:
            header = struct.pack(">BB", 0xd9, length)
        elif length <= 0xffff:
            header = struct.pack(">BH", 0xda, length)
        elif length <= 0xffffffff:
            header = struct.pack(">BI", 0xdb, length)
        else:
            raise ValueError("String is too long")
            
        return header + encoded

    @classmethod
    def _pack_array(cls, arr) -> bytes:
        length = len(arr)
        if length <= 15:
            header = bytes([0x90 | length])
        elif length <= 0xffff:
            header = struct.pack(">BH", 0xdc, length)
        elif length <= 0xffffffff:
            header = struct.pack(">BI", 0xdd, length)
        else:
            raise ValueError("Array is too long")
            
        return header + b"".join(cls.pack(item) for item in arr)

    @classmethod
    def _pack_map(cls, d: dict) -> bytes:
        length = len(d)
        if length <= 15:
            header = bytes([0x80 | length])
        elif length <= 0xffff:
            header = struct.pack(">BH", 0xde, length)
        elif length <= 0xffffffff:
            header = struct.pack(">BI", 0xdf, length)
        else:
            raise ValueError("Map is too long")
            
        payload = b""
        for k, v in d.items():
            payload += cls.pack(k) + cls.pack(v)
        return header + payload


class MsgPackDecoder:
    @classmethod
    def unpack(cls, data: bytes):
        result, _ = cls._parse(data, 0)
        return result

    @classmethod
    def _parse(cls, data: bytes, offset: int):
        if offset >= len(data):
            raise ValueError("Buffer underflow")

        b = data[offset]
        offset += 1

        if b <= 0x7F:
            return b, offset

        if 0x80 <= b <= 0x8F:
            return cls._unpack_map(data, offset, b & 0x0F)

        if 0x90 <= b <= 0x9F:
            return cls._unpack_array(data, offset, b & 0x0F)

        if 0xA0 <= b <= 0xBF:
            return cls._unpack_str(data, offset, b & 0x1F)

        if 0xE0 <= b <= 0xFF:
            return b - 0x200, offset

        if b == 0xC0:
            return None, offset
        if b == 0xC2:
            return False, offset
        if b == 0xC3:
            return True, offset

        if b == 0xCC:
            val, = struct.unpack_from(">B", data, offset)
            return val, offset + 1
        if b == 0xCD:
            val, = struct.unpack_from(">H", data, offset)
            return val, offset + 2
        if b == 0xCE:
            val, = struct.unpack_from(">I", data, offset)
            return val, offset + 4
        if b == 0xCF:
            val, = struct.unpack_from(">Q", data, offset)
            return val, offset + 8

        if b == 0xD0:
            val, = struct.unpack_from(">b", data, offset)
            return val, offset + 1
        if b == 0xD1:
            val, = struct.unpack_from(">h", data, offset)
            return val, offset + 2
        if b == 0xD2:
            val, = struct.unpack_from(">i", data, offset)
            return val, offset + 4
        if b == 0xD3:
            val, = struct.unpack_from(">q", data, offset)
            return val, offset + 8

        if b == 0xD9:
            length, = struct.unpack_from(">B", data, offset)
            return cls._unpack_str(data, offset + 1, length)
        if b == 0xDA:
            length, = struct.unpack_from(">H", data, offset)
            return cls._unpack_str(data, offset + 2, length)
        if b == 0xDB:
            length, = struct.unpack_from(">I", data, offset)
            return cls._unpack_str(data, offset + 4, length)

        if b == 0xDC:
            length, = struct.unpack_from(">H", data, offset)
            return cls._unpack_array(data, offset + 2, length)
        if b == 0xDD:
            length, = struct.unpack_from(">I", data, offset)
            return cls._unpack_array(data, offset + 4, length)

        if b == 0xDE:
            length, = struct.unpack_from(">H", data, offset)
            return cls._unpack_map(data, offset + 2, length)
        if b == 0xDF:
            length, = struct.unpack_from(">I", data, offset)
            return cls._unpack_map(data, offset + 4, length)

        raise TypeError(f"Type marker {hex(b)} is not supported")

    @classmethod
    def _unpack_str(cls, data: bytes, offset: int, length: int):
        end = offset + length
        if end > len(data):
            raise ValueError("Buffer underflow while reading string")
        return data[offset:end].decode("utf-8"), end

    @classmethod
    def _unpack_array(cls, data: bytes, offset: int, length: int):
        arr = []
        for _ in range(length):
            item, offset = cls._parse(data, offset)
            arr.append(item)
        return arr, offset

    @classmethod
    def _unpack_map(cls, data: bytes, offset: int, length: int):
        d = {}
        for _ in range(length):
            key, offset = cls._parse(data, offset)
            val, offset = cls._parse(data, offset)
            d[key] = val
        return d, offset
