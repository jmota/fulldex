"""Use the settings page directly, without Pokémon tabs, for the Bros. titles."""
from pathlib import Path
import sys

root = Path(sys.argv[1])

def edit(relative, replacements):
    path = root / relative
    source = path.read_text(encoding='utf-8')
    for old, new in replacements:
        if source.count(old) != 1:
            raise RuntimeError(f'{relative}: expected one match for {old!r}')
        source = source.replace(old, new)
    path.write_text(source, encoding='utf-8')

edit('3ds/core/pd_ui.h', [('    bool keepBackdrop;', '    bool keepBackdrop;\n    bool settingsOnly;')])
edit('3ds/core/pd_ui.c', [
    ('    tab_bar(ui, c, g, host);', '    if (!ui->settingsOnly) tab_bar(ui, c, g, host);'),
    ('    view.h = BAR_Y(c) - 2;', '    view.h = ui->settingsOnly ? c->h - 2 : BAR_Y(c) - 2;'),
    ('void pd_ui_next_tab(struct pd_ui* ui, int dir) {', 'void pd_ui_next_tab(struct pd_ui* ui, int dir) {\n    if (ui->settingsOnly) return;'),
])
edit('linux/libretro-ds/companion_ui.cpp', [
    ('  for(const Row row:defaultOrder){', '''  const bool brosSettings = gameId.rfind("bros-",0)==0 || brosCheatsFn!=nullptr;
  for(const Row row:defaultOrder){'''),
    ('    if(row==Aspect && !hasExpand)continue;', '''    // Keep the Bros. cheat editor and the applicable general gameplay settings.
    if(brosSettings && group_of(row)==GAMEPLAY && row!=Cheats && row!=InstantText && row!=CpuBoost)continue;
    if(row==Aspect && !hasExpand)continue;'''),
    ('  frame.availableTabs=tabs_of(game);\n  if(!achievements', '''  frame.availableTabs=tabs_of(game);
  frame.settingsOnly=gameId.rfind("bros-",0)==0 || brosCheatsFn!=nullptr;
  if(frame.settingsOnly){
    frame.tab=PD_TAB_SETTINGS;
    frame.availableTabs=0;
    frame.battleOnBar=false;
    if(frame.overlay==PD_OVERLAY_MORE || frame.overlay==PD_OVERLAY_TAB_BAR)frame.overlay=PD_OVERLAY_NONE;
  }
  if(!achievements'''),
])


