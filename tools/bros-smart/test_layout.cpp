#include "bros_layout.h"
#include "bros_touch_content.h"
#include <cassert>
#include <cstdio>
#include <vector>

static void inside(const BrosRect& r, int w, int h) {
    assert(r.x >= 0 && r.y >= 0 && r.w >= 0 && r.h >= 0);
    assert(r.x + r.w <= w && r.y + r.h <= h);
}
static void aspect(const BrosRect& r, double ratio) {
    if (r.w && r.h) assert(std::abs(r.w - ratio * r.h) < 3);
}
int main() {
    // A mostly black lower screen with a small fast-forward badge stays hidden.
    std::vector<uint32_t> pixels(720 * 240, 0xff000000);
    for (int y = 0; y < 240; ++y)
        for (int x = 0; x < 400; ++x) pixels[y * 720 + x] = 0xffdf4c33;
    assert(bros_touch_content(pixels.data(), 720, 240) == 0);
    for (int y = 8; y < 78; ++y)
        for (int x = 646; x < 716; ++x) pixels[y * 720 + x] = 0xff0088ff;
    assert(bros_touch_content(pixels.data(), 720, 240) == 0);
    for (int y = 24; y < 216; ++y)
        for (int x = 420; x < 690; ++x) pixels[y * 720 + x] = 0xffc8f2dc;
    assert(bros_touch_content(pixels.data(), 720, 240) == 1);
    assert(bros_touch_content(nullptr, 720, 240) == -1);

    for (auto title : {BrosTitle::DreamTeam, BrosTitle::PaperJam, BrosTitle::SuperstarSaga}) {
        BrosTouchState state;
        state.sync(bros_mode(0, false), false);
        auto p = bros_arrange(1280, 800, title, state);
        assert(p.top.w == 1280 && p.top.h == 768 && p.touch.w == 0);
        state.toggle(); // R2 reveals touch even with an idle screen.
        p = bros_arrange(1280, 800, title, state);
        assert(p.floating && p.touch.w == 320 && p.top.w == 1280 && p.top.h == 768);
        assert(p.touch.x + p.touch.w <= p.top.x + p.top.w);
        assert(p.touch.y + p.touch.h <= p.top.y + p.top.h);
        for (int size=0; size<9; ++size)
            for (int position=0; position<9; ++position) {
                const BrosInset inset{true, 6, size, position};
                for (auto window : {BrosRect{0,0,1280,800}, BrosRect{0,0,1920,1080}, BrosRect{0,0,640,480}}) {
                    const auto layout = bros_arrange(window.w, window.h, title, state, inset);
                    inside(layout.top, window.w, window.h);
                    inside(layout.touch, window.w, window.h);
                    aspect(layout.touch, 4.0/3);
                    assert(layout.floating);
                    assert(layout.touch.x >= layout.top.x && layout.touch.y >= layout.top.y);
                    assert(layout.touch.x + layout.touch.w <= layout.top.x + layout.top.w);
                    assert(layout.touch.y + layout.touch.h <= layout.top.y + layout.top.h);
                    const auto source = bros_native_screen(true);
                    assert(source.x == 400 && source.y == 0 && source.w == 320 && source.h == 240);
                    assert(bros_touch_coordinate(layout.touch.x, layout.touch.x, layout.touch.w, source.w) == 0);
                    assert(bros_touch_coordinate(layout.touch.y, layout.touch.y, layout.touch.h, source.h) == 0);
                    assert(bros_touch_coordinate(layout.touch.x + layout.touch.w - 1, layout.touch.x, layout.touch.w, source.w) == 319);
                    assert(bros_touch_coordinate(layout.touch.y + layout.touch.h - 1, layout.touch.y, layout.touch.h, source.h) == 239);
                }
            }
        const auto small = bros_arrange(1280, 800, title, state, {true, 0, 0, 0});
        const auto large = bros_arrange(1280, 800, title, state, {true, 8, 8, 8});
        assert(small.touch.w < large.touch.w && small.touch.x < large.touch.x);
        state.toggle();
        assert(bros_arrange(1280, 800, title, state).touch.w == 0);
        for (int i=0; i<3; ++i) state.observe(true, false);
        assert(bros_arrange(1280, 800, title, state).touch.w > 0);
        for (int i=0; i<11; ++i) state.observe(false, false);
        assert(state.show_secondary());
        state.observe(false, false);
        assert(!state.show_secondary());
        for (int i=0; i<20; ++i) state.observe(true, true);
        assert(!state.show_secondary()); // do not resize during touch drag.
        state.sync(BrosMode::One, false, 0, false);
        for (int i=0; i<20; ++i) state.observe(true, false);
        assert(!state.show_secondary());
        state.toggle();
        for (int i=0; i<20; ++i) state.observe(false, false);
        assert(state.show_secondary()); // manual-only mode never changes on its own.
        state.toggle();
        assert(!state.show_secondary());
        for (bool swapped : {false, true}) {
            for (int option = 0; option < BrosModeCount; ++option) {
                state = {};
                state.sync(bros_mode(option, false), swapped);
                p = bros_arrange(1280, 800, title, state);
                inside(p.top, 1280, 800); inside(p.touch, 1280, 800);
                aspect(p.top, 5.0/3); aspect(p.touch, 4.0/3);
                if (option == int(BrosMode::Top)) assert(p.top.w && !p.touch.w);
                if (option == int(BrosMode::Bottom)) assert(!p.top.w && p.touch.w);
                if (option >= int(BrosMode::Side)) assert(p.top.w && p.touch.w);
                const bool initial = state.show_secondary();
                state.toggle();
                assert(state.show_secondary() != initial);
                state.toggle();
                assert(state.show_secondary() == initial);
            }
        }
        state.sync(BrosMode::One, false); state.toggle();
        state.sync(BrosMode::Top, false); // a menu selection clears manual override
        assert(!state.show_secondary());
        state.toggle(); state.sync(BrosMode::Top, false, 1); assert(!state.show_secondary());
        assert(bros_mode(int(BrosMode::Side), true) == BrosMode::One);
        std::printf("%s: seven layouts, smart overlay, size, position, R2, manual mode, swap and aspect verified\n", bros_name(title));
    }
}

