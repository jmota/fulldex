#ifndef BROS_CATALOG_H
#define BROS_CATALOG_H
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#define BROS_COUNT 5

static inline const char *bros_catalog_name(int slot) {
    static const char *const names[BROS_COUNT] = {
        "Mario & Luigi: Dream Team",
        "Mario & Luigi: Paper Jam",
        "Mario & Luigi: Superstar Saga + Bowser's Minions",
        "Mario & Luigi: Bowser's Inside Story + Bowser Jr.'s Journey",
        "Mario & Luigi: Partners in Time"
    };
    return slot >= 0 && slot < BROS_COUNT ? names[slot] : "";
}

static inline uint32_t bros_read_le32(const unsigned char *p) {
    return (uint32_t)p[0] | (uint32_t)p[1] << 8 |
           (uint32_t)p[2] << 16 | (uint32_t)p[3] << 24;
}

static inline int bros_catalog_slot(const char *path) {
    unsigned char header[512];
    FILE *file = fopen(path, "rb");
    if (!file)
        return -1;
    int ok = fread(header, 1, sizeof header, file) == sizeof header;
    if (ok && !memcmp(header, "MARIO&LUIGI2", 12) &&
        !memcmp(header + 0x0c, "ARMP", 4) && header[0x1e] == 0) {
        fclose(file);
        return 4;
    }
    if (ok && !memcmp(header + 0x100, "NCSD", 4)) {
        uint32_t offset = bros_read_le32(header + 0x120);
        ok = offset && offset <= 0x3fffff &&
             !fseek(file, (long)offset * 512, SEEK_SET) &&
             fread(header, 1, sizeof header, file) == sizeof header;
    }
    fclose(file);
    if (!ok || memcmp(header + 0x100, "NCCH", 4) ||
        bros_read_le32(header + 0x11c) != 0x00040000)
        return -1;
    switch (bros_read_le32(header + 0x118)) {
    case 0x000d5a00: return 0;
    case 0x00132700: return 1;
    case 0x001b8f00: return 2;
    case 0x001d1500: return 3;
    default: return -1;
    }
}
#endif
