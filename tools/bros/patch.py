"""Apply menu-driven Bros. Made Mod layouts to the pinned 1.7.2 sources."""
from pathlib import Path
import shutil
import sys

root = Path(sys.argv[1])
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

replace, save = editor("libretro/n3ds/pk_n3ds_overlay.cpp")
replace('#include "pk_n3ds_overlay.h"', '#include "pk_n3ds_overlay.h"\n#include "bros_layout.h"')
replace('bool known = false; // a game the companion reads', '''bool known = false; // a game the companion reads
BrosTitle bros = BrosTitle::None;
BrosTouchState brosTouch;
bool bros_active() { return bros != BrosTitle::None; }
static_assert(DS_ONE == int(BrosMode::One) && DS_TOP == int(BrosMode::Top) &&
              DS_BOTTOM == int(BrosMode::Bottom) && DS_SIDE == int(BrosMode::Side) &&
              DS_STACKED == int(BrosMode::Stacked) && DS_LARGE_SMALL == int(BrosMode::LargeSmall) &&
              DS_PIP == int(BrosMode::Pip) && DS_LAYOUTS == BrosModeCount);
void bros_sync_layout() {
    brosTouch.sync(bros_mode(shell.layout, shell.settings.singleScreen), shell.settings.swapScreens, shell.displayRevision);
}''')
replace('int canvas_h() { return shell.settings.statusBar && !companionShown ? windowH - pd_status_bar_height(windowH) : windowH; }',
        'int canvas_h() { return !bros_active() && shell.settings.statusBar && !companionShown ? windowH - pd_status_bar_height(windowH) : windowH; }')
replace('    if (w <= 0 || h <= 0) return p;\n    int mode', '''    if (w <= 0 || h <= 0) return p;
    if (bros_active()) {
        bros_sync_layout();
        const auto arranged = bros_arrange(w, h, bros, brosTouch);
        p.top = {arranged.top.x, arranged.top.y, arranged.top.w, arranged.top.h};
        p.touch = {arranged.touch.x, arranged.touch.y, arranged.touch.w, arranged.touch.h};
        return p;
    }
    int mode''')
replace('bool one_screen() { return (shell.settings.singleScreen || shell.layout == DS_ONE) && known; }',
        'bool one_screen() { return (shell.settings.singleScreen || shell.layout == DS_ONE) && (known || bros_active()); }')
replace('    if (one_screen()) items[n++] = {QUICK_HUD, false, floatingByHand || floatingAuto, nullptr, 0, 0, "TOUCH"};', '''    if (one_screen() || bros_active())
        items[n++] = {QUICK_HUD, false, bros_active() ? brosTouch.show_secondary() : floatingByHand || floatingAuto, nullptr, 0, 0, "TOUCH"};''')
replace('    if (!one_screen()) return;\n    const bool up', '''    if (bros_active()) {
        bros_sync_layout();
        brosTouch.toggle();
        say(brosTouch.show_secondary() ? "Second screen shown" : "Second screen hidden");
        return;
    }
    if (!one_screen()) return;
    const bool up''')
replace('    if (hit(RETRO_DEVICE_ID_JOYPAD_R3)) { zoom_next(); return bit(RETRO_DEVICE_ID_JOYPAD_R3); }', '''    if (hit(RETRO_DEVICE_ID_JOYPAD_R3) && bros_active() && !companionShown && !quickShown) {
        const auto mode = bros_mode(shell.layout, shell.settings.singleScreen);
        shell.layout = (int(mode) + 1) % BrosModeCount;
        shell.settings.singleScreen = shell.layout == DS_ONE;
        ++shell.displayRevision;
        bros_sync_layout();
        shell.save();
        say(bros_mode_name(brosTouch.mode));
        return bit(RETRO_DEVICE_ID_JOYPAD_R3);
    }
    if (hit(RETRO_DEVICE_ID_JOYPAD_R3) && !bros_active()) { zoom_next(); return bit(RETRO_DEVICE_ID_JOYPAD_R3); }''')
replace('    unsigned taken = bit(unsigned(companionKey));\n    if (screenKey >= 0)', '''    unsigned taken = bit(unsigned(companionKey));
    if (bros_active() && screenKey != RETRO_DEVICE_ID_JOYPAD_R2) {
        taken |= bit(RETRO_DEVICE_ID_JOYPAD_R2);
        if (hit(RETRO_DEVICE_ID_JOYPAD_R2)) toggle_touch();
    }
    if (screenKey >= 0)''')
replace('    known = cartPath && cart->open(cartPath);', '''    bros = bros_title(cartPath);
    brosTouch = {};
    known = !bros_active() && cartPath && cart->open(cartPath);
    if (bros_active()) {
        shell.gameId = std::string("bros-") + std::to_string(int(bros));
        std::fprintf(stderr, "[bros] %s: detected; menu-driven layouts v3\\n", bros_name(bros));
    }''')
replace('    shell.hasExpand = true;', '    shell.hasExpand = !bros_active();')
replace('    shell.hasOneTap = true; // the BATTLE tab picks through the touch screen (N3dsBattle)', '    shell.hasOneTap = !bros_active();')
replace('    shell.init(saveDir ? saveDir : "", 0, true);', '''    shell.init(saveDir ? saveDir : "", 0, true);
    if (bros_active()) {
        if (shell.companionButton == 1) shell.companionButton = 0;
        if (shell.screen_id() < 0 || shell.screen_id() == int(shell.companion_id())) shell.screenButton = 1;
        bros_sync_layout();
    }''')
replace('    known = false;\n    hudHits.n', '    known = false;\n    bros = BrosTitle::None;\n    brosTouch = {};\n    hudHits.n')
replace('    placed = places();\n    // What\'s drawn', '''    if (bros_active()) {
        bros_sync_layout();
        int content = -1;
        if (env(PD_ENV_BROS_TOUCH_CONTENT, &content) && content >= 0)
            brosTouch.observe(content != 0, pointerWas || companionShown || quickShown);
    }
    placed = places();
    // What's drawn''')
replace('    bar.enabled = shell.settings.statusBar;', '    if (bros_active()) bar.title = bros_name(bros);\n    bar.enabled = !bros_active() && shell.settings.statusBar;')
replace('    out.backdrop = shell.settings.sideBars == 0;', '    out.backdrop = !bros_active() && shell.settings.sideBars == 0;')
replace('void n3ds_overlay_loaded()\n{\n    if (!known) return;', '''void n3ds_overlay_loaded()
{
    if (bros_active()) {
        brosTouch = {};
        return;
    }
    if (!known) return;''')
save()

replace, save = editor("linux/libretro-ds/companion_ui.cpp")
replace('  for3ds=game==DsGame::N3ds;ffSteady=hasFfSteady;', '  for3ds=game==DsGame::N3ds || gameId.rfind("bros-",0)==0;ffSteady=hasFfSteady;')
replace('    default:presentation.title=nullptr;break;\n  }\n  frame.availableTabs=tabs_of(game);', '''    default:presentation.title=nullptr;break;
  }
  if(gameId=="bros-1")presentation.title="Mario & Luigi: Dream Team";
  if(gameId=="bros-2")presentation.title="Mario & Luigi: Paper Jam";
  if(gameId=="bros-3")presentation.title="Mario & Luigi: Superstar Saga";
  frame.availableTabs=tabs_of(game);''')
replace('    case GameHost:return "PokeDaisy core";', '    case GameHost:return gameId.rfind("bros-",0)==0?"Bros. Made Mod (Azahar)":"PokeDaisy core";')
replace('  return for3ds && row==DsCompanionUi::DsResolution?"3DS RESOLUTION":ffSteady && row==DsCompanionUi::FfAudio?"FF MUSIC":labels[row];', '''  if(for3ds && row==DsCompanionUi::Layout)return "SCREEN LAYOUT";
  return for3ds && row==DsCompanionUi::DsResolution?"3DS RESOLUTION":ffSteady && row==DsCompanionUi::FfAudio?"FF MUSIC":labels[row];''')
replace('  if(row==SingleScreen)return (second.has?second.single:settings.singleScreen)?1:0;', '  if(row==SingleScreen)return ((gameId.rfind("bros-",0)==0 && layout==DS_ONE) || (second.has?second.single:settings.singleScreen))?1:0;')
replace('  for(const Row row:defaultOrder){\n    if(row==Aspect', '''  for(const Row row:defaultOrder){
    if(gameId.rfind("bros-",0)==0){
      const int group=group_of(row);
      if(group==GAMEPLAY || (group==COMPANION && row!=AchievementPopups && row!=ProgressPopups && row!=ClickSound))continue;
      if(group==SCREENS && row!=Layout && row!=SingleScreen && row!=SwapScreens &&
         row!=DisplayOptions && row!=DsResolution)continue;
      if(row==GamePlace || row==GameMoney || row==Rewind || row==Discord || row==Help ||
         row==SendBugReport || row==PenSpeed)continue;
    }
    if(row==Aspect''')
replace('  else if(row==Layout){layout=v;++displayRevision;}', '''  else if(row==Layout){
    layout=v;
    if(gameId.rfind("bros-",0)==0)settings.singleScreen=v==DS_ONE;
    ++displayRevision;
  }''')
replace('  else if(row==SingleScreen){if(second.has)second.wantSingle=v!=0;else settings.singleScreen=v!=0;++displayRevision;}', '''  else if(row==SingleScreen){
    if(second.has)second.wantSingle=v!=0;
    else {
      settings.singleScreen=v!=0;
      if(gameId.rfind("bros-",0)==0){
        if(v)layout=DS_ONE;
        else if(layout==DS_ONE)layout=DS_LARGE_SMALL;
      }
    }
    ++displayRevision;
  }''')
save()

replace, save = editor("linux/pd_env.h")
replace("#define PD_ENV_SET_SCREENS 0x2001E", "#define PD_ENV_SET_SCREENS 0x2001E\n#define PD_ENV_BROS_TOUCH_CONTENT 0x2F002")
save()

replace, save = editor("linux/main.c")
replace('#include "pd_env.h"', '#include "pd_env.h"\n#include "bros_touch_content.h"')
replace('  case PD_ENV_SET_SCREENS: {', '''  case PD_ENV_BROS_TOUCH_CONTENT:
    if (!data || !coreIsN3ds || !frameCopy || frameCopyW != frameW || frameCopyH != frameH)
      return false;
    *(int *)data = bros_touch_content(frameCopy, frameCopyW, frameCopyH);
    return true;
  case PD_ENV_SET_SCREENS: {''')
replace('    unsigned modifier = hostSet.modifier < 0 ? 0 : 1u << hostSet.modifier;', '''    unsigned modifier = hostSet.modifier < 0 ? 0 : 1u << hostSet.modifier;
    const unsigned brosReserved = (1u << R2) | (1u << L2) | (1u << R3) | (1u << L3);
    if (coreIsN3ds && (modifier & brosReserved))
      modifier = 0;''')
replace('      if (!(menuConsumed & modifier))\n        hkOn = hotkeys_held(hotkeys, modifier, &latched, &hkFired);', '''      if (!(menuConsumed & modifier)) {
        int activeHotkeys[HK_ACTIONS];
        memcpy(activeHotkeys, hotkeys, sizeof activeHotkeys);
        if (coreIsN3ds && !modifier)
          for (int i = 0; i < HK_ACTIONS; ++i)
            if (activeHotkeys[i] >= 0 && (brosReserved & (1u << activeHotkeys[i])))
              activeHotkeys[i] = -1;
        hkOn = hotkeys_held(activeHotkeys, modifier, &latched, &hkFired);
      }''')
replace('pd_menu_init(&menu, "POKEDAISY", rowPtrs, menuCount);', 'pd_menu_init(&menu, "BROS. MADE MOD", rowPtrs, menuCount);')
save()

for name in ("bros_title.h", "bros_layout.h"):
    shutil.copyfile(Path(__file__).with_name(name), root / "libretro/n3ds" / name)
shutil.copyfile(Path(__file__).with_name("bros_touch_content.h"), root / "linux/bros_touch_content.h")

