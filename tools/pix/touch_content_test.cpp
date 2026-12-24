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
}
