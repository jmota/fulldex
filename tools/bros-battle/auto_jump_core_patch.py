"""Add the opt-in jump-state detector after the hammer core patch."""
from pathlib import Path
import shutil
import sys

path = Path(sys.argv[1]) / 'libretro/n3ds/pk_n3ds_core.cpp'
source = path.read_text(encoding='utf-8')
shutil.copyfile(Path(__file__).with_name('bros_jump_detector.h'), path.with_name('bros_jump_detector.h'))


def replace(old, new):
    global source
    if source.count(old) != 1:
        raise RuntimeError(f'Expected one match for {old!r}')
    source = source.replace(old, new)


replace('#include "bros_hammer_detector.h"', '#include "bros_hammer_detector.h"\n#include "bros_jump_detector.h"')
replace('BrosHammerDetector brosHammerDetector;', '''BrosHammerDetector brosHammerDetector;
BrosJumpDetector brosJumpDetector;
bool brosJumpEnabled = false;''')
replace('// The window, as the host tells it: pokedaisy_panel\'s WxH.', '''void bros_apply_jump_command() {
    if (!azahar().IsPoweredOn()) return;
    if (!brosJumpEnabled && !bros_command_enabled("Automatic Jump Commands (test)")) { brosJumpDetector.reset(); return; }
    using Detector = BrosJumpDetector;
    Detector::Sample sample;
    Detector::Profile profile;
    unsigned button;
    switch (brosActionTitle) {
    case BrosTitle::DreamTeam: {
        profile = Detector::Profile::DreamTeam;
        button = RETRO_DEVICE_ID_JOYPAD_A;
        uint32_t clock[12]{}, first[12]{}, second[12]{};
        if (memory(0x14008980, clock, nullptr, sizeof(clock)) &&
            memory(0x1400E800, first, nullptr, sizeof(first)) &&
            memory(0x1400E380, second, nullptr, sizeof(second)))
            sample = Detector::dream(clock, first, second);
        break;
    }
    case BrosTitle::PaperJam: {
        profile = Detector::Profile::PaperJam;
        button = RETRO_DEVICE_ID_JOYPAD_Y;
        static std::array<uint32_t, 0x10000 / 4> pool;
        if (memory(0x30090000, pool.data(), nullptr, sizeof(pool)))
            sample = Detector::pool(pool.data(), pool.size(), profile);
        break;
    }
    case BrosTitle::SuperstarSaga: {
        profile = Detector::Profile::SuperstarSaga;
        button = RETRO_DEVICE_ID_JOYPAD_B;
        static std::array<uint32_t, 0x40000 / 4> pool;
        if (memory(0x300C0000, pool.data(), nullptr, sizeof(pool)))
            sample = Detector::pool(pool.data(), pool.size(), profile);
        break;
    }
    default: return;
    }
    if (brosJumpDetector.update(sample, profile)) given.keys |= 1u << button;
}

// The window, as the host tells it: pokedaisy_panel's WxH.''')
replace('    brosActionEnabled = actionOptIn && !std::strcmp(actionOptIn, "1");', '''    brosActionEnabled = actionOptIn && !std::strcmp(actionOptIn, "1");
    const char* jumpOptIn = std::getenv("BROS_EXPERIMENTAL_AUTO_JUMP");
    brosJumpEnabled = jumpOptIn && !std::strcmp(jumpOptIn, "1");
    brosJumpDetector.reset();''')
replace('    brosActionEnabled = false; brosHammerDetector.fired = false;', '''    brosActionEnabled = false; brosHammerDetector.fired = false;
    brosJumpEnabled = false;
    brosJumpDetector.reset();''')
replace('    bros_apply_action_command();', '    bros_apply_action_command();\n    bros_apply_jump_command();')
replace('    if (!azahar_retro_unserialize(data, size)) return false;', '''    if (!azahar_retro_unserialize(data, size)) return false;
    brosJumpDetector.reset();
    brosHammerDetector.fired = false;''')
path.write_text(source, encoding='utf-8')
