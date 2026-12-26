from pathlib import Path
import struct
import zlib

size = 256
pixels = bytearray()
letters = [
    ("B", 62, ("11110", "10001", "10001", "11110", "10001", "10001", "11110")),
    ("M", 157, ("10001", "11011", "10101", "10101", "10001", "10001", "10001")),
]
for y in range(size):
    pixels.append(0)
    for x in range(size):
        dx, dy = x - 128, y - 128
        if dx*dx + dy*dy > 124*124:
            color = (0, 0, 0, 0)
        else:
            color = (22, 37, 54, 255)
            if 34 <= x < 123 and 56 <= y < 200:
                color = (215, 60, 56, 255)
            elif 133 <= x < 222 and 56 <= y < 200:
                color = (50, 164, 108, 255)
            for _, origin, bitmap in letters:
                if origin <= x < origin + 5*8 and 100 <= y < 100+7*8 and bitmap[(y-100)//8][(x-origin)//8] == "1":
                    color = (255, 249, 232, 255)
        pixels.extend(color)
def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff)
png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(pixels, 9)) + chunk(b"IEND", b"")
Path(__file__).with_name("bros-made-mod.png").write_bytes(png)
