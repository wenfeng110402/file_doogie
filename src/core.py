import math
import struct
import zlib
from pathlib import Path
from typing import Optional
from PIL import Image

class DoggieCodec:
    MAGIC = b"DOGE"

    @staticmethod
    def _build_payload(file_pt: Path) -> bytes:
        raw = file_pt.read_bytes()
        compressed = zlib.compress(raw, level=9)
        name = file_pt.name.encode("utf-8")
        if len(name) > 65535:
            raise ValueError("File name too long")
        header = (
            DoggieCodec.MAGIC
            + struct.pack(">H", len(name))
            + name
            + struct.pack(">I", len(compressed))
        )
        return header + compressed

    @staticmethod
    def _parse_payload(data: bytes) -> tuple[str, bytes]:
        if len(data) < 10:
            raise ValueError("Invalid image payload")
        if data[:4] != DoggieCodec.MAGIC:
            raise ValueError("Invalid magic header")
        name_len = struct.unpack(">H", data[4:6])[0]
        cursor = 6
        name_end = cursor + name_len
        if name_end + 4 > len(data):
            raise ValueError("Invalid payload header")
        filename = data[cursor:name_end].decode("utf-8")
        cursor = name_end
        payload_len = struct.unpack(">I", data[cursor:cursor + 4])[0]
        cursor += 4
        payload_end = cursor + payload_len
        if payload_end > len(data):
            raise ValueError("Corrupted payload length")
        raw = zlib.decompress(data[cursor:payload_end])
        return filename, raw

    @staticmethod
    def encode(file_pt: Path, output_pt: Path) -> None:
        if not file_pt.exists() or not file_pt.is_file():
            raise FileNotFoundError(f"Input file not found: {file_pt}")
        payload = DoggieCodec._build_payload(file_pt)
        side = max(1, math.ceil(math.sqrt(len(payload))))
        total = side * side
        padded = payload + b"\x00" * (total - len(payload))
        img = Image.frombytes("L", (side, side), padded)
        output_pt.parent.mkdir(parents=True, exist_ok=True)
        img.save(output_pt, format="PNG")

    @staticmethod
    def decode(image_pt: Path, output_pt: Optional[Path] = None) -> Path:
        if not image_pt.exists() or not image_pt.is_file():
            raise FileNotFoundError(f"Image file not found: {image_pt}")
        with Image.open(image_pt) as img:
            data = img.convert("L").tobytes()
        filename, raw = DoggieCodec._parse_payload(data)
        if output_pt is None:
            target = image_pt.parent / filename
        elif output_pt.exists() and output_pt.is_dir():
            target = output_pt / filename
        elif output_pt.suffix == "":
            output_pt.mkdir(parents=True, exist_ok=True)
            target = output_pt / filename
        else:
            output_pt.parent.mkdir(parents=True, exist_ok=True)
            target = output_pt
        target.write_bytes(raw)
        return target
