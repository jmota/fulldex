"""Install an opt-in, once-per-victory EXP multiplier for European Partners in Time."""
from pathlib import Path
import sys

path = Path(sys.argv[1]) / 'windows/ds-core/pd_ds_overlay.cpp'
source = path.read_text(encoding='utf-8')

def replace(old, new):
    global source
    if source.count(old) != 1:
        raise RuntimeError(f'Expected one match for {old!r}')
    source = source.replace(old, new)

replace('bool cheatsIn = false;', '''bool cheatsIn = false;
bool brosPartners = false;
unsigned brosExpMultiplier = 1;
bool brosRewardArmed = false;
bool brosRewardApplied = false;''')
replace('void cheats_load(const char* saveDir, uint32_t romCrc)\n{', '''void cheats_load(const char* saveDir, uint32_t romCrc)
{
    brosPartners = romCrc == 0x3184FBC4;
    brosExpMultiplier = 1;
    brosRewardArmed = brosRewardApplied = false;''')
replace('            enabled = !nextDisabled;\n            nextDisabled = false;\n        } else if', '''            enabled = !nextDisabled;
            nextDisabled = false;
            if (brosPartners && enabled) {
                for (const unsigned multiplier : {20u, 40u, 60u, 80u}) {
                    if (line == "# EXP multiplier " + std::to_string(multiplier) + "x")
                        brosExpMultiplier = multiplier;
                }
            }
        } else if''')
replace('void overlay_hunt_loaded() { shell.hunt_state_loaded(); }', '''void overlay_hunt_loaded() {
    shell.hunt_state_loaded();
    brosRewardArmed = brosRewardApplied = false;
}''')
replace('void overlay_tick(int fieldBits)\n{', '''void bros_partners_exp_tick() {
    if (!brosPartners || !shell.settings.cheats || brosExpMultiplier == 1) {
        brosRewardArmed = brosRewardApplied = false;
        return;
    }
    // The four battle actors point to their persistent party records only during the battle.
    bool battle = read_word(0x020CD0B0) == 2;
    for (unsigned i = 0; i < 4; ++i)
        battle = battle && read_word(0x020D1E6C + i * 0x94) == 0x0233C414 + i * 0x24;
    if (!battle) {
        brosRewardArmed = brosRewardApplied = false;
        return;
    }
    const unsigned reward = read_word(0x020CD0DC) >> 16;
    if (reward == 0) {
        if (!brosRewardApplied) brosRewardArmed = true;
        return;
    }
    if (!brosRewardArmed || brosRewardApplied) return;
    const unsigned expanded = std::min(reward * brosExpMultiplier, 65535u);
    const uint8_t bytes[] = {uint8_t(expanded), uint8_t(expanded >> 8)};
    if (pk_ndsm_write(0x020CD0DE, bytes, 2)) {
        brosRewardApplied = true;
        std::fprintf(stderr, "[bros] Partners in Time EXP %u x %u = %u\\n", reward, brosExpMultiplier, expanded);
    }
}

void overlay_tick(int fieldBits)
{
    bros_partners_exp_tick();''')
path.write_text(source, encoding='utf-8')
