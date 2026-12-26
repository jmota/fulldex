"""Add saved battle-only scaling, with matching nearest-neighbor pixels and touch targets."""
from pathlib import Path
import shutil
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

edit('linux/libretro-ds/companion_ui.h', [
    ('DsSmooth, BattleZoom, FollowerSettings,', 'DsSmooth, BattleZoom, FollowerSettings, BattleUiScale,'),
    ('  int battleZoom=0;', '  int battleUiScale=4; // 80..160 percent in ten-percent steps\n  int battleZoom=0;'),
])
edit('linux/libretro-ds/companion_ui.cpp', [
    ('Companion::HideBattleMenu,Companion::BattleButtons,', 'Companion::HideBattleMenu,Companion::BattleButtons,Companion::BattleUiScale,'),
    ('row==DsCompanionUi::DsSmooth||row==DsCompanionUi::BattleZoom)return SCREENS;', 'row==DsCompanionUi::DsSmooth||row==DsCompanionUi::BattleZoom||row==DsCompanionUi::BattleUiScale)return SCREENS;'),
    ('"DS 60 FPS","BATTLE ZOOM","FOLLOWER SETTINGS"', '"DS 60 FPS","BATTLE ZOOM","FOLLOWER SETTINGS","BATTLE UI SCALE"'),
    ('"ds_flightanywhere","ds_battlestrip","ds_smooth","ds_battlezoom",nullptr', '"ds_flightanywhere","ds_battlestrip","ds_smooth","ds_battlezoom","ds_battle_ui_scale",nullptr'),
    ('    case DsCompanionUi::BattleZoom:return "ds_battlezoom";', '    case DsCompanionUi::BattleZoom:return "ds_battlezoom";\n    case DsCompanionUi::BattleUiScale:return "ds_battle_ui_scale";'),
    ('const char* const battleZoomNames[]={"OFF","1.25x","1.5x"};', 'const char* const battleZoomNames[]={"OFF","1.25x","1.5x"};\nconst char* const battleScaleNames[]={"80%","90%","100% STANDARD","110%","120% LARGE","130%","140% EXTRA LARGE","150%","160%"};'),
    ('  if(row==DsCompanionUi::BattleZoom)return battleZoomNames;', '  if(row==DsCompanionUi::BattleZoom)return battleZoomNames;\n  if(row==DsCompanionUi::BattleUiScale)return battleScaleNames;'),
    ('int count(int row){return row==DsCompanionUi::FfSpeed?7:', 'int count(int row){return row==DsCompanionUi::BattleUiScale?9:row==DsCompanionUi::FfSpeed?7:'),
    ('dsSmooth=false;battleZoom=0;', 'dsSmooth=false;battleZoom=0;battleUiScale=4;'),
    ('      if(key=="ds_battlezoom" && v<3)battleZoom=v;', '      if(key=="ds_battlezoom" && v<3)battleZoom=v;\n      if(key=="ds_battle_ui_scale" && v<9)battleUiScale=v;'),
    ('ds_battlezoom=%d\\n",', 'ds_battlezoom=%d\\nds_battle_ui_scale=%d\\n",'),
    ('dsSmooth?1:0,battleZoom)>0;', 'dsSmooth?1:0,battleZoom,battleUiScale)>0;'),
    ('  if(row==BattleZoom)return std::clamp(battleZoom,0,2);', '  if(row==BattleZoom)return std::clamp(battleZoom,0,2);\n  if(row==BattleUiScale)return std::clamp(battleUiScale,0,8);'),
    ('    case BattleZoom:return battle_zoom_works()?battleZoomNames[std::clamp(battleZoom,0,2)]:"N/A";', '    case BattleZoom:return battle_zoom_works()?battleZoomNames[std::clamp(battleZoom,0,2)]:"N/A";\n    case BattleUiScale:{\n      char bar[10]="---------";\n      for(int i=0;i<=value(row);++i)bar[i]=\'#\';\n      std::snprintf(buf,sizeof buf,"%d%% [%s]",80+10*value(row),bar);return buf;\n    }'),
    ('  else if(row==BattleZoom){if(!battle_zoom_works())return;battleZoom=std::clamp(v,0,2);}', '  else if(row==BattleZoom){if(!battle_zoom_works())return;battleZoom=std::clamp(v,0,2);}\n  else if(row==BattleUiScale){battleUiScale=std::clamp(v,0,8);++displayRevision;}'),
    ('    if(row==FollowerSettings && !hasFollowerSettings)continue;', '    if(row==FollowerSettings && !hasFollowerSettings)continue;\n    if(row==BattleUiScale && (game!=DsGame::N3ds || !hasBattleStrip))continue;'),
    ('    choice=std::clamp(choice+dy,0,count(picker)-1);', '    choice=std::clamp(choice+dy+(picker==BattleUiScale?dx:0),0,count(picker)-1);'),
    ('    if(hit(RETRO_DEVICE_ID_JOYPAD_A))activate_setting();\n    return false;\n  }\n  if(frame.tab==PD_TAB_BATTLE)', '    if(setting==BattleUiScale && dx)apply(setting,value(setting)+dx);\n    if(hit(RETRO_DEVICE_ID_JOYPAD_A))activate_setting();\n    return false;\n  }\n  if(frame.tab==PD_TAB_BATTLE)'),
])
edit('libretro/n3ds/pk_n3ds_overlay.cpp', [
    ('#include "pix_battle_art.h"', '#include "pix_battle_art.h"\n#include "pix_battle_scale.h"'),
    ('void draw_battle_buttons(pd_canvas* c)', 'void draw_battle_buttons_native(pd_canvas* c, int baseWidth)'),
    ('const int w = std::clamp(c->w * 23 / 100, 112, 148);', 'const int w = baseWidth;'),
    ('void draw_sheet()\n{', '''void draw_battle_buttons(pd_canvas* c)
{
    const int baseWidth = std::clamp(c->w * 23 / 100, 112, 148);
    if (!pix_custom()) { draw_battle_buttons_native(c, baseWidth); return; }
    const bool moves = battle_state() == PD_BATTLE_MOVE;
    const int scale = PixBattleScale::fitted(PixBattleScale::percent(shell.battleUiScale), c->w, c->h,
        moves ? baseWidth + 92 : 205, moves ? (pixInfoIndex >= 0 ? 240 : 140) : 70);
    if (scale == 100) { draw_battle_buttons_native(c, baseWidth); return; }
    const int w = PixBattleScale::logical_size(c->w, scale);
    const int h = PixBattleScale::logical_size(c->h, scale);
    static std::vector<uint32_t> pixels;
    pixels.assign(size_t(w) * h, QUICK_CLEAR);
    pd_canvas logical;
    pd_canvas_init(&logical, w, h, pixels.data());
    draw_battle_buttons_native(&logical, baseWidth);
    // Nearest-neighbor enlargement preserves hard glyph edges; clear pixels leave the HUD underneath intact.
    for (int y = 0; y < c->h; ++y) {
        const int sy = PixBattleScale::source_at(y, c->h, h, scale);
        for (int x = 0; x < c->w; ++x) {
            const int sx = PixBattleScale::source_at(x, c->w, w, scale);
            const uint32_t color = pixels[size_t(sy) * w + sx];
            if (color != QUICK_CLEAR) c->px[size_t(y) * c->w + x] = color;
        }
    }
    for (auto& button : battleButtons) {
        const int right = PixBattleScale::edge(button.x + button.w, c->w, w, scale);
        const int bottom = PixBattleScale::edge(button.y + button.h, c->h, h, scale);
        button.x = PixBattleScale::edge(button.x, c->w, w, scale);
        button.y = PixBattleScale::edge(button.y, c->h, h, scale);
        button.w = right - button.x;
        button.h = bottom - button.y;
    }
}

void draw_sheet()
{'''),
])
shutil.copyfile(Path(__file__).with_name('battle_scale.h'), root / 'libretro/n3ds/pix_battle_scale.h')
