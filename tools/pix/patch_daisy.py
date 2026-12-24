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

change('#include "pk_n3ds_overlay.h"', '#include "pk_n3ds_overlay.h"\n#include "pix_adaptive_touch.h"')
change("bool floatingByHand = false, floatingAuto = false;", """bool floatingByHand = false, floatingAuto = false;
PixAdaptiveTouch pixTouch;

bool pix_gen7()
{
    return cart && (cart->title == N3dsTitle::Sun || cart->title == N3dsTitle::Moon ||
                    cart->title == N3dsTitle::UltraSun || cart->title == N3dsTitle::UltraMoon);
}""")
change("    if (mode == DS_ONE && scene == N3dsScene::Screen) mode = DS_SIDE;",
       """    // Show both screens without covering the battle or exploration view.
    // Manual touch access still uses the original floating layout.
    if (mode == DS_ONE && (scene == N3dsScene::Screen || (pix_gen7() && floatingAuto)))
        mode = DS_SIDE;""")
change("""    if (wants && !floatingByHand) floatingAuto = true;
    else if (!wants) floatingAuto = false;""", """    if (pix_gen7()) {
        const bool previous = floatingAuto;
        floatingAuto = pixTouch.update(wants, pointerWas, now) && !floatingByHand;
        if (previous != floatingAuto && std::getenv("PIX_ADAPTIVE_DEBUG"))
            std::fprintf(stderr, "[pix] automatic touch %s (scene=%d battle=%d)\\n",
                         floatingAuto ? "shown" : "hidden", int(reader->scene), int(state));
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
    tapper.stop();
    snapshot""")
change("""    floatingByHand = floatingAuto = false;
    bossArmed""", """    floatingByHand = floatingAuto = false;
    pixTouch.reset();
    bossArmed""")
overlay.write_text(source, encoding="utf-8")
shutil.copyfile(Path(__file__).with_name("adaptive_touch.h"), overlay.with_name("pix_adaptive_touch.h"))
