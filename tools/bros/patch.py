"""Apply Bros. Mode to the released PokeDaisy 1.7.2 source."""
from pathlib import Path
import sys
import shutil

root = Path(sys.argv[1])
file = root / "libretro/n3ds/pk_n3ds_overlay.cpp"
source = file.read_text(encoding="utf-8")
def replace(old, new):
    global source
    if source.count(old) != 1:
        raise RuntimeError(f"Unexpected source: {old!r}")
    source = source.replace(old, new)

replace('#include "pk_n3ds_overlay.h"', '#include "pk_n3ds_overlay.h"\n#include "bros_title.h"')
replace('bool known = false; // a game the companion reads', '''bool known = false; // a game the companion reads
BrosTitle bros = BrosTitle::None;
BrosLayout brosLayout = BrosLayout::Panel;
bool bros_active() { return bros != BrosTitle::None; }''')
replace('int canvas_h() { return shell.settings.statusBar && !companionShown ? windowH - pd_status_bar_height(windowH) : windowH; }',
        'int canvas_h() { return !bros_active() && shell.settings.statusBar && !companionShown ? windowH - pd_status_bar_height(windowH) : windowH; }')
replace('    if (w <= 0 || h <= 0) return p;\n    int mode', '''    if (w <= 0 || h <= 0) return p;
    if (bros_active()) {
        if (brosLayout == BrosLayout::Main) {
            p.top = fit(w, h, TOP);
        } else if (brosLayout == BrosLayout::Touch) {
            p.touch = fit(w, h, TOUCH);
        } else {
            // Keep complete screens visible and independently scaled. Reserve a dedicated
            // touch region so overworld dialogue, battle attacks and tutorials remain unobscured.
            const double gap = std::max(6.0, h * .015);
            const double share = brosLayout == BrosLayout::Split ? 4.0 / 9.0 :
                bros == BrosTitle::DreamTeam ? .25 : bros == BrosTitle::PaperJam ? .28 : .26;
            const double room = w - gap;
            double touchW = std::min(room * share, h * TOUCH);
            double topW = std::min(room - touchW, h * TOP);
            const double th = topW / TOP, sh = touchW / TOUCH;
            const double x = (w - topW - gap - touchW) / 2;
            p.top = box(x, (h - th) / 2, topW, th);
            p.touch = box(x + topW + gap, (h - sh) / 2, touchW, sh);
        }
        return p;
    }
    int mode''')
replace('    keysWas = keys;\n    auto hit', '''    keysWas = keys;
    if (bros_active()) {
        const unsigned switchKey = bit(RETRO_DEVICE_ID_JOYPAD_R3);
        if (pressed & switchKey) {
            brosLayout = bros_next(brosLayout);
            say(brosLayout == BrosLayout::Panel ? "Bros. Mode: game + touch" :
                brosLayout == BrosLayout::Main ? "Bros. Mode: game screen" :
                brosLayout == BrosLayout::Touch ? "Bros. Mode: touch screen" : "Bros. Mode: both screens");
        }
        return keys & switchKey;
    }
    auto hit''')
replace('    known = cartPath && cart->open(cartPath);', '''    bros = bros_title(cartPath);
    brosLayout = BrosLayout::Panel;
    known = !bros_active() && cartPath && cart->open(cartPath);
    if (bros_active()) std::fprintf(stderr, "[bros] %s: detected\\n", bros_name(bros));''')
replace('    known = false;\n    hudHits.n', '    known = false;\n    bros = BrosTitle::None;\n    brosLayout = BrosLayout::Panel;\n    hudHits.n')
replace('    bar.enabled = shell.settings.statusBar;', '    if (bros_active()) bar.title = bros_name(bros);\n    bar.enabled = !bros_active() && shell.settings.statusBar;')
replace('    if (shell.settings.swapScreens && !inset)', '    if (!bros_active() && shell.settings.swapScreens && !inset)')
file.write_text(source, encoding="utf-8")
shutil.copyfile(Path(__file__).with_name("bros_title.h"), file.with_name("bros_title.h"))
