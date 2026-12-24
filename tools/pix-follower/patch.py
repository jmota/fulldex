"""Enable the bundled third-party follower plugin only for an opted-in Ultra Sun launch."""
from pathlib import Path
import shutil
import sys

root = Path(sys.argv[1])
path = root / 'libretro/n3ds/pk_n3ds_core.cpp'
source = path.read_text(encoding='utf-8')

def replace(old, new):
    global source
    if source.count(old) != 1:
        raise RuntimeError(f'Unexpected core source: {old!r}')
    source = source.replace(old, new)

replace('#include "core/core.h"', '''#include "core/core.h"
#include "common/settings.h"
#include "../../linux/n3ds/cart.h"
#include "pix_follower_loader.h"
#include <cstdlib>
#include <cstdio>''')
replace('    if (!azahar_retro_load_game(info)) return false;', '''    Settings::values.plugin_loader_enabled.SetValue(false);
    const char* follower = std::getenv("PIX_FOLLOWER_PLUGIN");
    if (follower && *follower && info && info->path) {
        N3dsRomFs game;
        if (game.open(info->path) && n3ds_title(game.title) == N3dsTitle::UltraSun) {
            const char* save = nullptr;
            std::string error;
            if (env_cb(RETRO_ENVIRONMENT_GET_SAVE_DIRECTORY, &save) && save && *save &&
                PixFollower::prepare(save, follower, error)) {
                Settings::values.plugin_loader_enabled.SetValue(true);
                std::fprintf(stderr, "[pix] Ultra Sun follower plugin enabled; Start + Select opens its settings\\n");
            } else {
                std::fprintf(stderr, "[pix] Follower unavailable: %s\\n", error.empty() ? "No save directory" : error.c_str());
            }
        }
    }
    if (!azahar_retro_load_game(info)) return false;''')
path.write_text(source, encoding='utf-8')
shutil.copyfile(Path(__file__).with_name('follower_loader.h'), path.with_name('pix_follower_loader.h'))
