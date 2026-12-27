"""Bros. Made Mod desktop launcher changes for pinned PokeDaisy 1.7.2."""
from pathlib import Path
import shutil
import sys

root = Path(sys.argv[1])
def edit(path):
    source = path.read_text(encoding="utf-8")
    def replace(old, new, expected=1):
        nonlocal source
        if source.count(old) != expected:
            raise RuntimeError(f"{path.name}: unexpected match count: {old[:100]!r}, got {source.count(old)}")
        source = source.replace(old, new)
    def save():
        path.write_text(source, encoding="utf-8")
    return replace, save

main = root / "linux/main.c"
replace, save = edit(main)
replace('#include "rom_zip.h"', '#include "rom_zip.h"\n#include "bros_catalog.h"')
replace('#define PD_HOST_NAME "PokeDaisy Linux"', '#define PD_HOST_NAME "Bros. Made Mod"')
replace('&& core_beside(N3DS_CORE))\n    return N3DS_CORE;', ')\n    return N3DS_CORE;')
replace('static bool n3ds_pokemon(const char *path) {', '''static bool n3ds_pokemon(const char *path) {
  return bros_catalog_slot(path) >= 0;
}
#if 0
static bool original_n3ds_pokemon(const char *path) {''')
replace('static bool pokemon_rom(const char *path, const char *name) {', '''#endif
static bool pokemon_rom(const char *path, const char *name) {
  if (bros_catalog_slot(path) >= 0) return true;
''')
replace('    if (rom_name(path, name, sizeof name) && core_for(name) && (!firmware || pokemon_rom(path, name)))\n      libPaths[count++] = strdup(path);', '''    if (!rom_name(path, name, sizeof name) || !core_for(name) || (firmware && !pokemon_rom(path, name)))
      continue;
    const int slot = bros_catalog_slot(path);
    if (slot < 0)
      continue;
    bool duplicate = false;
    for (int i = 0; i < count; i++)
      if (bros_catalog_slot(libPaths[i]) == slot)
        duplicate = true;
    if (!duplicate) {
      fprintf(stderr, "[bros] ROM found: %s (%s)\\n", bros_catalog_name(slot), path);
      libPaths[count++] = strdup(path);
    }''')
replace('  int count = scan_dir(romsDir, false, 3, 0);', '''  fprintf(stderr, "[bros] scanning %s\\n", romsDir);
  int count = scan_dir(romsDir, false, 3, 0);
  char defaultRoms[PATH_MAX];
  path_child(defaultRoms, sizeof defaultRoms, root, "roms");
  if (strcmp(defaultRoms, romsDir))
    count = scan_dir(defaultRoms, false, 3, count);''')
replace('  bool dataGiven = false;', '  bool dataGiven = false, brosScanOnly = false;')
replace('    else if (!strcmp(argv[i], "--from-list"))', '    else if (!strcmp(argv[i], "--bros-scan"))\n      brosScanOnly = true;\n    else if (!strcmp(argv[i], "--from-list"))')
replace('  pd_mkdir(statesDir);\n  snprintf(path, sizeof path, "%s/kits", root);', '''  pd_mkdir(statesDir);
  if (brosScanOnly) {
    int found = scan_roms();
    for (int i = 0; i < found; ++i) {
      printf("%d %s\\n", bros_catalog_slot(libPaths[i]), bros_catalog_name(bros_catalog_slot(libPaths[i])));
      free(libPaths[i]);
    }
    printf("Bros. Made Mod: %d of %d games detected\\n", found, BROS_COUNT);
    return 0;
  }
  snprintf(path, sizeof path, "%s/kits", root);''')
save()

library = root / "linux/library.c"
replace, save = edit(library)
replace('#include "library.h"', '#include "library.h"\n#include "bros_catalog.h"')
replace('  enum console console;', '  enum console console;\n  int brosSlot;')
replace('static bool grid = true, quit,', 'static bool grid = false, quit,')
replace('  bool hack = false, supported = false;\n  char tidy[96];', '''  if (g->brosSlot >= 0) {
    snprintf(g->title, sizeof g->title, "%s", bros_catalog_name(g->brosSlot));
    g->hack = false;
    g->named = true;
    return;
  }
  bool hack = false, supported = false;
  char tidy[96];''')
replace('    g->size = file_size(g->path, &g->mtime);', '    g->brosSlot = bros_catalog_slot(g->path);\n    g->size = file_size(g->path, &g->mtime);')
replace('  state_load();\n  if (!had', '  state_load();\n  view = V_ALL; grid = false;\n  if (!had')
replace('  if (x->fav != y->fav)\n    return x->fav ? -1 : 1;', '''  if (view == V_ALL && x->brosSlot != y->brosSlot)
    return x->brosSlot - y->brosSlot;
  if (x->fav != y->fav)
    return x->fav ? -1 : 1;''')
replace('      railCursor = (railCursor + P_COUNT - 1) % P_COUNT;', '      do { railCursor = (railCursor + P_COUNT - 1) % P_COUNT; } while (railCursor == P_TOOLS);')
replace('      railCursor = (railCursor + 1) % P_COUNT;', '      do { railCursor = (railCursor + 1) % P_COUNT; } while (railCursor == P_TOOLS);')
replace('  for (int i = 0; i < P_COUNT; i++) {\n    int x = 6, y = M + i * (ih + 6), w = rw - 14;', '''  for (int i = 0; i < P_COUNT; i++) {
    if (i == P_TOOLS)
      continue;
    int x = 6, y = M + (i > P_TOOLS ? i - 1 : i) * (ih + 6), w = rw - 14;''')
replace('    draw_header(c, x, w, "POKEDAISY", true, false);', '    draw_header(c, x, w, "BROS. MADE MOD", true, false);')
replace('  const char *brand = "POKEDAISY";', '  const char *brand = "BROS. MADE MOD";')
replace('pd_tr("CLOSE POKEDAISY?")', 'pd_tr("CLOSE BROS. MADE MOD?")')
replace('  if (pd_style) {\n    // The app\'s LibraryHeaderBar:', '''  if (!strcmp(title, "BROS. MADE MOD")) {
    const int bx = rail_w(), bw = c->w - bx, bh = M + HEADER_H;
    pd_fill(c, bx, 0, bw, bh, 0x172536);
    pd_fill(c, bx, bh - 3, bw / 2, 3, 0xD73C38);
    pd_fill(c, bx + bw / 2, bh - 3, bw - bw / 2, 3, 0x32A46C);
    f = 2;
    top = 0;
    hh = bh - 3;
  } else if (pd_style) {
    // The app's LibraryHeaderBar:''')
replace('  } else\n    lib_draw_logo_24(c, x + f + 1, top + (hh - 24) / 2);\n  pd_text(c, x + f + 32, pd_text_y(top, hh), pd_tr(title), PD_HEADER_TEXT, PD_HEADER_SHADOW);', '''  } else {
    const int iy = top + (hh - 24) / 2;
    pd_round_rect(c, x + f + 1, iy, 12, 24, 5, 0xD73C38);
    pd_round_rect(c, x + f + 15, iy, 12, 24, 5, 0x32A46C);
    pd_text(c, x + f + 3, iy + 4, "B", 0xFFFFFF, 0x651717);
    pd_text(c, x + f + 17, iy + 4, "M", 0xFFFFFF, 0x16482E);
  }
  pd_text(c, x + f + 32, pd_text_y(top, hh), pd_tr(title),
          !strcmp(title, "BROS. MADE MOD") ? 0xFFFFFF : PD_HEADER_TEXT,
          !strcmp(title, "BROS. MADE MOD") ? 0x0B1420 : PD_HEADER_SHADOW);''')
replace('    static const struct { int x, y, yw, r; uint32_t day, night; } BLOBS[3] = {\n        {11, 0, 9, 23, 0xFFD2CC, 0x6A2F45}, {90, 18, 20, 20, 0xFFF0B0, 0x6A4418}, {45, 100, 5, 25, 0xD6E2FF, 0x233A7A}};', '''    static const struct { int x, y, yw, r; uint32_t day, night; } BLOBS[3] = {
        {11, 0, 9, 23, 0xFFD4CF, 0x572D38}, {90, 18, 20, 20, 0xD2F5D5, 0x235A43}, {45, 100, 5, 25, 0xFBE9C7, 0x233A4A}};''', expected=2)
replace('static void draw_games(struct pd_canvas *c) {\n  if (!shownCount) {', '''static void draw_bros_cards(struct pd_canvas *c) {
  static const char *const titles[BROS_COUNT] = {"Dream Team", "Paper Jam", "Superstar Saga", "Bowser's Inside Story", "Partners in Time"};
  static const char *const descriptions[BROS_COUNT] = {
    "Dream world adventure", "Mario, Luigi and Paper Mario", "Includes Bowser's Minions", "Includes Bowser Jr.'s Journey", "Nintendo DS adventure"
  };
  static const uint32_t colors[BROS_COUNT] = {0x417FC1, 0xDB493F, 0x258D5B, 0xD78B29, 0x8257B8};
  const int x = contentX, w = contentW;
  const int available = contentH - LEGEND_ROOM - 28 - (BROS_COUNT - 1) * GAP;
  const int height = available / BROS_COUNT;
  grid = false;
  columns = 1;
  scroll = 0;
  gamesTotal = contentH;
  for (int slot = 0; slot < BROS_COUNT; ++slot) {
    int index = -1;
    for (int i = 0; i < shownCount; ++i)
      if (games[shown[i]].brosSlot == slot) { index = i; break; }
    const bool ready = index >= 0;
    const bool current = ready && index == selected && focus == F_GAMES;
    const int y = contentY + slot * (height + GAP);
    pd_round_rect(c, x, y, w, height, 6, current ? 0xFFF1D9 : pd_dark ? 0x223143 : 0xFFFFFF);
    pd_round_rect(c, x + 3, y + 3, 8, height - 6, 3, colors[slot]);
    const int emblem = height < 64 ? height - 12 : 52;
    pd_round_rect(c, x + 19, y + (height - emblem) / 2, emblem, emblem, 7, colors[slot]);
    pd_text(c, x + 19 + (emblem - pd_text_width("M+L")) / 2,
            pd_text_y(y, height), "M+L", 0xFFFFFF, 0x26313C);
    const int tx = x + 29 + emblem;
    const uint32_t ink = pd_dark && !current ? 0xFFFFFF : 0x172536;
    const uint32_t muted = pd_dark && !current ? 0xB6C9D9 : 0x536478;
    pd_text_fit(c, tx, y + 9, w - (tx - x) - 10, titles[slot], ink, ink);
    pd_text_fit(c, tx, y + 29, w - (tx - x) - 10, descriptions[slot], muted, muted);
    if (height >= 62)
      pd_text_fit(c, tx, y + 47, w - (tx - x) - 10,
                  ready ? "Ready to play" : "ROM not found", ready ? 0x258D5B : muted, muted);
    if (current)
      ring(c, x, y, w, height);
    if (ready)
      hit_add(x, y, w, height, LIB_HIT_GAME, index);
  }
  pd_text_fit(c, x + 3, contentY + BROS_COUNT * (height + GAP) + 1, w - 6,
              shownCount == BROS_COUNT ? "All five adventures detected" : "ROM folder: ~/.local/share/bros-mode/roms/",
              pd_dark ? 0xFFFFFF : 0x30465B, pd_dark ? 0xFFFFFF : 0x30465B);
}

static void draw_games(struct pd_canvas *c) {
  if (view == V_ALL && !*query && !grid && contentH >= 320) {
    draw_bros_cards(c);
    return;
  }
  if (!shownCount) {''')
replace('No Pokemon games found. Put them in roms/ beside PokeDaisy.', 'Add US Mario & Luigi ROMs to ~/.local/share/bros-mode/roms/.')
save()
shutil.copyfile(Path(__file__).with_name("bros_catalog.h"), root / "linux/bros_catalog.h")


