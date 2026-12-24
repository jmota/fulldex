#pragma once
#include <stdint.h>

// The Azahar frame contains the 400-pixel top and 320-pixel touch screen
// side by side. Inspect only the previous frame's touch region.
enum { PIX_TOUCH_VISIBLE = 1, PIX_TOUCH_CHOICES = 2 };

static inline int pix_touch_content(const uint32_t *pixels, int width, int height) {
    if (!pixels || width < 720 || height < 240 ||
        (int64_t)width * 240 != (int64_t)height * 720)
        return 0;
    const int left = width * 5 / 9;
    const int bottomWidth = width - left;
    int colorful = 0, bright = 0, bands = 0, inBand = 0;
    for (int y = 0; y < 24; ++y) {
        int rowBright = 0;
        for (int x = 0; x < 32; ++x) {
            uint32_t p = pixels[(int64_t)((y * 2 + 1) * height / 48) * width
                + left + (x * 2 + 1) * bottomWidth / 64];
            int r = (p >> 16) & 255, g = (p >> 8) & 255, b = p & 255;
            int max = r > g ? r : g;
            if (b > max) max = b;
            int min = r < g ? r : g;
            if (b < min) min = b;
            if (max >= 100 && max - min >= 32) ++colorful;
            if (min >= 170) { ++bright; ++rowBright; }
        }
        int band = rowBright >= 12;
        if (band && !inBand) ++bands;
        inBand = band;
    }
    int flags = colorful >= 40 || bright >= 32 ? PIX_TOUCH_VISIBLE : 0;
    if (bands >= 2 && bright >= 32) flags |= PIX_TOUCH_CHOICES;
    return flags;
}
