#pragma once
#include <stddef.h>
#include <stdint.h>

/* The supported 3DS title IDs mirror n3ds_title() in PokeDaisy. The X/Y Legacy
 * IDs map to the same retail covers as their respective base games. */
struct pix_box_art {
    uint64_t title;
    const char *filename;
};
static const struct pix_box_art pix_box_art_titles[] = {
    {UINT64_C(0x0004000000055D00), "Pokemon X (USA).png"},
    {UINT64_C(0x0004000000055E00), "Pokemon Y (USA).png"},
    {UINT64_C(0x000400000011C400), "Pokemon Omega Ruby (USA).png"},
    {UINT64_C(0x000400000011C500), "Pokemon Alpha Sapphire (USA).png"},
    {UINT64_C(0x0004000000164800), "Pokemon Sun (USA) (En,Ja,Fr,De,Es,It,Zh,Ko).png"},
    {UINT64_C(0x0004000000175E00), "Pokemon Moon (USA) (En,Ja,Fr,De,Es,It,Zh,Ko).png"},
    {UINT64_C(0x00040000001B5000), "Pokemon Ultra Sun (USA) (En,Ja,Fr,De,Es,It,Zh,Ko).png"},
    {UINT64_C(0x00040000001B5100), "Pokemon Ultra Moon (USA) (En,Ja,Fr,De,Es,It,Zh,Ko).png"},
};
#define PIX_BOX_ART_COUNT (sizeof pix_box_art_titles / sizeof *pix_box_art_titles)
#define PIX_BOX_ART_URL "https://raw.githubusercontent.com/libretro-thumbnails/Nintendo_-_Nintendo_3DS/a1e242aca9d194ba7c168e38e14c637ff206189f/Named_Boxarts/"

static inline const struct pix_box_art *pix_box_art_for(uint64_t title) {
    if (title == UINT64_C(0x000400000E4C3100)) title = pix_box_art_titles[0].title;
    if (title == UINT64_C(0x000400000E4C3200)) title = pix_box_art_titles[1].title;
    for (size_t i = 0; i < PIX_BOX_ART_COUNT; ++i)
        if (pix_box_art_titles[i].title == title) return &pix_box_art_titles[i];
    return NULL;
}
