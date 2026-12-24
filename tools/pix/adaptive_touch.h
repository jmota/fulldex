#pragma once
#include <cstdint>

// The 3DS reader samples menu state at 100 ms intervals. Keep the touch screen
// visible through short transitions and while the player is touching it.
class PixAdaptiveTouch {
public:
    bool update(bool requested, bool touching, int64_t now) {
        if (requested) {
            lastRequested = now;
            if (!suppressed) visible = true;
        } else if (!touching && now - lastRequested >= 350) {
            visible = false;
            suppressed = false;
        }
        return visible;
    }

    void hide() {
        visible = false;
        suppressed = true;
    }

    void reset() {
        visible = false;
        suppressed = false;
        lastRequested = -100000;
    }

private:
    bool visible = false;
    bool suppressed = false;
    int64_t lastRequested = -100000;
};
