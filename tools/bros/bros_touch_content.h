#pragma once
#include <stdint.h>

// Examine the actual native lower-screen region. A small fast-forward badge
// on black should not shrink the main display. -1 means no valid frame yet.
static inline int bros_touch_content(const uint32_t *pixels, int width, int height) {
    if (!pixels || width < 720 || height < 240 ||
        (int64_t)width * 240 != (int64_t)height * 720) return -1;
    const int left = width * 5 / 9, lowerWidth = width - left;
    int lit = 0, strong = 0, outsideBadge = 0;
    for (int y = 0; y < 24; ++y)
        for (int x = 0; x < 32; ++x) {
            uint32_t pixel = pixels[(int64_t)((2*y + 1)*height/48)*width +
                                    left + (2*x + 1)*lowerWidth/64];
            int r = (pixel >> 16) & 255, g = (pixel >> 8) & 255, b = pixel & 255;
            int hi = r > g ? r : g;
            if (b > hi) hi = b;
            int lo = r < g ? r : g;
            if (b < lo) lo = b;
            if (hi >= 40) { ++lit; if (x < 24 || y >= 8) ++outsideBadge; }
            if (hi >= 95 && (hi - lo >= 25 || lo >= 125)) ++strong;
        }
    return outsideBadge >= 10 && (lit >= 55 || strong >= 26);
}

