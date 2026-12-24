"""Apply the Pix Gen 7 display changes to the pinned PokeDaisy 1.7.2 source."""
from pathlib import Path
import shutil
import sys

root = Path(sys.argv[1])
overlay = root / "libretro/n3ds/pk_n3ds_overlay.cpp"
source = overlay.read_text(encoding="utf-8")

def change(old, new):
    global source
    if source.count(old) != 1:
        raise RuntimeError(f"Unexpected PokeDaisy source: {old!r}")
    source = source.replace(old, new)

change('#include "pk_n3ds_overlay.h"', '#include "pk_n3ds_overlay.h"\n#include "pix_adaptive_touch.h"\n#include "pix_touch_content.h"')
change("bool floatingByHand = false, floatingAuto = false;", """bool floatingByHand = false, floatingAuto = false;
PixAdaptiveTouch pixTouch;
int pixContent = 0;
bool pix_gen7()
{
    return cart && (cart->title == N3dsTitle::Sun || cart->title == N3dsTitle::Moon ||
                    cart->title == N3dsTitle::UltraSun || cart->title == N3dsTitle::UltraMoon);
}""")
change("int canvas_h() { return shell.settings.statusBar && !companionShown ? windowH - pd_status_bar_height(windowH) : windowH; }",
       """int canvas_h() { return shell.settings.statusBar && !companionShown ? windowH - pd_pix_status_bar_height(windowH) : windowH; }""")
change("    if (mode == DS_ONE && scene == N3dsScene::Screen) mode = DS_SIDE;",
       """    if (mode == DS_ONE && scene == N3dsScene::Screen &&
        (!pix_gen7() || (floatingAuto && !floatingByHand && !(pixContent & PIX_TOUCH_CHOICES)))) mode = DS_SIDE;""")
change("""        if (floatingByHand || floatingAuto) {
            const double th = std::min(h * 0.82, w * 0.94 / TOUCH);
            p.touch = box((w - th * TOUCH) / 2, (h - th) / 2, th * TOUCH, th);
            p.floats = true;
        }""", """        if (floatingByHand || floatingAuto) {
            if (pix_gen7()) {
                // Small manual preview in the bottom-right. Native battle prompts and menus
                // have more room, and stay above the game's dialogue strip.
                const bool battle = scene == N3dsScene::Battle || (pixContent & PIX_TOUCH_CHOICES);
                const double margin = std::max(5.0, h * 0.015);
                const double reserve = battle || (reader && reader->fieldHeld) ? p.top.h * 0.23 : margin;
                const double sw = std::min(w * (floatingAuto ? 0.46 : 0.26), (p.top.h - reserve - margin) * TOUCH);
                const double sh = sw / TOUCH;
                p.touch = box(p.top.x + p.top.w - sw - margin, p.top.y + p.top.h - reserve - sh, sw, sh);
            } else {
                const double th = std::min(h * 0.82, w * 0.94 / TOUCH);
                p.touch = box((w - th * TOUCH) / 2, (h - th) / 2, th * TOUCH, th);
            }
            p.floats = true;
        }""")
change("""    const bool wants = one && (reader->scene == N3dsScene::Menu || screen);
    if (wants && !floatingByHand) floatingAuto = true;
    else if (!wants) floatingAuto = false;""", """    const bool gen7 = pix_gen7();
    int content = 0;
    const bool haveContent = gen7 && env(PD_ENV_PIX_TOUCH_CONTENT, &content);
    const bool visible = (content & PIX_TOUCH_VISIBLE) != 0;
    // The native Fight page retains Z-Power, disabled-state feedback and L+A
    // move details, including information from the player's own ROM hack.
    const bool nativeMoves = gen7 && reader->scene == N3dsScene::Battle && state == PD_BATTLE_MOVE;
    const bool choice = gen7 && reader->scene == N3dsScene::Battle && state == PD_BATTLE_BUSY &&
                        ((content & PIX_TOUCH_CHOICES) || (reader->pixBattlePrompt && (!haveContent || visible)));
    const bool dedicated = gen7 && reader->scene == N3dsScene::Screen && (!haveContent || visible);
    const bool fieldMenu = reader->scene == N3dsScene::Menu && (!gen7 || !haveContent || visible);
    const bool wants = one && (fieldMenu || screen || nativeMoves || choice || dedicated);
    if (gen7) {
        const bool previous = floatingAuto;
        floatingAuto = pixTouch.update(wants, pointerWas, now) && !floatingByHand;
        if ((previous != floatingAuto || content != pixContent || state != battleWas || reader->scene != was) &&
            std::getenv("PIX_ADAPTIVE_DEBUG"))
            std::fprintf(stderr, "[pix] touch=%d scene=%d battle=%d content=%d prompt=%d\\n",
                         int(floatingAuto), int(reader->scene), int(state), content, int(reader->pixBattlePrompt));
        pixContent = content;
    } else if (wants && !floatingByHand) floatingAuto = true;
    else if (!wants) floatingAuto = false;""")
change("""    floatingByHand = !up;
    floatingAuto = false;
}""", """    floatingByHand = !up;
    if (pix_gen7() && floatingAuto) pixTouch.hide();
    floatingAuto = false;
}""")
change("""    floatingByHand = floatingAuto = false;
    tapper.stop();
    snapshot""", """    floatingByHand = floatingAuto = false;
    pixTouch.reset();
    pixContent = 0;
    tapper.stop();
    snapshot""")
change("""    floatingByHand = floatingAuto = false;
    bossArmed""", """    floatingByHand = floatingAuto = false;
    pixTouch.reset();
    pixContent = 0;
    bossArmed""")
change("add(placed.touch, true, placed.floats ? 110 : 0, placed.floats);",
       "add(placed.touch, true, placed.floats && !pix_gen7() ? 110 : 0, placed.floats);")
overlay.write_text(source, encoding="utf-8")
shutil.copyfile(Path(__file__).with_name("adaptive_touch.h"), overlay.with_name("pix_adaptive_touch.h"))
shutil.copyfile(Path(__file__).with_name("touch_content.h"), root / "linux/pix_touch_content.h")

def edit(path, old, new):
    p = root / path
    text = p.read_text(encoding="utf-8")
    if text.count(old) != 1:
        raise RuntimeError(f"Unexpected source in {path}: {old!r}")
    p.write_text(text.replace(old, new), encoding="utf-8")

edit("linux/pd_env.h", "#define PD_ENV_SET_SCREENS 0x2001E",
     "#define PD_ENV_SET_SCREENS 0x2001E\n#define PD_ENV_PIX_TOUCH_CONTENT 0x2F001")
edit("linux/pd_env.h", "static inline int pd_status_bar_height(int h) { return PD_STATUS_BAR_HEIGHT * pd_status_bar_scale(h); }",
     """static inline int pd_status_bar_height(int h) { return PD_STATUS_BAR_HEIGHT * pd_status_bar_scale(h); }
static inline int pd_pix_status_bar_scale(int h) {
  const int s = h / 320;
  return s < 1 ? 1 : s > 3 ? 3 : s;
}
static inline int pd_pix_status_bar_height(int h) { return PD_STATUS_BAR_HEIGHT * pd_pix_status_bar_scale(h); }""")
edit("linux/main.c", '#include "pd_env.h"', '#include "pd_env.h"\n#include "pix_touch_content.h"')
edit("linux/main.c", "  case PD_ENV_SET_SCREENS: {",
     """  case PD_ENV_PIX_TOUCH_CONTENT:
    if (!data || !coreIsN3ds || !frameCopy || frameCopyW != frameW || frameCopyH != frameH)
      return false;
    *(int *)data = pix_touch_content(frameCopy, frameCopyW, frameCopyH);
    return true;
  case PD_ENV_SET_SCREENS: {""")
edit("linux/main.c", "    statusScale = pd_status_bar_scale(oh);\n    statusH = pd_status_bar_height(oh);",
     """    statusScale = coreIsN3ds ? pd_pix_status_bar_scale(oh) : pd_status_bar_scale(oh);
    statusH = coreIsN3ds ? pd_pix_status_bar_height(oh) : pd_status_bar_height(oh);""")
edit("linux/n3ds/reader.cpp", '#include "reader.h"', '#include "reader.h"\n#include <cstdio>\n#include <cstdlib>')
edit("linux/n3ds/reader.h", "    pd_battle_state battleInput = PD_BATTLE_NONE;",
     "    pd_battle_state battleInput = PD_BATTLE_NONE;\n    bool pixBattlePrompt = false;")
edit("linux/n3ds/reader.cpp", "void N3dsReader::read_battle(bool battleModule) {",
     "void N3dsReader::read_battle(bool battleModule) {\n    pixBattlePrompt = false;")
edit("linux/n3ds/reader.cpp",
     "            else if (menu == 1) battleInput = sub == 3 || sub == 5 ? PD_BATTLE_BAG_OPEN : sub == 2 ? PD_BATTLE_PARTY_OPEN : PD_BATTLE_BUSY;",
     """            else if (menu == 1) {
                battleInput = sub == 3 || sub == 5 ? PD_BATTLE_BAG_OPEN : sub == 2 ? PD_BATTLE_PARTY_OPEN : PD_BATTLE_BUSY;
                pixBattlePrompt = battleInput == PD_BATTLE_BUSY && sub != 0;
            }
            // Record changes, including unknown menu values, to match the next Deck log to screenshots.
            if (std::getenv("PIX_ADAPTIVE_DEBUG")) {
                static int lastMenu = -1, lastSub = -1;
                if (menu != lastMenu || sub != lastSub) {
                    std::fprintf(stderr, "[pix] battle menu=%u sub=%u\\n", unsigned(menu), unsigned(sub));
                    lastMenu = menu; lastSub = sub;
                }
            }""")
