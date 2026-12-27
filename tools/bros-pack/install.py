#!/usr/bin/env python3
"""Install the Bros. Mode cheat files with backups of any existing files."""
import argparse
import datetime
import os
from pathlib import Path
import shutil
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--data-dir", type=Path, default=Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share")) / "bros-mode",
                    help="Bros. Mode data directory")
parser.add_argument("--cheats-dir", type=Path, help="Override the Azahar cheats path")
parser.add_argument("--disable-all", action="store_true", help="Install all entries disabled")
args = parser.parse_args()
directory = args.cheats_dir or args.data_dir / "saves" / "Azahar" / "cheats"
directory.mkdir(parents=True, exist_ok=True)
source = Path(__file__).resolve().parent / "cheats"
backup = directory / ("bros-mode-backup-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
for file in sorted(source.glob("*.txt")):
    data = file.read_bytes()
    if args.disable_all:
        data = data.replace(b"*citra_enabled\r\n", b"").replace(b"*citra_enabled\n", b"")
    destination = directory / file.name
    if destination.exists():
        if destination.read_bytes() == data:
            print(f"Already installed: {destination.name}")
            continue
        backup.mkdir(exist_ok=True)
        shutil.copy2(destination, backup / file.name)
    fd, pending = tempfile.mkstemp(dir=directory, prefix=".bros-")
    with os.fdopen(fd, "wb") as handle:
        handle.write(data)
    os.replace(pending, destination)
    print(f"Installed: {destination}")
if backup.exists():
    print(f"Previous cheat files backed up: {backup}")
print("Launch Bros. Mode after installation. Original ROM files were not accessed.")
