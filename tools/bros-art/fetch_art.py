"""Download the four verified front covers from the public Libretro archive."""
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import quote
import hashlib
import sys

covers = {
    "00040000000D5A00": ("Mario _ Luigi - Dream Team (USA) (En,Fr,Es) (Rev 1).png", "1dbb92751161d40135bdec4789888a3cf2fd848bf82aa89f679fd08c9a1a23e3"),
    "0004000000132700": ("Mario _ Luigi - Paper Jam (USA).png", "8a21dfe00c216d2c6e2d8d85d1a0f7549356341774ea2eec8e5dcc13726c2b29"),
    "ARMP": ("Mario _ Luigi - Partners in Time (Europe) (En,Fr,De,Es,It).png", "53f46787f337498e92701ef9de6b9b9c04d10f8a52bd3c2fa8d46d6808b6038c"),
    "00040000001B8F00": ("Mario _ Luigi - Superstar Saga + Bowser's Minions (USA) (En,Fr,Es).png", "f7edff5aea02411ab1d7072d3f5e1941c8c9631ed5e5b57d7dbab57a6b2e3f44"),
}
root = Path(sys.argv[1])
root.mkdir(parents=True, exist_ok=True)
with (root / "SOURCES.txt").open("w", encoding="utf-8") as sources:
    for identifier, (name, expected) in covers.items():
        platform = "Nintendo_-_Nintendo_DS" if identifier == "ARMP" else "Nintendo_-_Nintendo_3DS"
        url = f"https://raw.githubusercontent.com/libretro-thumbnails/{platform}/master/Named_Boxarts/" + quote(name)
        with urlopen(url, timeout=30) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != expected or not data.startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError(f"Cover checksum mismatch: {identifier}")
        (root / f"{identifier}.png").write_bytes(data)
        sources.write(f"{identifier}: {url}\nSHA256: {expected}\n")
    sources.write("Game cover artwork belongs to its respective rights holders.\n")
