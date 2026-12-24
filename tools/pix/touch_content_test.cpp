#include "touch_content.h"
#include <cassert>
#include <algorithm>
#include <vector>
int main() {
    std::vector<uint32_t> frame(720 * 240, 0xff222222);
    assert(pix_touch_content(frame.data(),720,240)==0);
    for (int y=0;y<240;++y) for (int x=0;x<400;++x) frame[y*720+x]=0xffffffff;
    assert(pix_touch_content(frame.data(),720,240)==0);
    for (int y=60;y<90;++y) for(int x=430;x<690;++x) frame[y*720+x]=0xffeeeeee;
    for (int y=130;y<160;++y) for(int x=430;x<690;++x) frame[y*720+x]=0xffeeeeee;
    assert(pix_touch_content(frame.data(),720,240)==(PIX_TOUCH_VISIBLE|PIX_TOUCH_CHOICES));
    assert(pix_touch_content(frame.data(),720,200)==0);
    const PixPoint markers[] = {
        {159,27,34,153,255}, {147,32,85,187,255}, {153,32,85,187,255}, {161,33,85,187,255},
        {11,222,255,255,255}, {4,221,107,190,255}, {17,222,189,227,255},
        {23,222,107,190,255}, {32,221,254,247,240}, {35,230,255,255,255},
        {15,231,231,247,255}, {0,231,74,182,255}
    };
    for (const auto& p: markers)
        frame[p.y*720+400+p.x]=0xff000000u | (p.r<<16) | (p.g<<8) | p.b;
    assert(pix_touch_content(frame.data(),720,240)&PIX_TOUCH_MOVE_LIST);
    frame[27*720+559]=0;
    frame[32*720+547]=0;
    assert(!(pix_touch_content(frame.data(),720,240)&PIX_TOUCH_MOVE_LIST));
    std::fill(frame.begin(),frame.end(),0xff222222);
    const PixPoint idle[] = {
        {59,0,160,168,250}, {53,1,163,154,253}, {275,1,158,158,255}, {260,2,173,189,255},
        {56,238,134,150,241}, {50,238,124,132,239}, {277,239,123,164,247}, {268,239,140,165,255},
        {131,135,222,246,197}, {186,101,231,239,222}
    };
    for (const auto& p: idle)
        frame[p.y*720+400+p.x]=0xff000000u | (p.r<<16) | (p.g<<8) | p.b;
    assert(pix_touch_content(frame.data(),720,240)&PIX_TOUCH_IDLE);
    assert(!(pix_touch_content(frame.data(),720,240)&PIX_TOUCH_CHOICES));
    std::fill(frame.begin(),frame.end(),0xff222222);
    for (int y=180;y<220;++y) for(int x=500;x<720;++x) frame[y*720+x]=0xffffdc38;
    assert(pix_touch_content(frame.data(),720,240)&PIX_TOUCH_Z_SPECIAL);
}
