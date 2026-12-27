"""Generate experimental Dream Team movement ability flags, preserving other bits."""
BASE = 0x006E7CD0
REAL_WORLD_MASKS = (0x3F,)
DREAM_WORLD_MASKS = (0xFC, 0x3F)
MASKS = REAL_WORLD_MASKS + DREAM_WORLD_MASKS


def generate(offset=0, masks=MASKS):
    lines = ["D3000000 00000000"]
    for i, mask in enumerate(masks):
        address = BASE + offset + i
        for bit in range(8):
            value = 1 << bit
            if mask & value:
                lines.extend([
                    f"9{address:07X} {0xFFFF ^ value:04X}0000",
                    f"DB000000 {address:08X}",
                    f"D4000000 {value:08X}",
                    f"D8000000 {address:08X}",
                    "D2000000 00000000",
                ])
    return lines


def real_world_flags():
    return generate(0, REAL_WORLD_MASKS)


def dream_world_flags():
    return generate(1, DREAM_WORLD_MASKS)


def attack_flags():
    # Pixiuchu's MLDT-Save-Editor documents real/dream battle access and all 16 attack bits.
    return generate(3, (0xCC, 0xFF, 0x3F))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--attacks", action="store_true")
    group.add_argument("--real-world", action="store_true")
    group.add_argument("--dream-world", action="store_true")
    args = parser.parse_args()
    if args.attacks:
        name, lines = "Unlock all Bros. and Luiginary attacks", attack_flags()
    elif args.real_world:
        name, lines = "Unlock real-world field transformations", real_world_flags()
    elif args.dream_world:
        name, lines = "Unlock dream-world field transformations", dream_world_flags()
    else:
        name, lines = "Unlock field transformations", generate()
    print(f"[Experimental {name}]")
    print("*citra_enabled")
    print("\n".join(lines))
