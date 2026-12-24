"""Extend the Pix battle presentation to the four Generation VI titles."""
from pathlib import Path
import sys

path = Path(sys.argv[1]) / 'libretro/n3ds/pk_n3ds_overlay.cpp'
source = path.read_text(encoding='utf-8')

def replace(old, new):
    global source
    if source.count(old) != 1:
        raise RuntimeError(f'Unexpected v5 source: {old!r}')
    source = source.replace(old, new)

replace('struct Places {', '''bool pix_gen6()
{
    return cart && (cart->title == N3dsTitle::X || cart->title == N3dsTitle::Y ||
                    cart->title == N3dsTitle::OmegaRuby || cart->title == N3dsTitle::AlphaSapphire);
}
bool pix_custom() { return pix_gen6() || pix_gen7(); }

struct Places {''')
# Shared presentation and input paths. Keep the original Gen VII Z-Power path.
source = source.replace('!pix_gen7()', '!pix_custom()').replace('if (pix_gen7())', 'if (pix_custom())').replace('if (pix_gen7() && floatingAuto)', 'if (pix_custom() && floatingAuto)').replace('if (pix_gen7() && battle', 'if (pix_custom() && battle').replace('if (moves && pix_gen7())', 'if (moves && pix_custom())')
replace('int64_t pixZUntil = 0;', 'int64_t pixZUntil = 0;\nbool pixMegaNative = false;')
replace('} else if (pix_gen7() && state == PD_BATTLE_MOVE && id == 15) {', '''} else if (pix_gen6() && state == PD_BATTLE_MOVE && id == 15) {
        pixInfoIndex = -1;
        pixMegaNative = true;
        floatingByHand = true;
        floatingAuto = false;
        say("Choose Mega Evolution on the touch screen");
    } else if (pix_gen7() && state == PD_BATTLE_MOVE && id == 15) {''')
replace('} else if (pix_gen7() && state == PD_BATTLE_MOVE && id >= 20', '} else if (pix_custom() && state == PD_BATTLE_MOVE && id >= 20')
replace('const bool haveContent = gen7 && env', 'const bool haveContent = pix_custom() && env')
replace('const bool idle = (content & PIX_TOUCH_IDLE) != 0;', 'const bool idle = gen7 && (content & PIX_TOUCH_IDLE) != 0;')
replace('const bool choice = gen7 && inBattle', 'const bool choice = pix_custom() && inBattle')
replace('((content & (PIX_TOUCH_CHOICES | PIX_TOUCH_LEARN)) ||', '((content & PIX_TOUCH_CHOICES) || (gen7 && (content & PIX_TOUCH_LEARN)) ||')
replace('const bool dedicated = gen7 && reader->scene', 'const bool dedicated = pix_custom() && reader->scene')
replace('        pixInfoIndex = -1;\n        if (state != PD_BATTLE_BUSY) pixZUntil = 0;', '''        pixInfoIndex = -1;
        if (pixMegaNative) {
            pixMegaNative = false;
            floatingByHand = false;
        }
        if (state != PD_BATTLE_BUSY) pixZUntil = 0;''')
replace('    if (gen7) {\n        const bool previous', '    if (pix_custom()) {\n        const bool previous')
replace('    floatingByHand = !up;', '    floatingByHand = !up;\n    pixMegaNative = false;')
replace('        PixArt::panel(c, zx, y, zw, stackH, 0xE9B52D, battleMove == 5, 6);\n        PixArt::z_crest(c, zx + (zw - 28) / 2, y + stackH / 3 - 12, 2);\n        PixArt::label(c, zx + 3, y + stackH * 2 / 3 - 1, zw - 6, "Z-POWER", 0xFFF9D6, 0x79501B);', '''        if (pix_gen6()) {
            PixArt::panel(c, zx, y, zw, stackH, 0x8256B8, battleMove == 5, 6);
            const int mx = zx + zw / 2, my = y + stackH / 3;
            const uint32_t prism[] = {0xEF839D, 0xF7D77D, 0x7FE2CC, 0x8AB5F0};
            for (int row = 0; row < 20; ++row) {
                const int span = row < 10 ? row + 1 : 20 - row;
                for (int col = -span; col < span; ++col)
                    pd_round_rect(c, mx + col, my - 10 + row, 1, 1, 0, prism[(row / 5) % 4]);
            }
            PixArt::label(c, zx + 3, y + stackH * 2 / 3 - 7, zw - 6, "MEGA");
            PixArt::label(c, zx + 3, y + stackH * 2 / 3 + 7, zw - 6, "EVOLVE");
        } else {
            PixArt::panel(c, zx, y, zw, stackH, 0xE9B52D, battleMove == 5, 6);
            PixArt::z_crest(c, zx + (zw - 28) / 2, y + stackH / 3 - 12, 2);
            PixArt::label(c, zx + 3, y + stackH * 2 / 3 - 1, zw - 6, "Z-POWER", 0xFFF9D6, 0x79501B);
        }''')
source = source.replace('    floatingByHand = floatingAuto = false;', '    floatingByHand = floatingAuto = false;\n    pixMegaNative = false;')
path.write_text(source, encoding='utf-8')
