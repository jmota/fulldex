"""Make the native follower menu accessible by chord and from Gameplay settings."""
from pathlib import Path
import sys

root = Path(sys.argv[1])

def edit(relative, changes):
    path = root / relative
    source = path.read_text(encoding='utf-8')
    for old, new in changes:
        if source.count(old) != 1:
            raise RuntimeError(f'Unexpected source in {relative}: {old!r}')
        source = source.replace(old, new)
    path.write_text(source, encoding='utf-8')

edit('linux/main.c', [
    ('    const bool menuChordDown = (held & menuChord) == menuChord;', '''    const bool rawMenuChordDown = (held & menuChord) == menuChord;
    // The follower plugin needs the real 3DS Start + Select combination, including both held bits.
    const bool followerChordDown = rawMenuChordDown && coreIsN3ds && !comboMenu &&
                                   getenv("PIX_FOLLOWER_PLUGIN") && !menuOpen && !quickOpen;
    const bool menuChordDown = rawMenuChordDown && !followerChordDown;'''),
    ('    if (!menuOpen && !quickFrame && !menuKey && !menuChordDown) {',
     '    if (!menuOpen && !quickFrame && !menuKey && !menuChordDown && !followerChordDown) {'),
    ('    hotkeyMask |= latched | menuConsumed;', '''    hotkeyMask |= latched | menuConsumed;
    if (followerChordDown) {
      menuConsumed &= ~menuChord;
      latched &= ~menuChord;
      hotkeyMask &= ~menuChord;
      modifierPending = modifierUsed = false;
      pulseLeft = 0;
      if (pressed & menuChord) fprintf(stderr, "[pix] Follower menu chord forwarded\\n");
    }'''),
])
edit('linux/libretro-ds/companion_ui.h', [
    ('    DsSmooth, BattleZoom,\n    Rows };', '    DsSmooth, BattleZoom, FollowerSettings,\n    Rows };'),
    ('  bool hasAppPrefs=false,hasLinks=false;', '  bool hasAppPrefs=false,hasLinks=false;\n  bool hasFollowerSettings=false, followerSettingsRequested=false;'),
])
edit('linux/libretro-ds/companion_ui.cpp', [
    ('  Companion::CpuBoost,\n  Companion::Layout', '  Companion::CpuBoost,Companion::FollowerSettings,\n  Companion::Layout'),
    ('     row==DsCompanionUi::GameClock||row==DsCompanionUi::Season||', '     row==DsCompanionUi::GameClock||row==DsCompanionUi::Season||row==DsCompanionUi::FollowerSettings||'),
    ('  "DS 60 FPS","BATTLE ZOOM"', '  "DS 60 FPS","BATTLE ZOOM","FOLLOWER SETTINGS"'),
    ('    case AutoRun:return game==DsGame::Unsupported?\"N/A\":autoRun?\"ON\":\"OFF\";', '    case AutoRun:return hasFollowerSettings?\"OFF (FOLLOWER)\":game==DsGame::Unsupported?\"N/A\":autoRun?\"ON\":\"OFF\";'),
    ('    case SpeedOptions:case DisplayOptions:case Tweaks:return "EDIT";', '    case FollowerSettings:return hasFollowerSettings?"OPEN":"N/A";\n    case SpeedOptions:case DisplayOptions:case Tweaks:return "EDIT";'),
    ('    if(row==Aspect && !hasExpand)continue;', '    if(row==FollowerSettings && !hasFollowerSettings)continue;\n    if(row==Aspect && !hasExpand)continue;'),
    ('    if(filtering && !row_key(row))continue;', '    if(filtering && !row_key(row) && row!=FollowerSettings)continue;'),
    ('  if(setting==SettingsFor){ // who a change is for: flips in place, the list follows', '''  if(setting==FollowerSettings){
    if(hasFollowerSettings)followerSettingsRequested=true;
    return;
  }
  if(setting==SettingsFor){ // who a change is for: flips in place, the list follows'''),
])
edit('libretro/n3ds/pk_n3ds_overlay.h', [
    ('    bool vulkan = false;', '    bool vulkan = false;\n    bool followerEnabled = false;'),
])
edit('libretro/n3ds/pk_n3ds_core.cpp', [
    ('    host.vulkan = vulkan;', '    host.vulkan = vulkan;\n    host.followerEnabled = Settings::values.plugin_loader_enabled.GetValue();'),
])
edit('libretro/n3ds/pk_n3ds_overlay.cpp', [
    ('    if (shell.autoRun && field && sticks &&', '    if (shell.autoRun && !host.followerEnabled && field && sticks &&'),
    ('int64_t pixZUntil = 0;', 'int64_t pixZUntil = 0;\nint pixFollowerMenuFrames = 0;'),
    ('    shell.set_game(known ? DsGame::N3ds : DsGame::Unsupported);', '''    shell.hasFollowerSettings = known && host.followerEnabled;
    shell.followerSettingsRequested = false;
    pixFollowerMenuFrames = 0;
    shell.set_game(known ? DsGame::N3ds : DsGame::Unsupported);'''),
    ('    if (shell.hunt_available()) shell.hunt_save();', '    pixFollowerMenuFrames = 0;\n    shell.followerSettingsRequested = false;\n    if (shell.hunt_available()) shell.hunt_save();'),
    ('    out.keys = in.keys & ~keysTaken;', '''    out.keys = in.keys & ~keysTaken;
    if (shell.followerSettingsRequested) {
        shell.followerSettingsRequested = false;
        companionShown = quickShown = false;
        hudFocus = -1;
        holdFrames = 0;
        pixFollowerMenuFrames = 9;
        std::fprintf(stderr, "[pix] Follower settings requested from Gameplay\\n");
    }
    // Release the selection key for a frame, then hold the native plugin's shortcut.
    if (pixFollowerMenuFrames > 0) {
        out.keys = pixFollowerMenuFrames == 9 ? 0 :
            bit(RETRO_DEVICE_ID_JOYPAD_START) | bit(RETRO_DEVICE_ID_JOYPAD_SELECT);
        --pixFollowerMenuFrames;
        return out;
    }'''),
])
