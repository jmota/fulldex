"""Fetch and cache supported retail 3DS covers by cartridge title ID, without API credentials."""
from pathlib import Path
import shutil
import sys

root = Path(sys.argv[1])
path = root / 'linux/library.c'
source = path.read_text(encoding='utf-8')

def replace(old, new):
    global source
    if source.count(old) != 1:
        raise RuntimeError(f'Unexpected library source: {old!r}')
    source = source.replace(old, new)

replace('#include "cover_png.h"', '#include "cover_png.h"\n#include "pix_box_art.h"')
replace('  bool coverFit;            // a box (no square icon on SteamGridDB): drawn whole', '  bool coverFit;            // a box (no square icon on SteamGridDB): drawn whole\n  const struct pix_box_art *officialCover; // known retail title, retained by compatible hacks')
# Public cover downloads precede authenticated scraper requests. No API key or
# user curl configuration is passed to the fixed public thumbnail endpoint.
replace('  argv[n++] = "curl";\n  argv[n++] = "-K";\n  argv[n++] = curlConfig;', '  argv[n++] = "curl";\n  argv[n++] = "-q";\n  if (curlConfig[0]) { argv[n++] = "-K"; argv[n++] = curlConfig; }')
replace('/* ---- the worker: covers, then hashes ---- */', '''/* Shared, title-ID-based cache for official retail cover thumbnails. */
static void pix_box_path(const struct pix_box_art *art, char *out, size_t size) {
  snprintf(out, size, "%s/covers/official-%016llX.png", dataDir, (unsigned long long)art->title);
}

static void pix_box_fetch(struct game *g, bool attempted[PIX_BOX_ART_COUNT]) {
  const struct pix_box_art *art = g->officialCover;
  if (!art || SDL_AtomicGet(&g->coverState) == CS_READY)
    return;
  uint32_t *px = malloc((size_t)COVER * COVER * 4);
  if (!px) return;
  char cache[PATH_MAX], tmp[PATH_MAX + 32];
  pix_box_path(art, cache, sizeof cache);
  bool good = cover_png_square(cache, COVER, px, true);
  size_t index = (size_t)(art - pix_box_art_titles);
  if (!good && !attempted[index] && !stopping()) {
    attempted[index] = true;
    char encoded[384], url[512];
    url_encode(art->filename, encoded, sizeof encoded);
    snprintf(url, sizeof url, "%s%s", PIX_BOX_ART_URL, encoded);
    snprintf(tmp, sizeof tmp, "%s.tmp-%ld", cache, (long)getpid());
    const char *args[] = {"-fsSL", "--proto", "=https", "--proto-redir", "=https",
                         "--connect-timeout", "8", "--max-time", "30", "--max-filesize", "8000000",
                         "-o", tmp, url, NULL};
    if (!curl_run(args, NULL) && cover_png_square(tmp, COVER, px, true)) {
      // Only a successfully decoded PNG becomes the shared cache; a failed download is retried next launch.
      good = !rename(tmp, cache);
      if (!good) good = cover_png_square(cache, COVER, px, true);
    }
    remove(tmp);
    if (good) fprintf(stderr, "[pix] Official cover cached: %016llX\\n", (unsigned long long)art->title);
  }
  if (good) {
    g->coverFit = true;
    g->coverPx = px;
    SDL_MemoryBarrierRelease();
    SDL_AtomicSet(&g->coverState, CS_READY);
  } else {
    free(px);
    if (!g->coverPath[0]) SDL_AtomicSet(&g->coverState, CS_NONE);
  }
}

/* ---- the worker: covers, then hashes ---- */''')
replace('  for (int i = 0; i < gameCount && !stopping(); i++) {\n    struct game *g = &games[i];\n    // DS carts run to 512 MB', '''  curlConfig[0] = 0; // no credentials for the public box-art pass
  bool attempted[PIX_BOX_ART_COUNT] = {false};
  for (int i = 0; i < gameCount && !stopping(); ++i)
    pix_box_fetch(&games[i], attempted);
  for (int i = 0; i < gameCount && !stopping(); i++) {
    struct game *g = &games[i];
    // DS carts run to 512 MB''')
replace('    cover_guess(g);\n    char box[PATH_MAX + 8];', '''    cover_guess(g);
    if (g->console == C_3DS) {
      g->officialCover = pix_box_art_for(n3ds_title_id(g->path));
      if (g->officialCover && !g->coverPath[0]) {
        char official[PATH_MAX];
        pix_box_path(g->officialCover, official, sizeof official);
        if (is_png(official)) {
          snprintf(g->coverPath, sizeof g->coverPath, "%s", official);
          g->coverFit = true;
        }
      }
    }
    char box[PATH_MAX + 8];''')
replace('static bool ss_cover_wanted(const struct game *g) {', '''static bool ss_cover_wanted(const struct game *g) {
  if (g->officialCover && SDL_AtomicGet((SDL_atomic_t *)&g->coverState) == CS_READY)
    return false;''')
path.write_text(source, encoding='utf-8')
shutil.copyfile(Path(__file__).with_name('box_art.h'), root / 'linux/pix_box_art.h')
