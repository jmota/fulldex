"""Expose Partners in Time's stock cheats and corner second screen in its DS core."""
from pathlib import Path
import sys

root = Path(sys.argv[1])

def editor(relative):
    path = root / relative
    source = path.read_text(encoding='utf-8')
    def replace(old, new):
        nonlocal source
        if source.count(old) != 1:
            raise RuntimeError(f'{relative}: expected one match for {old!r}')
        source = source.replace(old, new)
    def save():
        path.write_text(source, encoding='utf-8')
    return replace, save

replace, save = editor('windows/ds-core/pd_ds_overlay.cpp')
replace('#include <random>', '#include <random>\n#include <fstream>\n#include <sstream>\n#include "../../linux/pd_fs.h"')
replace('bool brosRewardApplied = false;', '''bool brosRewardApplied = false;
bool brosCheatMenu = false;
int brosCheatRow = 0;
std::string brosCheatPath;
struct BrosDsCheat { std::string name; bool enabled; std::string body; };
std::vector<BrosDsCheat> brosDsCheats;''')
replace('    brosPartners = romCrc == 0x3184FBC4;', '''    brosPartners = romCrc == 0x3184FBC4;
    brosCheatPath = brosPartners && saveDir ? std::string(saveDir) + "/pokedaisy/cheats/3184fbc4.cheats" : "";''')
replace('void cheats_apply()\n{', '''void cheats_apply()
{''')
replace('// SHINY ODDS (ShinyOdds.DsRoller', '''void bros_read_cheats() {
    brosDsCheats.clear();
    std::ifstream file(brosCheatPath);
    std::string line;
    bool disabled = false;
    while (std::getline(file, line)) {
        if (!line.empty() && line.back() == '\\r') line.pop_back();
        if (line == "!disabled") { disabled = true; continue; }
        if (line.rfind("# ", 0) == 0) {
            brosDsCheats.push_back({line.substr(2), !disabled, ""});
            disabled = false;
        } else if (!line.empty() && !brosDsCheats.empty()) {
            brosDsCheats.back().body += line + "\\n";
        }
    }
}
void bros_open_ds_cheats() {
    if (!brosPartners) return;
    bros_read_cheats();
    brosCheatRow = 0;
    companionShown = false;
    quickShown = brosCheatMenu = true;
}
void bros_toggle_ds_cheat(int row) {
    if (row < 0 || row >= int(brosDsCheats.size())) {
        quickShown = brosCheatMenu = false;
        return;
    }
    const bool enabled = !brosDsCheats[row].enabled;
    brosDsCheats[row].enabled = enabled;
    if (enabled && brosDsCheats[row].name.rfind("EXP multiplier ", 0) == 0) {
        for (int i = 0; i < int(brosDsCheats.size()); ++i)
            if (i != row && brosDsCheats[i].name.rfind("EXP multiplier ", 0) == 0)
                brosDsCheats[i].enabled = false;
    }
    std::string text;
    for (const auto& cheat : brosDsCheats) {
        if (!cheat.enabled) text += "!disabled\\n";
        text += "# " + cheat.name + "\\n" + cheat.body + "\\n";
    }
    const auto temp = brosCheatPath + ".tmp";
    std::ofstream file(temp, std::ios::binary | std::ios::trunc);
    file << text;
    file.close();
    if (!file || pd_rename(temp.c_str(), brosCheatPath.c_str()) != 0) {
        std::remove(temp.c_str());
        bros_read_cheats();
        return;
    }
    brosExpMultiplier = 1;
    shell.hasCheats = cheats_parse(text);
    shell.settings.cheats = true;
    shell.save();
    cheats_apply();
    std::fprintf(stderr, "[bros] DS cheat %s = %s\\\\n", brosDsCheats[row].name.c_str(), enabled ? "ON" : "OFF");
}

// SHINY ODDS (ShinyOdds.DsRoller''')
replace('    shell.init(saveDir ? saveDir : "", 0, true);', '''    shell.init(saveDir ? saveDir : "", 0, true);
    if (brosPartners) { shell.hasCheats = true; shell.brosCheatsFn = bros_open_ds_cheats; }''')
replace('    companionShown = quickShown = false;\n', '    companionShown = quickShown = false;\n    brosCheatMenu = false;\n')
replace('    if (repelPicker) {\n        const char* labels[3]', '''    if (brosCheatMenu) {
        std::vector<std::string> labels;
        for (const auto& cheat : brosDsCheats) labels.push_back(std::string(cheat.enabled ? "[ON] " : "[OFF] ") + cheat.name);
        labels.push_back("BACK");
        std::vector<const char*> rows;
        for (const auto& label : labels) rows.push_back(label.c_str());
        quick_list_draw(&c, "CHEATS  A: TOGGLE  B: BACK", rows.data(), int(rows.size()), brosCheatRow, shell.settings.hudLook);
        drawn = true;
    } else if (repelPicker) {
        const char* labels[3]''')
replace('        if (press) {\n            if (repelPicker) {', '''        if (press) {
            if (brosCheatMenu) {
                const int row = quick_list_hit(x, y);
                if (row >= 0) { brosCheatRow = row; bros_toggle_ds_cheat(row); }
                else quickShown = brosCheatMenu = false;
            } else if (repelPicker) {''')
replace('unsigned overlay_keys(unsigned pressed, unsigned heldKeys)\n{', '''unsigned overlay_keys(unsigned pressed, unsigned heldKeys)
{
    const unsigned combo = (1u << RETRO_DEVICE_ID_JOYPAD_L2) | (1u << RETRO_DEVICE_ID_JOYPAD_R2);
    if (brosPartners && (heldKeys & combo) == combo && (pressed & combo)) {
        if (brosCheatMenu) quickShown = brosCheatMenu = false;
        else bros_open_ds_cheats();
        holdFrames = 0;
        return kAll;
    }
    if (brosCheatMenu) {
        if (hit(pressed, RETRO_DEVICE_ID_JOYPAD_B) || hit(pressed, RETRO_DEVICE_ID_JOYPAD_L3)) quickShown = brosCheatMenu = false;
        if (hit(pressed, RETRO_DEVICE_ID_JOYPAD_UP)) brosCheatRow = std::max(0, brosCheatRow - 1);
        if (hit(pressed, RETRO_DEVICE_ID_JOYPAD_DOWN)) brosCheatRow = std::min(int(brosDsCheats.size()), brosCheatRow + 1);
        if (hit(pressed, RETRO_DEVICE_ID_JOYPAD_A)) bros_toggle_ds_cheat(brosCheatRow);
        return kAll;
    }''')
replace('bool overlay_menu_open() { return companionShown || quickShown; }', 'bool overlay_menu_open() { return companionShown || quickShown; }\nbool overlay_bros_partners() { return brosPartners; }')
save()

replace, save = editor('windows/ds-core/pd_ds_overlay.h')
replace('bool overlay_menu_open();', 'bool overlay_menu_open();\nbool overlay_bros_partners();')
save()

replace, save = editor('windows/ds-core/pd_ds_core.cpp')
replace('bool touchFloat = false;', 'bool touchFloat = false;\nbool brosSecondHidden = false;')
replace('    update_held(choice == DS_ONE && !touchView && !dualOn);', '''    if (overlay_bros_partners() && (choice == DS_ONE || choice == DS_PIP) && !dualOn) {
        DsArrangement a = {{0, 0, 512, 384}, {}, false, false, false};
        if (!brosSecondHidden) a.touch = {376, 280, 128, 96};
        if (overlay_swap_screens() && brosSecondHidden) { a.touch = a.top; a.top = {}; }
        arrange(a);
        DsRect& inset = overlay_swap_screens() ? arrangement.top : arrangement.touch;
        if (!brosSecondHidden) { inset.x = layout.w - inset.w - 8; inset.y = layout.h - inset.h - 8; }
        return;
    }
    update_held(choice == DS_ONE && !touchView && !dualOn);''')
replace('            if ((choice == DS_ONE || choice == DS_PIP) && !overlay_touch_stretch() && !touchView) touchFloat = !touchFloat;', '''            if (overlay_bros_partners() && (choice == DS_ONE || choice == DS_PIP)) brosSecondHidden = !brosSecondHidden;
            else if ((choice == DS_ONE || choice == DS_PIP) && !overlay_touch_stretch() && !touchView) touchFloat = !touchFloat;''')
replace('    touchView = false;\n', '    touchView = false;\n    brosSecondHidden = false;\n')
save()

# Full four-game builds already apply the companion callback patch; DS-only builds need the same three edits.
header = root / 'linux/libretro-ds/companion_ui.h'
if 'brosCheatsFn' not in header.read_text(encoding='utf-8'):
    replace, save = editor('linux/libretro-ds/companion_ui.h')
    replace('  bool hasHmFree=false,hasLevelCap=false,hasTradeEvo=false,hasCheats=false,', '  void (*brosCheatsFn)()=nullptr;\n  bool hasHmFree=false,hasLevelCap=false,hasTradeEvo=false,hasCheats=false,')
    save()
    replace, save = editor('linux/libretro-ds/companion_ui.cpp')
    replace('    case Cheats:return hasCheats?(settings.cheats?"ON":"OFF"):"N/A";', '    case Cheats:return brosCheatsFn?"EDIT":hasCheats?(settings.cheats?"ON":"OFF"):"N/A";')
    replace('  if(setting==SpeedOptions){subPage=SubSpeed;subRow=0;return;}', '  if(setting==Cheats && brosCheatsFn){brosCheatsFn();return;}\n  if(setting==SpeedOptions){subPage=SubSpeed;subRow=0;return;}')
    save()
