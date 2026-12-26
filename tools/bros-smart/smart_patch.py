"""Add a configurable smart touch inset to the pinned Bros. Made Mod sources."""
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
            raise RuntimeError(f"{relative}: expected one match for {old!r}")
        source = source.replace(old, new)

    def save():
        path.write_text(source, encoding="utf-8")

    return replace, save


replace, save = editor("linux/libretro-ds/companion_ui.h")
replace("    DsSmooth, BattleZoom,\n    Rows", "    DsSmooth, BattleZoom,\n    SmartTouch, TouchOpacity, TouchSize, TouchPosition,\n    Rows")
replace("  unsigned displayRevision=0;", """  unsigned displayRevision=0;
  bool smartTouch=true;
  int touchOpacity=6, touchSize=1, touchPosition=8;""")
save()

replace, save = editor("linux/libretro-ds/companion_ui.cpp")
replace("  Companion::SwapScreens,Companion::SingleScreen,Companion::HideBattleMenu,Companion::BattleButtons,",
        """  Companion::SwapScreens,Companion::SingleScreen,Companion::SmartTouch,
  Companion::TouchOpacity,Companion::TouchSize,Companion::TouchPosition,Companion::HideBattleMenu,Companion::BattleButtons,""")
replace("int group_of(int row){", """int group_of(int row){
  if(row>=Companion::SmartTouch && row<=Companion::TouchPosition)return SCREENS;""")
replace('  "DS 60 FPS","BATTLE ZOOM"','  "DS 60 FPS","BATTLE ZOOM","SMART SECOND SCREEN","TOUCH OPACITY","TOUCH SIZE","TOUCH POSITION"')
replace('  "ds_flightanywhere","ds_battlestrip","ds_smooth","ds_battlezoom",nullptr};',
        '  "ds_flightanywhere","ds_battlestrip","ds_smooth","ds_battlezoom","bros_smart","bros_opacity","bros_size","bros_position",nullptr};')
replace('    case DsCompanionUi::Layout:return "ds_layout";', '''    case DsCompanionUi::Layout:return "ds_layout";
    case DsCompanionUi::SmartTouch:return "bros_smart";
    case DsCompanionUi::TouchOpacity:return "bros_opacity";
    case DsCompanionUi::TouchSize:return "bros_size";
    case DsCompanionUi::TouchPosition:return "bros_position";''')
replace("const char* const* choices(int row){", """static const char* const opacityNames[]={"20%","30%","40%","50%","60%","70%","80%","90%","100%"};
static const char* const insetSizeNames[]={"20%","25%","30%","35%","40%","45%","50%","55%","60%"};
static const char* const insetPositionNames[]={"TOP LEFT","TOP CENTER","TOP RIGHT","MIDDLE LEFT","CENTER","MIDDLE RIGHT","BOTTOM LEFT","BOTTOM CENTER","BOTTOM RIGHT"};
const char* const* choices(int row){
  if(row==Companion::SmartTouch)return onOffNames;
  if(row==Companion::TouchOpacity)return opacityNames;
  if(row==Companion::TouchSize)return insetSizeNames;
  if(row==Companion::TouchPosition)return insetPositionNames;""")
replace("int count(int row){return row==DsCompanionUi::FfSpeed?", """int count(int row){
  if(row>=Companion::TouchOpacity && row<=Companion::TouchPosition)return 9;
  return row==DsCompanionUi::FfSpeed?""")
replace("void DsCompanionUi::defaults(){", """void DsCompanionUi::defaults(){
  smartTouch=true;touchOpacity=6;touchSize=1;touchPosition=8;""")
replace('      if(key=="ds_layout" && v<DS_LAYOUTS)layout=v;', '''      if(key=="bros_smart" && v<2)smartTouch=v!=0;
      if(key=="bros_opacity")touchOpacity=int(v);
      if(key=="bros_size")touchSize=int(v);
      if(key=="bros_position")touchPosition=int(v);
      if(key=="ds_layout" && v<DS_LAYOUTS)layout=v;''')
replace("    for(size_t g=0;g<std::size(clockFor) && ok;g++)", """    if(ok && gameId.rfind("bros-",0)==0)
      ok=std::fprintf(f,"bros_smart=%d\\nbros_opacity=%d\\nbros_size=%d\\nbros_position=%d\\n",
        smartTouch?1:0,touchOpacity,touchSize,touchPosition)>0;
    for(size_t g=0;g<std::size(clockFor) && ok;g++)""")
replace("int DsCompanionUi::value(int row)const{", """int DsCompanionUi::value(int row)const{
  if(row==SmartTouch)return smartTouch?1:0;
  if(row==TouchOpacity)return touchOpacity;
  if(row==TouchSize)return touchSize;
  if(row==TouchPosition)return touchPosition;""")
replace('    case SpeedOptions:case DisplayOptions:case Tweaks:return "EDIT";', '''    case SmartTouch:return smartTouch?"ON":"OFF";
    case TouchOpacity:return opacityNames[std::clamp(touchOpacity,0,8)];
    case TouchSize:return insetSizeNames[std::clamp(touchSize,0,8)];
    case TouchPosition:return insetPositionNames[std::clamp(touchPosition,0,8)];
    case SpeedOptions:case DisplayOptions:case Tweaks:return "EDIT";''')
replace("void DsCompanionUi::apply(int row,int v){\n  if(row==Ff)", """void DsCompanionUi::apply(int row,int v){
  if(row==SmartTouch)smartTouch=v!=0;
  else if(row==TouchOpacity)touchOpacity=std::clamp(v,0,8);
  else if(row==TouchSize)touchSize=std::clamp(v,0,8);
  else if(row==TouchPosition)touchPosition=std::clamp(v,0,8);
  else if(row==Ff)""")
replace("  for(const Row row:defaultOrder){\n    if(gameId.rfind", """  for(const Row row:defaultOrder){
    if(row>=SmartTouch && row<=TouchPosition && gameId.rfind("bros-",0)!=0)continue;
    if(gameId.rfind""")
replace("         row!=DisplayOptions && row!=DsResolution)continue;", "         row!=DisplayOptions && row!=DsResolution && !(row>=SmartTouch && row<=TouchPosition))continue;")
replace("           setting==SwapScreens || setting==SingleScreen || setting==DsTouchScreen || setting==BattleButtons ||",
        "           setting==SwapScreens || setting==SingleScreen || setting==SmartTouch || setting==DsTouchScreen || setting==BattleButtons ||")
# When selecting a per-game display setting, the Gameplay cheats remain accessible.
replace("    if(filtering && !row_key(row))continue;", "    if(filtering && !row_key(row) && !(row==Cheats && gameId.rfind(\"bros-\",0)==0))continue;")
save()

replace, save = editor("linux/pd_env.h")
replace("    int frame; /* 1: the touch window's frame round it */",
        "    int frame; /* 1: opaque framed window; 0x100 | alpha: translucent framed window */")
replace("#define PD_SCREENS_MAX 4", "#define PD_SCREENS_MAX 4\n#define PD_SCREEN_ALPHA_FLAG 0x100")
save()

replace, save = editor("libretro/n3ds/pk_n3ds_overlay.cpp")
replace("shell.settings.swapScreens, shell.displayRevision);",
        "shell.settings.swapScreens, shell.displayRevision, shell.smartTouch);")
replace("        const auto arranged = bros_arrange(w, h, bros, brosTouch);", """        const BrosInset inset{shell.smartTouch, shell.touchOpacity, shell.touchSize, shell.touchPosition};
        const auto arranged = bros_arrange(w, h, bros, brosTouch, inset);
        p.floats = arranged.floating;""")
replace("    if (placed.floats) {\n        if (press", "    if (placed.floats && !bros_active()) {\n        if (press")
replace("        if (env(PD_ENV_BROS_TOUCH_CONTENT, &content) && content >= 0)\n            brosTouch.observe(content != 0, pointerWas || companionShown || quickShown || brosCheatsShown);",
        """        if (env(PD_ENV_BROS_TOUCH_CONTENT, &content) && content >= 0) {
            const bool before = brosTouch.show_secondary();
            brosTouch.observe(content != 0, pointerWas || companionShown || quickShown || brosCheatsShown);
            if (before != brosTouch.show_secondary() && std::getenv("BROS_LAYOUT_DEBUG"))
                std::fprintf(stderr, "[bros] smart touch: %s\\n", brosTouch.show_secondary() ? "shown" : "hidden");
        }""")
replace("        a.sx = touch ? 400.0f / 720 : 0;\n        a.sw = touch ? 320.0f / 720 : 400.0f / 720;\n        a.sh = 1;", """        if (bros_active()) {
            const auto native = bros_native_screen(touch);
            a.sx = float(native.x) / 720;
            a.sy = float(native.y) / 240;
            a.sw = float(native.w) / 720;
            a.sh = float(native.h) / 240;
        } else {
            a.sx = touch ? 400.0f / 720 : 0;
            a.sw = touch ? 320.0f / 720 : 400.0f / 720;
            a.sh = 1;
        }""")
replace("        out.touchX = (in.pointerX - placed.touch.x) * 320 / placed.touch.w;\n        out.touchY = (in.pointerY - placed.touch.y) * 240 / placed.touch.h;", """        if (bros_active()) {
            out.touchX = bros_touch_coordinate(in.pointerX, placed.touch.x, placed.touch.w, 320);
            out.touchY = bros_touch_coordinate(in.pointerY, placed.touch.y, placed.touch.h, 240);
        } else {
            out.touchX = (in.pointerX - placed.touch.x) * 320 / placed.touch.w;
            out.touchY = (in.pointerY - placed.touch.y) * 240 / placed.touch.h;
        }""")
replace("    const bool inset = placed.touch.w > 0 && placed.top.w > 0 && placed.touch.w < placed.top.w;",
        """    if (bros_active() && placed.floats) {
        const int alpha = (20 + 10 * std::clamp(shell.touchOpacity, 0, 8)) * 255 / 100;
        const int frame = PD_SCREEN_ALPHA_FLAG | alpha;
        if (brosTouch.swap) { add(placed.touch, true, 0, 0); add(placed.top, false, 0, frame); }
        else { add(placed.top, false, 0, 0); add(placed.touch, true, 0, frame); }
        out.dim = companionShown ? 140 : (quickShown || brosCheatsShown) ? 105 : 0;
        return true;
    }
    const bool inset = placed.touch.w > 0 && placed.top.w > 0 && placed.touch.w < placed.top.w;""")
save()

replace, save = editor("linux/main.c")
replace("    if (screensMsg.at[i].frame) {\n      const float ring",
        """    const bool translucent = (screensMsg.at[i].frame & PD_SCREEN_ALPHA_FLAG) != 0;
    if (translucent) {
      // An outline only: the primary screen must show through the translucent inset.
      SDL_FRect outline = {dst.x - 1, dst.y - 1, dst.w + 2, dst.h + 2};
      SDL_SetRenderDrawColor(renderer, 0xF8, 0xF8, 0xF8, 255);
      SDL_RenderDrawRectF(renderer, &outline);
    } else if (screensMsg.at[i].frame) {
      const float ring""")
replace("    SDL_RenderCopyF(renderer, frameTexture, &src, &dst);\n  }\n  if (screensMsg.dim",
        """    if (translucent) {
      SDL_SetTextureBlendMode(frameTexture, SDL_BLENDMODE_BLEND);
      SDL_SetTextureAlphaMod(frameTexture, (Uint8)(screensMsg.at[i].frame & 255));
    }
    SDL_RenderCopyF(renderer, frameTexture, &src, &dst);
    if (translucent) {
      SDL_SetTextureAlphaMod(frameTexture, 255);
      SDL_SetTextureBlendMode(frameTexture, SDL_BLENDMODE_NONE);
    }
  }
  if (screensMsg.dim""")
save()

shutil.copyfile(Path(__file__).with_name("bros_layout.h"), root / "libretro/n3ds/bros_layout.h")
