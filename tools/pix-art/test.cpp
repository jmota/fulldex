#include <cassert>
#include <cstdint>
#include <vector>

struct pd_canvas {
    int w, h;
    uint32_t* px;
};

void pd_fill(pd_canvas* c, int x, int y, int w, int h, uint32_t color) {
    assert(x >= 0 && y >= 0 && w >= 0 && h >= 0);
    assert(x + w <= c->w && y + h <= c->h);
    for (int row = y; row < y + h; ++row)
        for (int col = x; col < x + w; ++col) c->px[row*c->w+col] = color;
}
void pd_round_rect(pd_canvas* c, int x, int y, int w, int h, int, uint32_t color) {
    pd_fill(c,x,y,w,h,color);
}
int pd_text_width(const char*) { return 20; }
int pd_text_mini_width(const char*, int, int) { return 15; }
void pd_text(pd_canvas*,int,int,const char*,uint32_t,uint32_t) {}
void pd_text_mini(pd_canvas*,int,int,const char*,uint32_t,uint32_t,int,int) {}
void pd_text_fit(pd_canvas*,int,int,int,const char*,uint32_t,uint32_t) {}

#include "battle_art.h"
#include "pixel_font.h"
#include "battle_scale.h"

int main() {
    // All slider steps keep scaled pixels and hit boxes aligned, including odd canvas dimensions.
    for (int index = 0; index < PixBattleScale::count; ++index) {
        const int scale = PixBattleScale::percent(index);
        const int physical = 641;
        const int logical = PixBattleScale::logical_size(physical, scale);
        const int left = logical - 150, right = logical - 6;
        const int a = PixBattleScale::edge(left, physical, logical, scale);
        const int b = PixBattleScale::edge(right, physical, logical, scale);
        for (int x = 0; x < physical; ++x) {
            const int source = PixBattleScale::source_at(x, physical, logical, scale);
            assert(source >= 0 && source < logical);
            assert((source >= left && source < right) == (x >= a && x < b));
        }
    }
    assert(PixBattleScale::percent(PixBattleScale::default_index) == 120);
    assert(PixBattleScale::fitted(160, 320, 200, 240, 140) == 133);
    constexpr int width = 200, height = 180;
    std::vector<uint32_t> pixels(width*height,0);
    pd_canvas canvas{width,height,pixels.data()};
    PixArt::panel(&canvas,40,20,140,30,0x3478AA,true);
    assert(pixels[20*width+40] == 0);
    assert(pixels[20*width+110] == PixArt::focus_border);
    assert(pixels[21*width+110] == PixArt::focus_border);
    assert(pixels[22*width+110] == PixArt::focus_border);
    assert(pixels[23*width+110] == PixArt::focus_inner);
    assert(pixels[24*width+110] == 0x10334A);
    assert(pixels[26*width+110] != pixels[43*width+110]);
    assert(pixels[19*width+110] == 0 && pixels[50*width+110] == 0);
    PixArt::panel(&canvas,5,55,46,125,0xE9B52D,false);
    PixArt::z_crest(&canvas,14,85,2);
    PixArt::info(&canvas,55,60,false);
    PixArt::return_arrow(&canvas,60,100,1);
    PixArt::command_symbol(&canvas,80,60,1);
    PixArt::command_symbol(&canvas,100,60,2);
    PixArt::command_symbol(&canvas,120,60,3);
    assert(PixArt::gradient(0xD5A52A,0,25) != PixArt::gradient(0xD5A52A,24,25));
    assert(PixFont::width("Fighting") > 24);
    assert(PixFont::width("Fighting") + PixFont::width("0.5X") + PixFont::width("PP 15/15") + 18 <= 122);
    assert(PixFont::supported("Double Kick"));
    assert(!PixFont::supported("Pok\xc3\xa9mon"));
    std::fill(pixels.begin(), pixels.end(), 0);
    PixFont::draw(&canvas,10,10,"PP 15/15",0xffffff,0x112233);
    assert(pixels[10*width+10] == 0xffffff);
    for(int row=0;row<height;++row)
        for(int col=0;col<width;++col)
            if (pixels[row*width+col] != 0)
                assert(row>=10 && row<=17 && col>=10 && col<=10+PixFont::width("PP 15/15"));
    PixFont::fit(&canvas,10,30,30,"An extremely long move name",0xffffff,0x112233);
    for(int row=30;row<38;++row)
        for(int col=41;col<width;++col) assert(pixels[row*width+col] == 0);
}
