#pragma once
#include <algorithm>
#include <cstdint>
#include <cstring>

// Original pixel-art battle panels. All dimensions are in the companion
// canvas, so the existing HUD scaling and hit rectangles remain authoritative.
namespace PixArt {

constexpr uint32_t focus_border = 0x00FFFF;
constexpr uint32_t focus_inner = 0xFFFFFF;

inline uint32_t mix(uint32_t a, uint32_t b, int k) {
    auto channel = [=](int shift) {
        return uint32_t(((a >> shift & 255) * (256 - k) + (b >> shift & 255) * k) / 256) << shift;
    };
    return channel(16) | channel(8) | channel(0);
}

inline uint32_t gradient(uint32_t tone, int row, int h) {
    const int t = row * 256 / std::max(1, h - 1);
    const uint32_t light = mix(tone, 0xFFFFFF, 105);
    const uint32_t rich = mix(tone, 0x18132B, 30);
    const uint32_t deep = mix(tone, 0x0B1227, 135);
    if (t < 105) return mix(light, rich, t * 256 / 105);
    return mix(rich, deep, (t - 105) * 256 / 151);
}

inline void panel(pd_canvas* c, int x, int y, int w, int h, uint32_t tone, bool selected, int cut = 5) {
    cut = std::min({cut, w / 4, h / 4});
    if (w < 8 || h < 8) return;
    for (int row = 0; row < h; ++row) {
        const int inset = std::max(0, cut - std::min(row, h - 1 - row));
        const int span = w - 2 * inset;
        const int edge = selected ? std::min(3, (span - 2) / 4) : 1;
        pd_fill(c, x + inset, y + row, span, 1, selected ? focus_border : 0x25314A);
        if (row < edge || row >= h - edge) continue;
        pd_fill(c, x + inset + edge, y + row, span - 2 * edge, 1,
                selected ? focus_inner : 0xE0ECF7);
        const int inner = edge + 1;
        if (row < inner || row >= h - inner) continue;
        if (selected) {
            pd_fill(c, x + inset + inner, y + row, span - 2 * inner, 1, 0x10334A);
            if (row <= inner || row >= h - inner - 1) continue;
        }
        const int face = inner + int(selected);
        if (span <= 2 * face) continue;
        pd_fill(c, x + inset + face, y + row, span - 2 * face, 1,
                gradient(tone, row - face, h - 2 * face));
        if (row == face + 1 && span > 2 * (face + 1))
            pd_fill(c, x + inset + face + 1, y + row, span - 2 * (face + 1), 1,
                    mix(tone, 0xFFFFFF, 155));
    }
    // A thin luminous edge and a dark lower lip reinforce the bevel.
    if (!selected) pd_fill(c, x + cut + 2, y + h - 3, w - 2 * cut - 4, 1, mix(tone, 0x111629, 180));
}

inline void label(pd_canvas* c, int x, int y, int w, const char* text,
                  uint32_t ink = 0xFFFFFF, uint32_t shadow = 0x18223B) {
    const int natural = pd_text_width(text);
    if (natural <= w) {
        pd_text(c, x + (w - natural) / 2, y, text, ink, shadow);
    } else {
        const int den = 4;
        int num = 3;
        while (num > 1 && pd_text_mini_width(text, num, den) > w) --num;
        const int width = pd_text_mini_width(text, num, den);
        if (width <= w) pd_text_mini(c, x + (w - width) / 2, y + 2, text, ink, shadow, num, den);
        else pd_text_fit(c, x, y, w, text, ink, shadow);
    }
}

inline void icon(pd_canvas* c, int x, int y, const char* const* rows, int count, int scale,
                 uint32_t dark, uint32_t mid, uint32_t bright) {
    for (int row = 0; row < count; ++row) {
        for (int col = 0; rows[row][col]; ++col) {
            const char p = rows[row][col];
            if (p == '.') continue;
            pd_fill(c, x + col * scale, y + row * scale, scale, scale,
                    p == 'd' ? dark : p == 'm' ? mid : bright);
        }
    }
}

inline void z_crest(pd_canvas* c, int x, int y, int scale) {
    // Custom diamond/lightning emblem, drawn from original pixel shapes.
    static const char* const rows[] = {
        "......dd......", ".....dhhd.....", "....dhhhhd....", "...dhmmmmhd...",
        "..dhmhhhmhd...", ".dhmhhhmmmhhd.", "dhmmmmmmhhhhd.",
        ".dhhmmhhhmmhd.", "..dhhmmmhhhd..", "...dhhhhhd...",
        "....dhhhd.....", ".....dd......."
    };
    icon(c, x, y, rows, 12, scale, 0x754518, 0xE3A82D, 0xFFF5C4);
}

inline void return_arrow(pd_canvas* c, int x, int y, int scale) {
    static const char* const rows[] = {
        "....h.......", "...hh.......", "..hhh.......", ".hhhhhhhh...",
        "hhhhhhhhhh..", ".hhhh...hh..", "..hhh....hh.", "...hh....hh.",
        "....h....hh.", "........hh..", ".....hhhh..."
    };
    icon(c, x, y, rows, 11, scale, 0x163248, 0xB6E6F9, 0xFFFFFF);
}

inline void info(pd_canvas* c, int x, int y, bool selected) {
    pd_round_rect(c, x, y, 15, 15, 7, selected ? focus_border : 0x1D304B);
    pd_round_rect(c, x + 1, y + 1, 13, 13, 6, 0xEBF7FF);
    pd_round_rect(c, x + 2, y + 2, 11, 11, 5, 0x2285CF);
    pd_fill(c, x + 7, y + 4, 1, 1, 0xFFFFFF);
    pd_fill(c, x + 7, y + 7, 1, 4, 0xFFFFFF);
}

inline void spark(pd_canvas* c, int x, int y, uint32_t color) {
    pd_fill(c, x + 3, y, 2, 8, color);
    pd_fill(c, x, y + 3, 8, 2, color);
    pd_fill(c, x + 2, y + 2, 4, 4, color);
}

inline void command_decor(pd_canvas* c, int x, int y, int w, int h, uint32_t tone, bool fight) {
    if (fight && w >= 70) {
        const uint32_t gleam = mix(tone, 0xFFFFFF, 165);
        spark(c, x + 11, y + (h - 8) / 2, gleam);
        spark(c, x + w - 19, y + (h - 8) / 2, gleam);
        for (int i = 0; i < 3; ++i) {
            pd_fill(c, x + 22 + i * 3, y + h / 2 - 4 + i * 2, 8, 1, gleam);
            pd_fill(c, x + w - 30 - i * 3, y + h / 2 - 4 + i * 2, 8, 1, gleam);
        }
    }
}

inline void command_symbol(pd_canvas* c, int x, int y, int id) {
    static const char* const bag[] = {
        "...hhh...", "..hmmmh..", ".hmmmmmh.", ".hmmddmh.", ".hmhhhmh.",
        ".hmmmmmh.", ".hmmmmmh.", ".dhhhhhd.", "........."
    };
    static const char* const run[] = {
        ".hh......", "..hh.....", "...hh....", "....hh...", ".....hh..",
        "....hh...", "...hh....", "..hh.....", ".hh......"
    };
    static const char* const party[] = {
        "..hhh....", ".hmmmh...", ".hmmmh...", "..hhh....", "....hhh..",
        "...hmmmh.", "...hmmmh.", "....hhh..", "........."
    };
    icon(c, x, y, id == 1 ? bag : id == 3 ? run : party, 9, 1,
         0x22354B, 0xB6D9EC, 0xFFFFFF);
}
inline void tag(pd_canvas* c, int x, int y, int w, const char* text, uint32_t tone, int num, int den) {
    pd_round_rect(c, x, y, w, 12, 5, mix(tone, 0x101D32, 170));
    pd_round_rect(c, x + 1, y + 1, w - 2, 10, 4, mix(tone, 0x233B5A, 95));
    const int tw = pd_text_mini_width(text, num, den);
    pd_text_mini(c, x + (w - tw) / 2, y + 1, text, 0xF5FCFF, 0x19243C, num, den);
}

} // namespace PixArt
