#pragma once
#include "bros_title.h"
#include <algorithm>
#include <cmath>

enum class BrosMode { One, Top, Bottom, Side, Stacked, LargeSmall, Pip };
constexpr int BrosModeCount = 7;

inline BrosMode bros_mode(int layout, bool single) {
    return single ? BrosMode::One : static_cast<BrosMode>(std::clamp(layout, 0, BrosModeCount - 1));
}
inline const char* bros_mode_name(BrosMode mode) {
    static constexpr const char* names[] = {
        "One screen (adaptive)", "Top only", "Bottom only", "Side by side",
        "Stacked", "Large + small", "Picture in picture"
    };
    return names[static_cast<int>(mode)];
}
struct BrosRect { int x = 0, y = 0, w = 0, h = 0; };
struct BrosPlaces { BrosRect top, touch; bool floating = false; };
// The two complete native screens are adjacent in Azahar's framebuffer.
inline BrosRect bros_native_screen(bool touch) {
    return touch ? BrosRect{400, 0, 320, 240} : BrosRect{0, 0, 400, 240};
}
inline int bros_touch_coordinate(int value, int origin, int extent, int nativeExtent) {
    if (extent <= 1) return 0;
    const double fraction = double(value - origin) / (extent - 1);
    return int(std::lround(std::clamp(fraction, 0.0, 1.0) * (nativeExtent - 1)));
}
struct BrosInset { bool automatic = true; int opacity = 6, size = 1, position = 8; };
inline BrosRect bros_box(double x, double y, double w, double h) {
    int left = int(std::lround(x)), top = int(std::lround(y));
    return {left, top, int(std::lround(x + w)) - left, int(std::lround(y + h)) - top};
}
inline BrosRect bros_fit(double w, double h, double ratio) {
    const double width = std::min(w, h * ratio), height = width / ratio;
    return bros_box((w - width) / 2, (h - height) / 2, width, height);
}
struct BrosTouchState {
    BrosMode mode = BrosMode::One;
    bool swap = false, initialized = false, active = false;
    int manual = -1; // -1 follows the mode, 0 hides secondary, 1 shows secondary
    int stableFrames = 0; unsigned revision = 0; bool automatic = true;
    void sync(BrosMode newMode, bool newSwap, unsigned newRevision = 0, bool newAutomatic = true) {
        if (!initialized || newMode != mode || newSwap != swap || revision != newRevision || automatic != newAutomatic) {
            mode = newMode;
            swap = newSwap; revision = newRevision; automatic = newAutomatic; stableFrames = 0;
            manual = -1;
            initialized = true;
        }
    }
    void observe(bool content, bool touching) {
        if (touching) return;
        if (content == active) { stableFrames = 0; return; }
        if (++stableFrames < (content ? 3 : 12)) return;
        active = content;
        stableFrames = 0;
        if (mode == BrosMode::One && automatic) manual = -1;
    }
    bool show_secondary() const {
        if (manual >= 0) return manual != 0;
        if (mode == BrosMode::One) return automatic && active && !swap;
        return mode != BrosMode::Top && mode != BrosMode::Bottom;
    }
    void toggle() { manual = show_secondary() ? 0 : 1; }
};

inline BrosPlaces bros_arrange(int w, int h, BrosTitle title, const BrosTouchState& state, const BrosInset& inset = {}) {
    BrosPlaces p;
    if (w <= 0 || h <= 0) return p;
    constexpr double TOP = 5.0 / 3, TOUCH = 4.0 / 3;
    const bool bottomFirst = state.mode == BrosMode::Bottom ||
        (state.mode != BrosMode::Top && state.swap);
    const double a = bottomFirst ? TOUCH : TOP, b = bottomFirst ? TOP : TOUCH;
    BrosRect first, second;
    if (!state.show_secondary()) {
        first = bros_fit(w, h, a);
    } else if (state.mode == BrosMode::One) {
        first = bros_fit(w, h, a);
        const double margin = std::max(1.0, std::min(first.w, first.h) * .025);
        const double fraction = .20 + .05 * std::clamp(inset.size, 0, 8);
        const double sw = std::max(0.0, std::min(first.w * fraction, (first.h - 2 * margin) * b));
        const double sh = sw / b;
        const int pos = std::clamp(inset.position, 0, 8);
        const double freeW = std::max(0.0, first.w - 2 * margin - sw);
        const double freeH = std::max(0.0, first.h - 2 * margin - sh);
        second = bros_box(first.x + margin + (pos % 3) * freeW / 2,
                          first.y + margin + (pos / 3) * freeH / 2, sw, sh);
        p.floating = true;
    } else if (state.mode == BrosMode::Side) {
        const double sh = std::min(double(h), w / (a + b));
        const double aw = sh * a, bw = sh * b, x = (w - aw - bw) / 2;
        first = bros_box(x, (h - sh) / 2, aw, sh);
        second = bros_box(x + aw, (h - sh) / 2, bw, sh);
    } else if (state.mode == BrosMode::Stacked) {
        const double sh = std::min(h / 2.0, w / std::max(a, b));
        const double y = (h - 2 * sh) / 2;
        first = bros_box((w - sh * a) / 2, y, sh * a, sh);
        second = bros_box((w - sh * b) / 2, y + sh, sh * b, sh);
    } else if (state.mode == BrosMode::Pip) {
        first = bros_fit(w, h, a);
        const double margin = h * .025;
        const double sw = std::min(w * .27, h * .29 * b);
        second = bros_box(w - margin - sw, h - margin - sw / b, sw, sw / b);
    } else {
        // One-screen mode grants the main screen the full space until a meaningful
        // lower display appears. A separate panel preserves dialogue and combat timing.
        const double share = state.mode == BrosMode::LargeSmall ? .28 :
            title == BrosTitle::PaperJam ? .30 : title == BrosTitle::DreamTeam ? .29 : .26;
        const double gap = std::max(4.0, std::min(12.0, w * .008));
        const double room = std::max(0.0, w - gap);
        const double bw = std::min(room * share, h * b);
        const double aw = std::min(room - bw, h * a);
        const double x = (w - aw - gap - bw) / 2;
        first = bros_box(x, (h - aw / a) / 2, aw, aw / a);
        second = bros_box(x + aw + gap, (h - bw / b) / 2, bw, bw / b);
    }
    p.top = bottomFirst ? second : first;
    p.touch = bottomFirst ? first : second;
    return p;
}


