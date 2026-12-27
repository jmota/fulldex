"""Generate experimental Superstar Saga USA field transformation flags."""
import argparse

ABILITY_BASE = 0x004A28F8
# The earlier checkpoint had 0x67, 0x00 and six moves. Adding 0x80 to
# the first byte and 0x07 to the second exposes Fire, Thunder, Dash and Tickle.
# Preserve undocumented bits outside those masks.
ABILITY_MASKS = (0xE7, 0x07)


def runtime_lines() -> list[str]:
    lines = ["D3000000 00000000"]
    for offset, mask in enumerate(ABILITY_MASKS):
        address = ABILITY_BASE + offset
        for shift in range(8):
            bit = 1 << shift
            if mask & bit:
                lines.extend([
                    f"9{address:07X} {0xFFFF ^ bit:04X}0000",
                    f"DB000000 {address:08X}",
                    f"D4000000 {bit:08X}",
                    f"D8000000 {address:08X}",
                    "D2000000 00000000",
                ])
    return lines


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--enabled", action="store_true")
    args = parser.parse_args()
    print("[Unlock field transformations (experimental)]")
    print("*Early field unlock. Story reward and pre-hammer progression verification pending.")
    if args.enabled:
        print("*citra_enabled")
    print("\n".join(runtime_lines()))
