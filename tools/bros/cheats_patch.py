"""Add the native Azahar cheat list to the Bros. Made Mod menu."""
from pathlib import Path
import struct
import shutil
import sys

root = Path(sys.argv[1])
for directory in ("libretro/n3ds", "linux"):
    shutil.copyfile(Path(__file__).with_name("bros_cheat_group.h"), root / directory / "bros_cheat_group.h")

shutil.copyfile(Path(__file__).with_name("bros_code_patch.h"), root / "libretro/n3ds/bros_code_patch.h")

def editor(relative):
    path = root / relative
    source = path.read_text(encoding="utf-8")
    def replace(old, new):
        nonlocal source
        if source.count(old) != 1:
            raise RuntimeError(f"{relative}: expected one match: {old[:100]!r}, got {source.count(old)}")
        source = source.replace(old, new)
    def save():
        path.write_text(source, encoding="utf-8")
    return replace, save

replace, save = editor("libretro/n3ds/pk_n3ds_overlay.h")
replace("struct N3dsOverlayHost {", """struct N3dsCheatOption { std::string name; bool enabled = false; };
struct N3dsOverlayHost {""")
replace("    bool vulkan = false;", """    std::function<std::vector<N3dsCheatOption>()> listCheats;
    std::function<bool(size_t index, bool enabled)> setCheat;
    bool vulkan = false;""")
save()

replace, save = editor("libretro/n3ds/pk_n3ds_core.cpp")
replace('#include "core/core.h"', '#include "core/core.h"\n#include "core/cheats/cheats.h"\n#include "core/cheats/cheat_base.h"\n#include "bros_title.h"\n#include "bros_cheat_group.h"\n#include "bros_code_patch.h"\n#include <algorithm>')
replace("// The window, as the host tells it: pokedaisy_panel's WxH.", """bool brosCodePatchesActive = false;
struct BrosRuntimePatch {
    std::shared_ptr<Cheats::CheatBase> cheat;
    BrosCodePatch patch;
};
std::vector<BrosRuntimePatch> brosRuntimePatches;
size_t brosPatchCheatCount = 0;

void bros_refresh_code_patches() {
    brosRuntimePatches.clear();
    brosPatchCheatCount = 0;
    if (!brosCodePatchesActive) return;
    const auto cheats = azahar().CheatEngine().GetCheats();
    brosPatchCheatCount = cheats.size();
    for (const auto& cheat : cheats)
        for (const auto& patch : bros_code_patches(cheat->GetComments()))
            brosRuntimePatches.push_back({cheat, patch});
}

void bros_apply_code_patches() {
    if (!brosCodePatchesActive || !azahar().IsPoweredOn()) return;
    // The native cheat list can become available after retro_load_game returns.
    if (azahar().CheatEngine().GetCheats().size() != brosPatchCheatCount)
        bros_refresh_code_patches();
    if (brosRuntimePatches.empty()) return;
    const auto read = [](uint32_t address, uint32_t& word) {
        return memory(address, &word, nullptr, sizeof(word));
    };
    const auto write = [](uint32_t address, uint32_t word) {
        if (!memory(address, nullptr, &word, sizeof(word))) return false;
        azahar().InvalidateCacheRange(address, sizeof(word));
        return true;
    };
    // Restore disabled modifications first. Shared words used by the selected multiplier
    // must stay installed to avoid invalidating the same guest instruction each frame.
    for (const auto& entry : brosRuntimePatches) {
        if (entry.cheat->IsEnabled()) continue;
        const bool shared = std::any_of(brosRuntimePatches.begin(), brosRuntimePatches.end(),
                                       [&](const BrosRuntimePatch& other) {
            return other.cheat->IsEnabled() && other.patch.address == entry.patch.address &&
                   other.patch.replacement == entry.patch.replacement;
        });
        if (!shared) bros_sync_patch(entry.patch, false, read, write);
    }
    for (const auto& entry : brosRuntimePatches)
        if (entry.cheat->IsEnabled()) bros_sync_patch(entry.patch, true, read, write);
}

// The window, as the host tells it: pokedaisy_panel's WxH.""")
replace('    host.vulkan = vulkan;', '''    host.vulkan = vulkan;
    const BrosTitle brosGame = bros_title(info->path);
    const uint64_t titleId = brosGame == BrosTitle::DreamTeam ? 0x00040000000D5A00ULL :
        brosGame == BrosTitle::PaperJam ? 0x0004000000132700ULL :
        brosGame == BrosTitle::SuperstarSaga ? 0x00040000001B8F00ULL :
        brosGame == BrosTitle::BowsersInsideStory ? 0x00040000001D1500ULL : 0;
    brosCodePatchesActive = titleId != 0;
    bros_refresh_code_patches();
    if (titleId) {
        host.listCheats = [] {
            std::vector<N3dsCheatOption> options;
            for (const auto& cheat : azahar().CheatEngine().GetCheats())
                options.push_back({cheat->GetName(), cheat->IsEnabled()});
            return options;
        };
        host.setCheat = [titleId](size_t index, bool enabled) {
            auto& engine = azahar().CheatEngine();
            auto entries = engine.GetCheats();
            if (index >= entries.size()) return false;
            if (enabled && bros_exp_multiplier(entries[index]->GetName().c_str())) {
                for (size_t i = 0; i < entries.size(); ++i)
                    if (i != index && bros_exp_multiplier(entries[i]->GetName().c_str()))
                        entries[i]->SetEnabled(false);
            }
            entries[index]->SetEnabled(enabled);
            bros_apply_code_patches();
            engine.SaveCheatFile(titleId);
            std::fprintf(stderr, "[bros] cheat %zu %s = %s\\n", index,
                         entries[index]->GetName().c_str(), enabled ? "ON" : "OFF");
            bool active = false;
            for (const auto& entry : entries) active |= entry->IsEnabled();
            env_cb(PD_ENV_SET_CHEATS_ACTIVE, &active);
            return true;
        };
        bool active = false;
        for (const auto& entry : azahar().CheatEngine().GetCheats()) active |= entry->IsEnabled();
        env_cb(PD_ENV_SET_CHEATS_ACTIVE, &active);
        std::fprintf(stderr, "[bros] loaded %zu native cheats\\n",
                     azahar().CheatEngine().GetCheats().size());
    }''')
replace("    if (!azahar_retro_unserialize(data, size)) return false;", """    if (!azahar_retro_unserialize(data, size)) return false;
    bros_refresh_code_patches();""")
replace("    host.loadState = [](const std::vector<uint8_t>& in) { return azahar_retro_unserialize(in.data(), in.size()); };", """    host.loadState = [](const std::vector<uint8_t>& in) {
        const bool success = azahar_retro_unserialize(in.data(), in.size());
        if (success) bros_refresh_code_patches();
        return success;
    };""")
replace("RETRO_API void retro_unload_game(void)\n{", """RETRO_API void retro_unload_game(void)
{
    brosRuntimePatches.clear();
    brosPatchCheatCount = 0;
    brosCodePatchesActive = false;""")
replace("    azahar_retro_run();\n    n3ds_overlay_frame();", """    bros_apply_code_patches();
    azahar_retro_run();
    n3ds_overlay_frame();""")
save()

replace, save = editor("linux/libretro-ds/companion_ui.h")
replace("  bool hasHmFree=false,hasLevelCap=false,hasTradeEvo=false,hasCheats=false,", "  void (*brosCheatsFn)()=nullptr;\n  bool hasHmFree=false,hasLevelCap=false,hasTradeEvo=false,hasCheats=false,")
save()

replace, save = editor("linux/libretro-ds/companion_ui.cpp")
replace('    case Cheats:return hasCheats?(settings.cheats?"ON":"OFF"):"N/A";', '    case Cheats:return brosCheatsFn?"EDIT":hasCheats?(settings.cheats?"ON":"OFF"):"N/A";')
replace('if(group==GAMEPLAY || (group==COMPANION', 'if((group==GAMEPLAY && row!=Cheats) || (group==COMPANION')
replace('  if(setting==SpeedOptions){subPage=SubSpeed;subRow=0;return;}', '  if(setting==Cheats && brosCheatsFn){brosCheatsFn();return;}\n  if(setting==SpeedOptions){subPage=SubSpeed;subRow=0;return;}')
save()

replace, save = editor("libretro/n3ds/pk_n3ds_overlay.cpp")
replace('bool companionShown = false, quickShown = false, mapStarted = false;', '''bool companionShown = false, quickShown = false, mapStarted = false;
bool brosCheatsShown = false;
int brosCheatSelected = 0;
std::vector<N3dsCheatOption> brosCheats;
void bros_open_cheats() {
    if (!bros_active() || !host.listCheats) return;
    brosCheats = host.listCheats();
    brosCheatSelected = 0;
    companionShown = quickShown = false;
    brosCheatsShown = true;
}
void bros_toggle_cheat(int index) {
    if (index < 0 || index >= int(brosCheats.size())) {
        brosCheatsShown = false;
        return;
    }
    if (host.setCheat && host.setCheat(size_t(index), !brosCheats[size_t(index)].enabled))
        brosCheats = host.listCheats();
}''')
replace('    int op = 0;\n    const bool exists = hostState', '''    if (bros_active() && host.listCheats)
        items[n++] = {QUICK_PC, false, false, nullptr, 0, 0, "CHEATS"};
    int op = 0;
    const bool exists = hostState''')
replace('    case QUICK_HUD: toggle_touch(); break;', '''    case QUICK_HUD: toggle_touch(); break;
    case QUICK_PC: if (bros_active()) bros_open_cheats(); break;''')
replace('    if (companionShown || !(hud || battle || quickShown || told || shell.settings.showPerf)) return;', '    if (companionShown || !(hud || battle || quickShown || brosCheatsShown || told || shell.settings.showPerf)) return;')
replace('    int k = quickShown ? std::max(1, (h + 180) / 360)', '    int k = (quickShown || brosCheatsShown) ? std::max(1, (h + 180) / 360)')
replace('        if (quickShown) {\n            pd_game presentation {};', '''        if (brosCheatsShown) {
            std::vector<std::string> labels;
            for (const auto& cheat : brosCheats)
                labels.push_back(std::string(cheat.enabled ? "[ON] " : "[OFF] ") + cheat.name);
            labels.push_back(brosCheats.empty() ? "No cheats loaded - BACK" : "BACK");
            std::vector<const char*> rows;
            for (const auto& label : labels) rows.push_back(label.c_str());
            quick_list_draw(&c, "CHEATS  A: TOGGLE  B: BACK", rows.data(),
                            int(rows.size()), brosCheatSelected, shell.settings.hudLook);
        } else if (quickShown) {
            pd_game presentation {};''')
replace('    if (quickShown) {\n        if (press) {\n            const int tile = quick_hit(x, y);', '''    if (brosCheatsShown) {
        if (in.wheel) brosCheatSelected = std::clamp(brosCheatSelected + in.wheel, 0, int(brosCheats.size()));
        if (press) {
            const int row = quick_list_hit(x, y);
            if (row >= 0) { brosCheatSelected = row; bros_toggle_cheat(row); }
            else brosCheatsShown = false;
            compDimHeld = true;
        }
        return true;
    }
    if (quickShown) {
        if (press) {
            const int tile = quick_hit(x, y);''')
replace('    const unsigned all = 0xFFFF;\n    if (hit(RETRO_DEVICE_ID_JOYPAD_R3)', '''    const unsigned all = 0xFFFF;
    const unsigned cheatCombo = bit(RETRO_DEVICE_ID_JOYPAD_L2) | bit(RETRO_DEVICE_ID_JOYPAD_R2);
    if (bros_active() && host.listCheats && (keys & cheatCombo) == cheatCombo && (pressed & cheatCombo)) {
        if (brosCheatsShown) brosCheatsShown = false;
        else bros_open_cheats();
        holdFrames = 0;
        return all;
    }
    if (brosCheatsShown) {
        if (hit(RETRO_DEVICE_ID_JOYPAD_B) || hit(RETRO_DEVICE_ID_JOYPAD_L3)) brosCheatsShown = false;
        if (hit(RETRO_DEVICE_ID_JOYPAD_UP)) brosCheatSelected = std::max(0, brosCheatSelected - 1);
        if (hit(RETRO_DEVICE_ID_JOYPAD_DOWN)) brosCheatSelected = std::min(int(brosCheats.size()), brosCheatSelected + 1);
        if (hit(RETRO_DEVICE_ID_JOYPAD_A)) bros_toggle_cheat(brosCheatSelected);
        return all;
    }
    if (hit(RETRO_DEVICE_ID_JOYPAD_R3)''')
replace('    shell.set_game(known ? DsGame::N3ds : DsGame::Unsupported);', '''    shell.set_game(known ? DsGame::N3ds : DsGame::Unsupported);
    if (bros_active() && host.listCheats) {
        shell.hasCheats = true;
        shell.brosCheatsFn = bros_open_cheats;
    }''')
replace('    companionShown = quickShown = false;\n    floatingByHand = floatingAuto = false;', '''    companionShown = quickShown = false;
    brosCheatsShown = false;
    brosCheats.clear();
    brosCheatSelected = 0;
    floatingByHand = floatingAuto = false;''')
replace('    const bool menu = companionShown || quickShown || hudFocus >= 0;', '    const bool menu = companionShown || quickShown || brosCheatsShown || hudFocus >= 0;')
replace('    const bool sticks = !companionShown && !quickShown && hudFocus < 0', '    const bool sticks = !companionShown && !quickShown && !brosCheatsShown && hudFocus < 0')
replace('pointerWas || companionShown || quickShown);', 'pointerWas || companionShown || quickShown || brosCheatsShown);')
replace('    out.dim = companionShown ? 140 : quickShown ? 70 : 0;', '    out.dim = companionShown ? 140 : (quickShown || brosCheatsShown) ? 105 : 0;')
replace('        say(brosTouch.show_secondary() ? "Second screen shown" : "Second screen hidden");', '''        if (std::getenv("BROS_LAYOUT_DEBUG"))
            std::fprintf(stderr, "[bros] R2: secondary=%d mode=%s\\n", int(brosTouch.show_secondary()), bros_mode_name(brosTouch.mode));
        say(brosTouch.show_secondary() ? "Second screen shown" : "Second screen hidden");''')
replace('        say(bros_mode_name(brosTouch.mode));', '''        if (std::getenv("BROS_LAYOUT_DEBUG")) std::fprintf(stderr, "[bros] R3: %s\\n", bros_mode_name(brosTouch.mode));
        say(bros_mode_name(brosTouch.mode));''')
save()

replace, save = editor("linux/main.c")
replace('#define PD_CORE_EXT ".dll"\n#define PD_HOST_NAME "PokeDaisy"', '#define PD_CORE_EXT ".dll"\n#define PD_HOST_NAME "Bros. Made Mod"')
save()

rc = root / "windows/pokedaisy.rc"
if rc.exists():
    replace, save = editor("windows/pokedaisy.rc")
    for field in ("FileDescription", "InternalName", "ProductName"):
        replace(f'VALUE "{field}", "PokeDaisy"', f'VALUE "{field}", "Bros. Made Mod"')
    replace('VALUE "OriginalFilename", "PokeDaisy.exe"', 'VALUE "OriginalFilename", "Bros-Made-Mod.exe"')
    save()
    png = Path(__file__).with_name("bros-made-mod.png").read_bytes()
    icon = struct.pack("<HHH", 0, 1, 1) + struct.pack("<BBBBHHII", 0, 0, 0, 0, 1, 32, len(png), 22) + png
    rc.with_name("pokedaisy.ico").write_bytes(icon)

# The launcher's B > CHEATS also uses Azahar's actual title-ID file.
replace, save = editor("linux/library.c")
replace('#include "library.h"', '#include "library.h"\n#include "bros_cheat_group.h"')
replace('static int cheatCount, cheatCursor, cheatScroll;', 'static int cheatCount, cheatCursor, cheatScroll;\nstatic bool nativeCheats, nativeCheatsWritable;')
replace('static void cheats_load(int gi) {\n  cheatCount', '''static void native_cheats_load(int slot) {
  static const char *const ids[] = {"00040000000D5A00", "0004000000132700", "00040000001B8F00"};
  char dir[PATH_MAX + 32];
  snprintf(dir, sizeof dir, "%s/Azahar", savesDir);
  pd_mkdir(dir);
  snprintf(dir, sizeof dir, "%s/Azahar/cheats", savesDir);
  pd_mkdir(dir);
  snprintf(cheatPath, sizeof cheatPath, "%s/%s.txt", dir, ids[slot]);
  FILE *file = fopen(cheatPath, "rb");
  if (!file) return;
  char line[2100];
  struct cheat_entry *entry = NULL;
  while (fgets(line, sizeof line, file)) {
    size_t n = strlen(line);
    if (n && line[n-1] != '\\n' && !feof(file)) nativeCheatsWritable = false;
    while (n && (line[n-1] == '\\r' || line[n-1] == '\\n')) line[--n] = 0;
    if (n >= 2 && line[0] == '[' && line[n-1] == ']') {
      if (cheatCount >= CHEAT_MAX || n - 2 >= CHEAT_NAME) {
        nativeCheatsWritable = false;
        entry = NULL;
        continue;
      }
      entry = &cheats[cheatCount++];
      memset(entry, 0, sizeof *entry);
      line[n-1] = 0;
      snprintf(entry->name, sizeof entry->name, "%s", line+1);
    } else if (entry && !strcmp(line, "*citra_enabled")) {
      entry->on = true;
    } else if (entry && n) {
      size_t used = strlen(entry->code);
      if (used + n + 2 >= sizeof entry->code) {
        nativeCheatsWritable = false;
        continue;
      }
      if (used) entry->code[used++] = '\\n';
      memcpy(entry->code + used, line, n + 1);
    } else if (n) {
      nativeCheatsWritable = false;
    }
  }
  if (ferror(file)) nativeCheatsWritable = false;
  fclose(file);
}

static void cheats_load(int gi) {
  cheatCount''')
replace('  cheatPath[0] = 0;\n  char dir[PATH_MAX + 32];', '''  cheatPath[0] = 0;
  nativeCheats = games[gi].brosSlot >= 0;
  nativeCheatsWritable = true;
  if (nativeCheats) {
    native_cheats_load(games[gi].brosSlot);
    return;
  }
  char dir[PATH_MAX + 32];''')
replace('  if (!cheatPath[0])\n    return false;\n  char temp[PATH_MAX + 8];', '''  if (!cheatPath[0] || (nativeCheats && !nativeCheatsWritable))
    return false;
  char temp[PATH_MAX + 8];''')
replace('    if (!e->on)\n      ok = fprintf(f, "!disabled\\n") > 0 && ok;', '''    if (nativeCheats) {
      if (strpbrk(e->name, "[]\\r\\n")) { ok = false; break; }
      ok = fprintf(f, "[%s]\\n%s%s\\n\\n", e->name[0] ? e->name : "CHEAT",
                   e->on ? "*citra_enabled\\n" : "", e->code) > 0 && ok;
      continue;
    }
    if (!e->on)
      ok = fprintf(f, "!disabled\\n") > 0 && ok;''')
replace('static void cheats_open(int gi) {', '''static bool cheats_any_on(void) {
  for (int i = 0; i < cheatCount; ++i)
    if (cheats[i].on) return true;
  return false;
}

static void cheats_flip(void) {
  if (cheatCursor < 0) {
    if (nativeCheats) {
      for (int i = 0; i < cheatCount; ++i) cheats[i].on = false;
      if (!cheats_save()) say("Couldn't write the cheat file");
    } else {
      settings.cheats = !settings.cheats;
      look_save();
    }
  } else if (cheatCursor < cheatCount) {
    bool enable = !cheats[cheatCursor].on;
    if (nativeCheats && enable && bros_exp_multiplier(cheats[cheatCursor].name)) {
      for (int i = 0; i < cheatCount; ++i)
        if (i != cheatCursor && bros_exp_multiplier(cheats[i].name)) cheats[i].on = false;
    }
    cheats[cheatCursor].on = enable;
    if (!cheats_save()) say("Couldn't write the cheat file");
  }
}

static void cheats_open(int gi) {''')
replace('      if (cheatCursor > 0)\n        cheatCursor--;','      if (cheatCursor >= 0)\n        cheatCursor--;')
replace('''    if (down & LIB_A && cheatCursor < cheatCount) {
      cheats[cheatCursor].on = !cheats[cheatCursor].on;
      if (!cheats_save())
        say("Couldn't write the cheat file");
    }''', '''    if (down & LIB_A)
      cheats_flip();''')
replace('const char *label = n == 0 ? "ALL CHEATS" :', 'const char *label = n == 0 ? (nativeCheats ? "DISABLE ALL CHEATS" : "ALL CHEATS") :')
replace('bool on = n == 0 ? settings.cheats : cheats[n - 1].on;', 'bool on = n == 0 ? (nativeCheats ? cheats_any_on() : settings.cheats) : cheats[n - 1].on;')
replace('''        if (cheatCursor < 0)
          settings.cheats = !settings.cheats, look_save();
        else {
          cheats[cheatCursor].on = !cheats[cheatCursor].on;
          if (!cheats_save())
            say("Couldn't write the cheat file");
        }''', '''        cheats_flip();''')
save()
