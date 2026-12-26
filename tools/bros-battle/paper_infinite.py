"""Paper Jam US: protect player battle HP/BP setters against decreases."""
from dream_exp import branch

HOOKS = {"HP": (0x56F218, 0x691400, 0xE1C010B0, 0xE5901090),
         "BP": (0x56F1E0, 0x691430, 0xE1C010B2, 0xE12FFF1E)}


def words(resource):
    hook, cave, original, _ = HOOKS[resource]
    current = 0xE1D030B0 if resource == "HP" else 0xE1D030B2
    code = [
        0xE51029BC,  # actor identifier, relative to the HP/BP pair
        0xE2422801,  # player identifier base 0x10000
        0xE3520002,  # Mario, Luigi and Paper Mario
        0x8A000002,  # nonplayer: execute original store
        current,
        0xE1510003,  # compare requested value with current resource
        0x312FFF1E,  # unsigned decrease: return from setter
        original,
        branch(cave + 32, hook + 4),
    ]
    return [(cave + i * 4, 0, word) for i, word in enumerate(code)] + [(hook, original, branch(hook, cave))]


def test_codes(resource):
    lines = []
    for address, original, replacement in words(resource):
        lines.extend([f"5{address:07X} {original:08X}", f"0{address:07X} {replacement:08X}", "D2000000 00000000"])
    return lines


def reversible_lines(resource):
    hook, _, _, anchor = HOOKS[resource]
    return [f"*BROS_PATCH32 {address:08X} {original:08X} {replacement:08X} {hook+4:08X} {anchor:08X}"
            for address, original, replacement in words(resource)] + ["D2000000 00000000"]


if __name__ == "__main__":
    for resource in ("HP", "BP"):
        print(f"[Infinite {resource}]")
        print("*citra_enabled")
        print("\n".join(test_codes(resource)))
        print()
