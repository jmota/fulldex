#include "box_art.h"
#include <assert.h>
#include <string.h>

int main(void) {
    assert(PIX_BOX_ART_COUNT == 8);
    for (size_t i = 0; i < PIX_BOX_ART_COUNT; ++i) {
        const struct pix_box_art *art = pix_box_art_for(pix_box_art_titles[i].title);
        assert(art == &pix_box_art_titles[i]);
        assert(strstr(art->filename, " (USA)") && strstr(art->filename, ".png"));
    }
    assert(!strcmp(pix_box_art_for(UINT64_C(0x00040000001B5000))->filename,
                   "Pokemon Ultra Sun (USA) (En,Ja,Fr,De,Es,It,Zh,Ko).png"));
    assert(pix_box_art_for(UINT64_C(0x000400000E4C3100)) == pix_box_art_for(UINT64_C(0x0004000000055D00)));
    assert(pix_box_art_for(UINT64_C(0x000400000E4C3200)) == pix_box_art_for(UINT64_C(0x0004000000055E00)));
    assert(!pix_box_art_for(0) && !pix_box_art_for(UINT64_C(0x0004000E001B5000)));
    return 0;
}
