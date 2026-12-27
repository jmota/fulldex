"""Generate guarded Dream Team US Rev 1 battle HP/BP experiments."""

def infinite_resource(resource):
    if resource not in ("HP", "BP"):
        raise ValueError(resource)
    delta = 0 if resource == "HP" else 4
    lines = []
    for actor in (0x1485B4D6, 0x1485C0A2):
        # Actor signature observed in the final boss battle, plus a plausible cap.
        maximum = actor + delta
        lines.extend([
            "D3000000 14000000",
            f"{0x50000000 | (actor - 0x1A - 0x14000000):08X} 006B2A84",
            f"{0x80000000 | (maximum - 0x14000000):08X} 00000000",
            f"{0x70000000 | (maximum - 0x14000000):08X} 000003E8",
            "D3000000 00000000",
            f"DA000000 {maximum:08X}",
            f"D7000000 {maximum+2:08X}",
            "D2000000 00000000",
        ])
    return lines

if __name__ == "__main__":
    for resource in ("HP", "BP"):
        print(f"[Experimental Infinite {resource}]")
        print("*citra_enabled")
        print("\n".join(infinite_resource(resource)))
        print()
