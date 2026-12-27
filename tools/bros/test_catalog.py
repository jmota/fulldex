"""Generate tiny, synthetic title-header fixtures; no actual ROM data."""
from pathlib import Path
import struct
import sys

root = Path(sys.argv[1]) / "roms"
root.mkdir(parents=True, exist_ok=True)
(root / "nested").mkdir(exist_ok=True)
def fixture(filename, title_id, cart):
    header = bytearray(512)
    header[0x100:0x104] = b"NCCH"
    struct.pack_into("<Q", header, 0x118, title_id)
    if cart:
        outer = bytearray(512)
        outer[0x100:0x104] = b"NCSD"
        struct.pack_into("<I", outer, 0x120, 1)
        header = outer + header
    (root / filename).write_bytes(header)

fixture("holiday.3ds", 0x00040000000d5a00, True)
fixture("nested/another name.CCI", 0x0004000000132700, True)
fixture("third.cxi", 0x00040000001b8f00, False)
fixture("duplicate.3ds", 0x0004000000132700, True)
fixture("unrelated.3ds", 0x0004000000123400, True)
(root / "Broken.3ds").write_bytes(b"short")

fixture("bowser.3ds", 0x00040000001d1500, True)
nds = bytearray(512)
nds[:12] = b"MARIO&LUIGI2"
nds[12:16] = b"ARMP"
(root / "partners.nds").write_bytes(nds)
nds[0x1e] = 1
(root / "unsupported-revision.nds").write_bytes(nds)
