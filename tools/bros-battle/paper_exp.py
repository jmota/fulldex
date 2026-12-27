"""Paper Jam USA battle EXP multiplier."""
import argparse
from dream_exp import branch

HOOK = 0x3F1988
CAVE = 0x691460
ORIGINAL = 0xE08CC002
ANCHOR = 0xE151000C

def words(multiplier):
    if multiplier not in (20, 40, 60, 80):
        raise ValueError(multiplier)
    first = 0xE06CC20C if multiplier == 60 else 0xE08CC10C
    shift = {20: 2, 40: 3, 60: 2, 80: 4}[multiplier]
    second = 0xE1A0C00C | (shift << 7)
    return [(CAVE, 0, first), (CAVE + 4, 0, second),
            (CAVE + 8, 0, ORIGINAL),
            (CAVE + 12, 0, branch(CAVE + 12, HOOK + 4)),
            (HOOK, ORIGINAL, branch(HOOK, CAVE))]

def test_codes(multiplier):
    lines = []
    for address, original, replacement in words(multiplier):
        lines.extend([f"5{address:07X} {original:08X}", f"0{address:07X} {replacement:08X}", "D2000000 00000000"])
    return lines

def reversible_lines(multiplier):
    return [f"*BROS_PATCH32 {address:08X} {original:08X} {replacement:08X} {HOOK+4:08X} {ANCHOR:08X}"
            for address, original, replacement in words(multiplier)] + ["D2000000 00000000"]

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("multiplier", type=int, choices=(20, 40, 60, 80))
    args = parser.parse_args()
    print(f"[EXP multiplier {args.multiplier}x]")
    print("*citra_enabled")
    print("\n".join(test_codes(args.multiplier)))
