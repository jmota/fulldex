"""Superstar Saga US: protect both player battle HP/BP setters against decreases."""
from dream_exp import branch

HOOKS = {"HP": (0x28C618, 0x43FF50, 0xE1C010B0),
         "BP": (0x28C5E4, 0x43FF80, 0xE1C010B2)}


def words(resource):
    hook, cave, original = HOOKS[resource]
    current = 0xE1D030B0 if resource == "HP" else 0xE1D030B2
    code = [
        0xE5102570,  # actor identifier relative to HP/BP
        0xE2422801,  # player identifier base
        0xE3520001,  # Mario and Luigi
        0x8A000002,  # nonplayer: original store
        current,
        0xE1510003,
        0x312FFF1E,  # prevent a decrease
        original,
        branch(cave + 32, hook + 4),
    ]
    return [(cave + i * 4, 0, word) for i, word in enumerate(code)] + [(hook, original, branch(hook, cave))]


def test_codes(resource):
    lines=[]
    for address, original, replacement in words(resource):
        lines.extend([f"5{address:07X} {original:08X}",f"0{address:07X} {replacement:08X}","D2000000 00000000"])
    return lines


def reversible_lines(resource):
    hook, _, _ = HOOKS[resource]
    return [f"*BROS_PATCH32 {address:08X} {original:08X} {replacement:08X} {hook+4:08X} E12FFF1E"
            for address,original,replacement in words(resource)] + ["D2000000 00000000"]


if __name__ == "__main__":
    for resource in ("HP", "BP"):
        print(f"[Infinite {resource}]")
        print("*citra_enabled")
        print("\n".join(test_codes(resource)))
        print()
