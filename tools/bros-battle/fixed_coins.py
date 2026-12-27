"""Fixed 20,000 coin cheat definitions for the three supported US releases."""
import argparse

COIN_FIELDS = {
    "00040000000D5A00": 0x006E85EC,
    "0004000000132700": 0x007BB1C4,
    "00040000001B8F00": 0x004A2810,
}
COINS = 20000

def lines(title_id):
    address = COIN_FIELDS[title_id]
    return [f"0{address:07X} {COINS:08X}", "D2000000 00000000"]

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("title_id", choices=COIN_FIELDS)
    parser.add_argument("--enabled", action="store_true")
    args = parser.parse_args()
    print("[Fixed Coins 20000]")
    print("*Maintains a balance of 20000 coins while enabled.")
    if args.enabled:
        print("*citra_enabled")
    print("\n".join(lines(args.title_id)))
