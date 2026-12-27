#include "bros_hammer_detector.h"
#include <cassert>
#include <cstdio>

int main() {
    BrosHammerDetector detector;
    uint32_t object[0xB8 / 4]{};
    assert(!detector.update(object, false));
    object[0] = 0x00484C44;
    object[8 / 4] = 0x30B6D498;
    object[0x10 / 4] = 0x300D5240;
    object[0xA0 / 4] = 1;
    object[0xB0 / 4] = 0x010005AA;
    object[0x98 / 4] = 0x101;
    for (uint32_t timer = 0; timer < 55; ++timer) {
        object[0xA8 / 4] = object[0xAC / 4] = timer;
        assert(!detector.update(object, true));
    }
    object[0x98 / 4] = 0x01000101;
    object[0xA8 / 4] = object[0xAC / 4] = 55;
    assert(detector.update(object, true));
    assert(!detector.update(object, true));
    assert(!detector.update(object, false));
    object[8 / 4] = 0x30B6D3F0;
    assert(detector.update(object, true));
    assert(!detector.update(object, true));
    object[0xB0 / 4] = 0xffffffff;
    assert(!detector.update(object, true));
    puts("PASS: trigger, alternate target, duplicate suppression, early timers and invalid state");
}
