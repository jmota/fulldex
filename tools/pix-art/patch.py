"""Polish the v3 custom battle presentation without changing emulator input."""
from pathlib import Path
import shutil
import sys

root = Path(sys.argv[1])
path = root / "libretro/n3ds/pk_n3ds_overlay.cpp"
source = path.read_text(encoding="utf-8")

def replace(old, new):
    global source
    if source.count(old) != 1:
        raise RuntimeError(f"Unexpected v3 source: {old!r}")
    source = source.replace(old, new)

replace("#include <memory>", '#include <memory>\n#include "pix_battle_art.h"')
replace("""                key_face(c, bx, by, ww, hh, id == 3 && trainer ? 0x808890 : color, id == battleAction);
                text_centred(c, bx + 4, by + (hh - 16) / 2, ww - 8, pd_tr(names[id]), 0xF8F8F8, 0x303030);""",
        """                const uint32_t tone = id == 3 && trainer ? 0x808890 : color;
                PixArt::panel(c, bx, by, ww, hh, tone, id == battleAction, id == 0 ? 6 : 4);
                PixArt::command_decor(c, bx, by, ww, hh, tone, id == 0);
                if (id == 0) PixArt::label(c, bx + 4, by + (hh - 16) / 2, ww - 8, pd_tr(names[id]));
                else {
                    PixArt::command_symbol(c, bx + 5, by + (hh - 9) / 2, id);
                    PixArt::label(c, bx + 15, by + (hh - 16) / 2, ww - 19, pd_tr(names[id]));
                }""")
replace("""                key_face(c, bx, y, rowH + 5, rowH, 0x4060A8, battleAction == BALL);""",
        """                PixArt::panel(c, bx, y, rowH + 5, rowH, 0x397BB9, battleAction == BALL, 4);""")
replace("""            key_face(c, x, by, w, h, color, battleMove == i);
            pd_text_fit(c, x + infoW + 4, by + 1, w - infoW - 8, external->move(id), 0xFFFFFF, 0x283038);""",
        """            PixArt::panel(c, x, by, w, h, color, battleMove == i, 6);
            const int nameX = x + infoW + 4;
            const char* name = external->move(id);
            const int nameRoom = w - infoW - 9;
            if (pd_text_width(name) <= nameRoom)
                pd_text(c, nameX, by + 1, name, 0xFFFFFF, 0x17243A);
            else {
                int numerator = 3;
                while (numerator > 1 && pd_text_mini_width(name, numerator, 4) > nameRoom) --numerator;
                if (pd_text_mini_width(name, numerator, 4) <= nameRoom)
                    pd_text_mini(c, nameX, by + 2, name, 0xFFFFFF, 0x17243A, numerator, 4);
                else pd_text_fit(c, nameX, by + 1, nameRoom, name, 0xFFFFFF, 0x17243A);
            }""")
replace("""            char pp[20], detail[32];
            if (maxPp > 0) std::snprintf(pp, sizeof pp, "%d/%d", me.pp[i], maxPp);
            else std::snprintf(pp, sizeof pp, "%d PP", me.pp[i]);
            const int power = external->move_power(id);
            const int pct = type >= 0 && foe.species && power > 0 ? pd_type_multiplier_pct(nullptr, type, foe.type1, foe.type2) : 100;
            if (!shell.settings.hideHints && power > 0 && pct != 100)
                std::snprintf(detail, sizeof detail, "%s %gX", pd_type_name(nullptr,type), pct / 100.0);
            else std::snprintf(detail, sizeof detail, "%s", pd_type_name(nullptr,type));
            const int ppw = pd_text_width(pp);
            pd_text_fit(c, x + infoW + 4, by + 14, w - infoW - ppw - 11, detail, 0xFFFFFF, 0x283038);
            pd_text(c, x + w - ppw - 5, by + 14, pp, 0xFFFFFF, 0x283038);
            key_face(c, x + 2, by + 3, infoW, h - 6, 0x397EB7, pixInfoIndex == i);
            text_centred(c, x + 3, by + 6, infoW - 2, "i", 0xFFFFFF, 0x283038);""",
        """            char pp[20], effect[16] = {};
            if (maxPp > 0) std::snprintf(pp, sizeof pp, "PP %d/%d", me.pp[i], maxPp);
            else std::snprintf(pp, sizeof pp, "PP %d", me.pp[i]);
            const int power = external->move_power(id);
            const int pct = type >= 0 && foe.species && power > 0 ? pd_type_multiplier_pct(nullptr, type, foe.type1, foe.type2) : 100;
            if (!shell.settings.hideHints && power > 0 && pct != 100)
                std::snprintf(effect, sizeof effect, "%gX", pct / 100.0);
            const char* typeName = pd_type_name(nullptr, type);
            int num = 3, den = 4;
            auto needed = [&]() {
                return pd_text_mini_width(typeName, num, den) + 7 +
                    (effect[0] ? pd_text_mini_width(effect, num, den) + 7 : 0) +
                    pd_text_mini_width(pp, num, den) + 5;
            };
            while (num > 1 && needed() > nameRoom) --num;
            const int tagW = pd_text_mini_width(typeName, num, den) + 6;
            const int tagX = nameX, tagY = by + h - 14;
            PixArt::tag(c, tagX, tagY, tagW, typeName, color, num, den);
            if (effect[0]) {
                const int effW = pd_text_mini_width(effect, num, den) + 6;
                PixArt::tag(c, tagX + tagW + 2, tagY, effW, effect,
                            pct > 100 ? 0x337B37 : 0x9A493E, num, den);
            }
            const int ppw = pd_text_mini_width(pp, num, den);
            pd_text_mini(c, x + w - ppw - 5, tagY + 1, pp,
                         me.pp[i] ? 0xFFFFFF : 0xFFD0BA, 0x17243A, num, den);
            PixArt::info(c, x + 2, by + (h - 15) / 2, pixInfoIndex == i);""")
replace("""        key_face(c, zx, y, zw, stackH, 0xD5A52A, battleMove == 5);
        text_centred(c, zx + 2, y + stackH / 2 - 19, zw - 4, "Z", 0xFFFFFF, 0x785210);
        text_centred(c, zx + 2, y + stackH / 2 + 3, zw - 4, "POWER", 0xFFFFFF, 0x785210);""",
        """        PixArt::panel(c, zx, y, zw, stackH, 0xE9B52D, battleMove == 5, 6);
        PixArt::z_crest(c, zx + (zw - 28) / 2, y + stackH / 3 - 12, 2);
        PixArt::label(c, zx + 3, y + stackH * 2 / 3 - 1, zw - 6, "Z-POWER", 0xFFF9D6, 0x79501B);""")
replace("""        key_face(c, backX, backY, backW, h, 0x4878C8, battleMove == 4);
        text_centred(c, backX + 2, backY + 7, backW - 4, "B", 0xFFFFFF, 0x283038);""",
        """        PixArt::panel(c, backX, backY, backW, h, 0x3E99D4, battleMove == 4, 4);
        PixArt::return_arrow(c, backX + (backW - 12) / 2, backY + 4, 1);
        PixArt::label(c, backX + 2, backY + 15, backW - 4, "B");""")
replace("""                key_face(c, cx, cy, cardW, cardH, ui_type_color(m->type), false);""",
        """                PixArt::panel(c, cx, cy, cardW, cardH, ui_type_color(m->type), false, 6);""")
path.write_text(source, encoding="utf-8")
shutil.copyfile(Path(__file__).with_name("battle_art.h"), path.with_name("pix_battle_art.h"))
