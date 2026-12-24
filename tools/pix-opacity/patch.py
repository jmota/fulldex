"""Add saved opacity controls to the Pix SDL frontend without changing core ABI."""
from pathlib import Path
import sys

path = Path(sys.argv[1]) / "linux/main.c"
source = path.read_text(encoding="utf-8")

def replace(old, new):
    global source
    if source.count(old) != 1:
        raise RuntimeError(f"Unexpected SDL host source: {old!r}")
    source = source.replace(old, new)

replace("FRONT_SINGLE_SCREEN, FRONT_SWAP_SCREENS, FRONT_CLOSE, FRONT_COUNT",
        "FRONT_SINGLE_SCREEN, FRONT_SWAP_SCREENS, FRONT_CLOSE, FRONT_PIX_OPACITY, FRONT_COUNT")
replace("  int volume;      // GAME VOLUME:",
        "  int pixOpacity;  // native floating touch panel, 17..100 percent\n  int volume;      // GAME VOLUME:")
replace("  .volume = 100,", "  .volume = 100,\n  .pixOpacity = 100,")
replace('    if (sscanf(line, "mute=%d", &v) == 1)',
        '''    if (sscanf(line, "pix_touch_opacity=%d", &v) == 1 && v >= 17 && v <= 100)
      hostSet.pixOpacity = v;
    if (sscanf(line, "mute=%d", &v) == 1)''')
replace('  fprintf(f, "maximized=%d\\n", hostSet.maximized);',
        '''  fprintf(f, "maximized=%d\\n", hostSet.maximized);
  fprintf(f, "pix_touch_opacity=%d\\n", hostSet.pixOpacity);''')
replace('[FRONT_SWAP_SCREENS] = "SWAP SCREENS",  [FRONT_CLOSE] = "CLOSE GAME",',
        '[FRONT_SWAP_SCREENS] = "SWAP SCREENS",  [FRONT_CLOSE] = "CLOSE GAME",\n        [FRONT_PIX_OPACITY] = "TOUCH OPACITY",')
replace('[FRONT_SWAP_SCREENS] = "SCREEN",        [FRONT_CLOSE] = "END",',
        '[FRONT_SWAP_SCREENS] = "SCREEN",        [FRONT_CLOSE] = "END",\n        [FRONT_PIX_OPACITY] = "SCREEN",')
replace("""    for (size_t i = 0; i < sizeof base / sizeof *base; i++)
      frontMap[frontMapCount++] = base[i];""",
        """    for (size_t i = 0; i < sizeof base / sizeof *base; i++)
      if (!(coreIsN3ds && base[i] == FRONT_REWIND))
        frontMap[frontMapCount++] = base[i];
    if (coreIsN3ds && frontMapCount < PD_FRONT_ROWS_MAX)
      frontMap[frontMapCount++] = FRONT_PIX_OPACITY;""")
replace("""      else if (id == FRONT_CLOSE)
        snprintf(f->value[i], 24, "%s", frontCloseUntil""",
        """      else if (id == FRONT_PIX_OPACITY) {
        char bar[9] = "--------";
        const int filled = (hostSet.pixOpacity * 8 + 50) / 100;
        for (int n = 0; n < filled; ++n) bar[n] = '#';
        snprintf(f->value[i], 24, "%d%% [%s]", hostSet.pixOpacity, bar);
      }
      else if (id == FRONT_CLOSE)
        snprintf(f->value[i], 24, "%s", frontCloseUntil""")
replace("      case FRONT_CLOSE: //",
        """      case FRONT_PIX_OPACITY: {
        static const int levels[] = {100, 83, 67, 50, 33, 17};
        const int count = (int)(sizeof levels / sizeof levels[0]);
        int next = 0;
        for (int i = 0; i < count; ++i)
          if (hostSet.pixOpacity == levels[i]) { next = (i + 1) % count; break; }
        hostSet.pixOpacity = levels[next];
        host_save();
        break;
      }
      case FRONT_CLOSE: //""")
replace("""    if (screensMsg.at[i].frame) {
      const float ring""",
        """    const bool translucent = coreIsN3ds && screensMsg.at[i].frame &&
        screensMsg.at[i].sx > 0.5f && hostSet.pixOpacity < 100;
    if (screensMsg.at[i].frame && !translucent) {
      const float ring""")
replace("""    SDL_RenderCopyF(renderer, frameTexture, &src, &dst);
  }
  if (screensMsg.dim > 0)""",
        """    if (translucent) {
      SDL_SetTextureBlendMode(frameTexture, SDL_BLENDMODE_BLEND);
      SDL_SetTextureAlphaMod(frameTexture, (Uint8)((hostSet.pixOpacity * 255 + 50) / 100));
    }
    SDL_RenderCopyF(renderer, frameTexture, &src, &dst);
    if (translucent) {
      SDL_SetTextureAlphaMod(frameTexture, 255);
      SDL_SetTextureBlendMode(frameTexture, SDL_BLENDMODE_NONE);
    }
  }
  if (screensMsg.dim > 0)""")
path.write_text(source, encoding="utf-8")
