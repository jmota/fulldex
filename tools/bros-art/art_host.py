"""Install title-ID based bundled cover lookup in the Bros. Made Mod library."""
from pathlib import Path
import sys
path = Path(sys.argv[1]) / "linux/library.c"
source = path.read_text(encoding="utf-8")
def replace(old, new):
    global source
    if source.count(old) != 1:
        raise RuntimeError(f"Expected one match: {old[:100]!r}, got {source.count(old)}")
    source = source.replace(old, new)

replace('  view = V_ALL; grid = false;', '  view = V_ALL;')
replace('    if (g->console == C_DS) {\n      unsigned char h[0x160];', '''    if (!g->coverPath[0] && g->brosSlot >= 0) {
      static const char *const ids[] = {"00040000000D5A00", "0004000000132700", "00040000001B8F00", "00040000001D1500", "ARMP"};
      const char *id = ids[g->brosSlot];
      char candidate[PATH_MAX];
      snprintf(candidate, sizeof candidate, "%s/covers/%s.png", dataDir, id);
      if (!is_png(candidate)) {
        char *app = SDL_GetBasePath();
        const char *bundle = getenv("POCKET_CORE_DIR");
        if (!bundle || !*bundle) bundle = app;
        if (bundle) snprintf(candidate, sizeof candidate, "%s/covers/%s.png", bundle, id);
        SDL_free(app);
      }
      if (is_png(candidate)) {
        snprintf(g->coverPath, sizeof g->coverPath, "%s", candidate);
        g->coverFit = true;
        fprintf(stderr, "[bros] matched cover: %s\\n", id);
      }
    }
    if (g->console == C_DS) {
      unsigned char h[0x160];''')
replace('  pd_text_fit(c, x, y, w - icons, g->title, PD_LABEL, PD_LABEL_SHADOW);', '''  static const char* const shortNames[] = {"Dream Team", "Paper Jam", "Superstar Saga", "Bowser's Inside Story", "Partners in Time"};
  const char *display = grid && g->brosSlot >= 0 && !g->custom[0] ? shortNames[g->brosSlot] : g->title;
  pd_text_fit(c, x, y, w - icons, display, PD_LABEL, PD_LABEL_SHADOW);''')
replace('''    pd_round_rect(c, x + 19, y + (height - emblem) / 2, emblem, emblem, 7, colors[slot]);
    pd_text(c, x + 19 + (emblem - pd_text_width("M+L")) / 2,
            pd_text_y(y, height), "M+L", 0xFFFFFF, 0x26313C);''', '''    if (ready && (games[shown[index]].ownPx || SDL_AtomicGet(&games[shown[index]].coverState) == CS_READY)) {
      cover_well(c, &games[shown[index]], x + 19, y + (height - emblem) / 2,
                 emblem, contentY, contentH);
    } else {
      pd_round_rect(c, x + 19, y + (height - emblem) / 2, emblem, emblem, 7, colors[slot]);
      pd_text(c, x + 19 + (emblem - pd_text_width("M+L")) / 2,
              pd_text_y(y, height), "M+L", 0xFFFFFF, 0x26313C);
    }''')


# Header exit is a real touch/mouse target as well as a D-pad button.
replace('LIB_HIT_MENU, LIB_HIT_CLOSE, LIB_HIT_SORT_PICK', 'LIB_HIT_MENU, LIB_HIT_CLOSE, LIB_HIT_EXIT, LIB_HIT_SORT_PICK')
replace('static const struct pd_mono LIST_ICON = {7, 7, LIST_ROWS};', '''static const struct pd_mono LIST_ICON = {7, 7, LIST_ROWS};
static const char *const EXIT_ROWS[] = {"1.....1", ".1...1.", "..1.1..", "...1...", "..1.1..", ".1...1.", "1.....1"};
static const struct pd_mono EXIT_ICON = {7, 7, EXIT_ROWS};''')
replace('fr = x + w - 3 * 30 - 4;', 'fr = x + w - 4 * 30 - 4;')
replace('  for (int i = 0; i < 3; i++) {\n    int bw = 26, bh = HEADER_H - 8, bx = x + w - (3 - i) * (bw + 4) + 4, by = top + (hh - bh) / 2;\n    if (pd_style)', '''  for (int i = 0; i < 4; i++) {
    int bw = 26, bh = HEADER_H - 8, bx = x + w - (4 - i) * (bw + 4) + 4, by = top + (hh - bh) / 2;
    if (i == 3)
      pd_round_rect(c, bx, by, bw, bh, 3, 0xC73737);
    else if (pd_style)''')
replace('const struct pd_mono *icon = i == 0 ? &SORT_ICON : i == 1 ? &PD_ICON_SEARCH : grid ? &LIST_ICON : &GRID_ICON;', 'const struct pd_mono *icon = i == 0 ? &SORT_ICON : i == 1 ? &PD_ICON_SEARCH : i == 3 ? &EXIT_ICON : grid ? &LIST_ICON : &GRID_ICON;')
replace('pd_style ? pd_style->button.text : PD_LABEL);\n    if ((focus == F_HEADER', 'i == 3 ? 0xFFFFFF : pd_style ? pd_style->button.text : PD_LABEL);\n    if ((focus == F_HEADER')
replace('i == 0 ? LIB_HIT_SORT : i == 1 ? LIB_HIT_SEARCH : LIB_HIT_GRID, 0);', 'i == 0 ? LIB_HIT_SORT : i == 1 ? LIB_HIT_SEARCH : i == 2 ? LIB_HIT_GRID : LIB_HIT_EXIT, 0);')
replace('if ((down & LIB_RIGHT) && headerCursor < 2)', 'if ((down & LIB_RIGHT) && headerCursor < 3)')
replace('''      else
        grid = !grid;
      state_save();''', '''      else if (headerCursor == 2)
        grid = !grid;
      else {
        closeAsk = true;
        menuCursor = 1;
      }
      state_save();''')
replace('    } else if (h->action == LIB_HIT_SORT) {', '''    } else if (h->action == LIB_HIT_EXIT) {
      closeAsk = true;
      menuCursor = 1;
    } else if (h->action == LIB_HIT_SORT) {''')
path.write_text(source, encoding="utf-8")
