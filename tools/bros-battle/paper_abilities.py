"""Create an isolated Paper Jam USA slot with experimental field abilities enabled."""
from pathlib import Path
import argparse

SAVE_SIZE = 97468
ABILITY_OFFSET = 0x2FC
ABILITY_MASK = 0xF0
ABILITY_ADDRESS = 0x007BB3F4


def unlock_field_abilities(data: bytes) -> bytes:
    if len(data) != SAVE_SIZE:
        raise ValueError(f"Expected a {SAVE_SIZE}-byte Paper Jam slot")
    # Natural practice checkpoints progress from 0x0C to 0x1C, 0x5C and 0xFC.
    # Retain the lower nibble and every other save byte.
    patched = bytearray(data)
    patched[ABILITY_OFFSET] |= ABILITY_MASK
    return bytes(patched)


def runtime_lines() -> list[str]:
    """Set only the four ability bits while the game starts or loads a normal save."""
    lines = ["D3000000 00000000"]
    for bit in (0x10, 0x20, 0x40, 0x80):
        lines.extend([
            f"9{ABILITY_ADDRESS:07X} {0xFFFF ^ bit:04X}0000",
            f"DB000000 {ABILITY_ADDRESS:08X}",
            f"D4000000 {bit:08X}",
            f"D8000000 {ABILITY_ADDRESS:08X}",
            "D2000000 00000000",
        ])
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", action="store_true")
    parser.add_argument("source", type=Path, nargs="?")
    parser.add_argument("destination", type=Path, nargs="?")
    args = parser.parse_args()
    if args.runtime:
        if args.source or args.destination:
            parser.error("--runtime does not accept save paths")
        print("[Unlock field transformations (experimental)]")
        print("*Enable before loading a normal in-game save to refresh the action menu.")
        print("\n".join(runtime_lines()))
        return
    if args.source is None or args.destination is None:
        parser.error("Provide source and destination save paths, or use --runtime")
    if args.source.name not in ("ML_001.sav", "ML_002.sav"):
        parser.error("Choose an isolated Paper Jam game slot")
    original = args.source.read_bytes()
    patched = unlock_field_abilities(original)
    with args.destination.open("xb") as stream:
        stream.write(patched)
    print(f"Field abilities byte: {original[ABILITY_OFFSET]:02X} -> {patched[ABILITY_OFFSET]:02X}")


if __name__ == "__main__":
    main()
