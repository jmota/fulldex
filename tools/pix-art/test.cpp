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

int main() {
    constexpr int width = 200, height = 180;
    std::vector<uint32_t> pixels(width*height,0);
    pd_canvas canvas{width,height,pixels.data()};
    PixArt::panel(&canvas,40,20,140,30,0x3478AA,true);
    assert(pixels[20*width+40] == 0);
    assert(pixels[20*width+110] == 0xFFBE38);
    assert(pixels[24*width+110] != pixels[43*width+110]);
    assert(pixels[19*width+110] == 0 && pixels[50*width+110] == 0);
    PixArt::panel(&canvas,5,55,46,125,0xE9B52D,false);
    PixArt::z_crest(&canvas,14,85,2);
    PixArt::info(&canvas,55,60,false);
    PixArt::return_arrow(&canvas,60,100,1);
    PixArt::command_symbol(&canvas,80,60,1);
    PixArt::command_symbol(&canvas,100,60,2);
    PixArt::command_symbol(&canvas,120,60,3);
    assert(PixArt::gradient(0xD5A52A,0,25) != PixArt::gradient(0xD5A52A,24,25));
}
