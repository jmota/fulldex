"""Opt-in experimental in-core Superstar Saga hammer command assist.

Apply after the standard Bros cheat patch to the pinned host source, then build
and validate gameplay before shipping. The feature is limited to the calibrated
Luigi hammer animation in the matching US title.
"""
from pathlib import Path
import sys
import shutil

path = Path(sys.argv[1]) / 'libretro/n3ds/pk_n3ds_core.cpp'
source = path.read_text(encoding='utf-8')
shutil.copyfile(Path(__file__).with_name('bros_hammer_detector.h'), path.with_name('bros_hammer_detector.h'))


def replace(old, new):
    global source
    if source.count(old) != 1:
        raise RuntimeError(f'Expected one match for {old!r}')
    source = source.replace(old, new)


if '#include <cstdlib>' not in source:
    replace('#include <cstring>', '#include <cstring>\n#include <cstdlib>')

replace('#include <cstring>', '#include <cstring>\n#include \"bros_hammer_detector.h\"')

replace('N3dsGameInput given;', '''N3dsGameInput given;
BrosTitle brosActionTitle = BrosTitle::None;
bool brosActionEnabled = false;
BrosHammerDetector brosHammerDetector;''')
replace('// The window, as the host tells it: pokedaisy_panel\'s WxH.', '''// Experimental action-state detector. Reads only the verified guest object.
void bros_apply_action_command() {
    if (!brosActionEnabled || brosActionTitle != BrosTitle::SuperstarSaga || !azahar().IsPoweredOn()) return;
    uint32_t object[0xB8 / 4]{};
    if (brosHammerDetector.update(object, memory(0x300D6558, object, nullptr, sizeof(object))))
        given.keys |= 1u << RETRO_DEVICE_ID_JOYPAD_B;
}

// The window, as the host tells it: pokedaisy_panel's WxH.''')
replace('    const BrosTitle brosGame = bros_title(info->path);', '''    const BrosTitle brosGame = bros_title(info->path);
    brosActionTitle = brosGame;
    brosHammerDetector.fired = false;
    const char* actionOptIn = std::getenv("BROS_EXPERIMENTAL_AUTO_HAMMER");
    brosActionEnabled = actionOptIn && !std::strcmp(actionOptIn, "1");''')
replace('RETRO_API void retro_unload_game(void)\n{', '''RETRO_API void retro_unload_game(void)
{
    brosActionTitle = BrosTitle::None;
    brosActionEnabled = false; brosHammerDetector.fired = false;''')
replace('    given = n3ds_overlay_input(in);', '''    given = n3ds_overlay_input(in);
    bros_apply_action_command();''')
path.write_text(source, encoding='utf-8')


