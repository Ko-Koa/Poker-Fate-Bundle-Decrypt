import struct
from typing import Literal, Optional


class BinaryReader:
    def __init__(self, data: bytearray, endian: Optional[Literal["<", ">"]] = None):
        self.src = data
        self._endian = endian or "<"
        self._offset = 0

    def _read(self, fmt: str) -> int:
        full_fmt = self._endian + fmt
        value = struct.unpack_from(full_fmt, buffer=self.src, offset=self._offset)[0]
        self._offset += struct.calcsize(full_fmt)
        return value

    def read_int8(self) -> int:
        return self._read("b")

    def read_uint8(self) -> int:
        return self._read("B")

    def read_int16(self) -> int:
        return self._read("h")

    def read_uint16(self) -> int:
        return self._read("H")

    def read_int(self) -> int:
        return self._read("i")

    def read_uint(self) -> int:
        return self._read("I")

    def read_int64(self) -> int:
        return self._read("q")

    def read_uint64(self) -> int:
        return self._read("Q")

    def read_bytes(self, length: int) -> bytes:
        if length < 0:
            raise ValueError("Length must be non-negative")
        data = self.src[self._offset: self._offset + length]
        self._offset += length
        return bytes(data)

    def varint(self) -> int:
        v = 0
        shift = 0
        while True:
            b = self.read_uint8()
            v |= (b & 0x7F) << shift
            if not (b & 0x80):
                return v
            shift += 7
            if shift > 63:
                raise OverflowError("varint too long")

    def read_string_from_bytes(self, length: int, encoding: str = "UTF-8"):
        return self.read_bytes(length).decode(encoding)

    def read_varint_string(self, encoding: str = "utf-8") -> str:
        string_length = self.varint()
        return self.read_bytes(string_length).decode(encoding, "replace")

    def zigzag(self) -> int:
        u = self.varint()
        return (u >> 1) ^ (0 - (u & 1))

    def set_endian(self, endian: Literal["<", ">"]) -> None:
        self._endian = endian

    @property
    def position(self) -> int:
        return self._offset

    @property
    def size(self) -> int:
        return len(self.src)

    @property
    def endian(self) -> str:
        return "Little" if self._endian == "<" else "Big"

    @property
    def remain_bytes(self):
        return self.src[self.position:]

    def add_offset(self, offset: int) -> None:
        if self._offset + offset > self.size:
            raise OverflowError("The offset is overflow")

        self._offset += offset
