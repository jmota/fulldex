"""Dream Team Rev 1 enemy EXP multiplier candidate, with original code validation."""
import argparse

HOOK = 0x004FEEC0
CAVE = 0x0063C3D0
ORIGINAL = 0xE1A01000

def branch(source,destination):
    distance=destination-source-8
    if distance%4 or not -(1<<25)<=distance<(1<<25):
        raise ValueError("ARM branch outside range")
    return 0xEA000000 | ((distance//4)&0xFFFFFF)

def words(multiplier):
    if multiplier not in (20,40,60,80): raise ValueError(multiplier)
    first=0xE0601200 if multiplier==60 else 0xE0801100
    shift={20:2,40:3,60:2,80:4}[multiplier]
    second=0xE1A01001 | (shift<<7)
    return [(CAVE,0,first),(CAVE+4,0,second),
            (CAVE+8,0,branch(CAVE+8,HOOK+4)),
            (HOOK,ORIGINAL,branch(HOOK,CAVE))]

def reversible_lines(multiplier):
    anchor_address, anchor_value = HOOK+4, 0xE59F3204
    return [f"*BROS_PATCH32 {address:08X} {original:08X} {replacement:08X} {anchor_address:08X} {anchor_value:08X}"
            for address,original,replacement in words(multiplier)] + ["D2000000 00000000"]

def test_codes(multiplier):
    lines=[]
    for address,original,replacement in words(multiplier):
        lines.extend([f"5{address:07X} {original:08X}",f"0{address:07X} {replacement:08X}","D2000000 00000000"])
    return lines

if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("multiplier",type=int,choices=(20,40,60,80));args=parser.parse_args()
    print(f"[EXP multiplier {args.multiplier}x]")
    print("*citra_enabled")
    print("\n".join(test_codes(args.multiplier)))
