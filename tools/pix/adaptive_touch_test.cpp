#include "adaptive_touch.h"
#include <cassert>

int main() {
    PixAdaptiveTouch touch;
    assert(!touch.update(false, false, 0));
    assert(touch.update(true, false, 100));
    assert(touch.update(false, false, 200));
    assert(touch.update(true, false, 300));
    assert(touch.update(false, true, 1000));
    assert(!touch.update(false, false, 1001));
    assert(touch.update(true, false, 1100));
    touch.hide();
    assert(!touch.update(true, false, 1200));
    assert(!touch.update(false, false, 1300));
    assert(!touch.update(true, false, 1400));
    assert(!touch.update(false, false, 1800));
    assert(touch.update(true, false, 1900));
    touch.reset();
    assert(!touch.update(false, false, 0));
}
