#pragma once
#include <cstdint>
#include <cstring>

// A compact, integer-grid 5x7 font. Unlike scaled Pixel Operator glyphs,
// each lit cell occupies exactly one canvas pixel at every HUD scale.
namespace PixFont {
struct Glyph { uint8_t rows[7]; };
inline Glyph glyph(char c) {
    switch (c) {
    case 'A': return {{14,17,17,31,17,17,17}};
    case 'B': return {{30,17,17,30,17,17,30}};
    case 'C': return {{14,17,16,16,16,17,14}};
    case 'D': return {{30,17,17,17,17,17,30}};
    case 'E': return {{31,16,16,30,16,16,31}};
    case 'F': return {{31,16,16,30,16,16,16}};
    case 'G': return {{14,17,16,23,17,17,14}};
    case 'H': return {{17,17,17,31,17,17,17}};
    case 'I': return {{7,2,2,2,2,2,7}};
    case 'J': return {{7,2,2,2,18,18,12}};
    case 'K': return {{17,18,20,24,20,18,17}};
    case 'L': return {{16,16,16,16,16,16,31}};
    case 'M': return {{17,27,21,21,17,17,17}};
    case 'N': return {{17,25,25,21,19,19,17}};
    case 'O': return {{14,17,17,17,17,17,14}};
    case 'P': return {{30,17,17,30,16,16,16}};
    case 'Q': return {{14,17,17,17,21,18,13}};
    case 'R': return {{30,17,17,30,20,18,17}};
    case 'S': return {{15,16,16,14,1,1,30}};
    case 'T': return {{31,4,4,4,4,4,4}};
    case 'U': return {{17,17,17,17,17,17,14}};
    case 'V': return {{17,17,17,17,17,10,4}};
    case 'W': return {{17,17,17,21,21,27,17}};
    case 'X': return {{17,17,10,4,10,17,17}};
    case 'Y': return {{17,17,10,4,4,4,4}};
    case 'Z': return {{31,1,2,4,8,16,31}};
    case 'a': return {{0,0,14,1,15,17,15}};
    case 'b': return {{16,16,22,25,17,17,30}};
    case 'c': return {{0,0,14,17,16,17,14}};
    case 'd': return {{1,1,13,19,17,17,15}};
    case 'e': return {{0,0,14,17,31,16,14}};
    case 'f': return {{6,9,8,28,8,8,8}};
    case 'g': return {{0,14,17,17,15,1,14}};
    case 'h': return {{16,16,22,25,17,17,17}};
    case 'i': return {{2,0,6,2,2,2,7}};
    case 'j': return {{2,0,6,2,2,18,12}};
    case 'k': return {{16,16,18,20,24,20,18}};
    case 'l': return {{6,2,2,2,2,2,7}};
    case 'm': return {{0,0,26,21,21,21,21}};
    case 'n': return {{0,0,22,25,17,17,17}};
    case 'o': return {{0,0,14,17,17,17,14}};
    case 'p': return {{0,30,17,17,30,16,16}};
    case 'q': return {{0,15,17,17,15,1,1}};
    case 'r': return {{0,0,22,25,16,16,16}};
    case 's': return {{0,0,15,16,14,1,30}};
    case 't': return {{8,8,28,8,8,9,6}};
    case 'u': return {{0,0,17,17,17,19,13}};
    case 'v': return {{0,0,17,17,17,10,4}};
    case 'w': return {{0,0,17,17,21,21,10}};
    case 'x': return {{0,0,17,10,4,10,17}};
    case 'y': return {{0,17,17,17,15,1,14}};
    case 'z': return {{0,0,31,2,4,8,31}};
    case '0': return {{14,17,19,21,25,17,14}};
    case '1': return {{2,6,2,2,2,2,7}};
    case '2': return {{14,17,1,2,4,8,31}};
    case '3': return {{30,1,1,14,1,1,30}};
    case '4': return {{2,6,10,18,31,2,2}};
    case '5': return {{31,16,16,30,1,1,30}};
    case '6': return {{14,16,16,30,17,17,14}};
    case '7': return {{31,1,2,4,8,8,8}};
    case '8': return {{14,17,17,14,17,17,14}};
    case '9': return {{14,17,17,15,1,1,14}};
    case '/': return {{1,1,2,4,8,16,16}};
    case '-': return {{0,0,0,31,0,0,0}};
    case '+': return {{0,4,4,31,4,4,0}};
    case '.': return {{0,0,0,0,0,0,1}};
    case ',': return {{0,0,0,0,0,2,4}};
    case ':': return {{0,0,1,0,0,1,0}};
    case '\'': return {{2,2,4,0,0,0,0}};
    case '!': return {{1,1,1,1,1,0,1}};
    case '%': return {{25,25,2,4,8,19,19}};
    case '?': return {{14,17,1,2,4,0,4}};
    case '&': return {{12,18,20,8,21,18,13}};
    case '(': return {{1,2,4,4,4,2,1}};
    case ')': return {{4,2,1,1,1,2,4}};
    case ' ': return {{0,0,0,0,0,0,0}};
    default: return {{14,17,1,2,4,0,4}};
    }
}
inline bool supported(const char* text) {
    if (!text) return false;
    for (; *text; ++text) {
        const unsigned char c = static_cast<unsigned char>(*text);
        if (!(c >= 'A' && c <= 'Z') && !(c >= 'a' && c <= 'z') &&
            !(c >= '0' && c <= '9') && !std::strchr(" /-+.,:'!?%&()", c)) return false;
    }
    return true;
}
struct Span { int first, width; };
inline Span span(Glyph g) {
    int first = 5, last = -1;
    for (int col=0; col<5; ++col)
        for (uint8_t row : g.rows)
            if (row & (1u << (4-col))) {
                if (col < first) first = col;
                if (col > last) last = col;
            }
    return last < 0 ? Span{0,3} : Span{first,last-first+1};
}
inline int width(const char* text) {
    int w = 0;
    if (!text) return 0;
    for (; *text; ++text) w += span(glyph(*text)).width + 1;
    return w ? w - 1 : 0;
}
inline void draw_glyph(pd_canvas* c, int x, int y, Glyph g, Span s, uint32_t ink) {
    for (int row=0; row<7; ++row)
        for (int col=0; col<s.width; ++col)
            if (g.rows[row] & (1u << (4-s.first-col))) pd_fill(c,x+col,y+row,1,1,ink);
}
inline void draw(pd_canvas* c, int x, int y, const char* text, uint32_t ink, uint32_t shadow) {
    if (!text) return;
    int at=x;
    for (const char* p=text; *p; ++p) {
        const Glyph g=glyph(*p);
        const Span s=span(g);
        if (shadow) draw_glyph(c,at+1,y+1,g,s,shadow);
        draw_glyph(c,at,y,g,s,ink);
        at+=s.width+1;
    }
}
inline void fit(pd_canvas* c, int x, int y, int room, const char* text, uint32_t ink, uint32_t shadow) {
    if (!text || room <= 0) return;
    if (!supported(text)) {
        pd_text_fit(c,x,y-3,room,text,ink,shadow);
        return;
    }
    if (width(text)<=room) { draw(c,x,y,text,ink,shadow); return; }
    char clipped[96] = {};
    int at=0, used=0;
    constexpr int ellipsisWidth=5;
    for (; text[at] && at<91; ++at) {
        const int advance=span(glyph(text[at])).width+1;
        if (used+advance+ellipsisWidth>room) break;
        clipped[at]=text[at];
        used+=advance;
    }
    if (room>=ellipsisWidth) std::memcpy(clipped+at,"...",4);
    draw(c,x,y,clipped,ink,shadow);
}
} // namespace PixFont
