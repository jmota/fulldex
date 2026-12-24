#include "touch_content.h"
#include <cassert>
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
}
