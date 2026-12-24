#pragma once
#include <stdint.h>

// The Azahar frame contains the 400-pixel top and 320-pixel touch screen
// side by side. Inspect only the previous frame's touch region.
enum { PIX_TOUCH_VISIBLE = 1, PIX_TOUCH_CHOICES = 2, PIX_TOUCH_MOVE_LIST = 4 };

typedef struct { int x, y, r, g, b; } PixPoint;

static inline int pix_matching_points(const uint32_t *pixels, int width, int height,
                                      const PixPoint *points, int count, int dy) {
    int matches = 0;
    for (int i = 0; i < count; ++i) {
        const PixPoint p = points[i];
        const int x = (400 + p.x) * width / 720, y = (p.y + dy) * height / 240;
        const uint32_t color = pixels[(int64_t)y * width + x];
        const int r = (int)((color >> 16) & 255) - p.r;
        const int g = (int)((color >> 8) & 255) - p.g;
        const int b = (int)(color & 255) - p.b;
        if (r >= -36 && r <= 36 && g >= -36 && g <= 36 && b >= -36 && b <= 36)
            ++matches;
    }
    return matches;
}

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
    // FullDex's open-source Ultra Sun add-on identifies the native move list
    // from its blue information icon and the back tab. Requiring both avoids
    // cropping the game's Z-Move warning or information pages.
    static const PixPoint info[] = {
        {159,77,34,153,255}, {147,82,85,187,255}, {153,82,85,187,255}, {161,83,85,187,255}
    };
    static const PixPoint back[] = {
        {11,222,255,255,255}, {4,221,107,190,255}, {17,222,189,227,255},
        {23,222,107,190,255}, {32,221,254,247,240}, {35,230,255,255,255},
        {15,231,231,247,255}, {0,231,74,182,255}
    };
    if (pix_matching_points(pixels,width,height,info,4,-50) >= 3 &&
        pix_matching_points(pixels,width,height,back,8,0) >= 6)
        flags |= PIX_TOUCH_MOVE_LIST | PIX_TOUCH_VISIBLE;
    return flags;
}
