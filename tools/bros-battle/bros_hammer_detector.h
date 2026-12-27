#pragma once
#include <cstdint>
#include <cstddef>

// Experimental calibration for the matching US Superstar Saga Luigi hammer action.
struct BrosHammerDetector {
    bool fired = false;

    bool update(const uint32_t* object, bool readable) {
        const auto word = [object](std::size_t offset) { return object[offset / 4]; };
        const bool active = readable && word(0) == 0x00484C44 &&
                            word(0x10) == 0x300D5240 && word(8) >= 0x30000000 &&
                            word(8) < 0x40000000 && word(0xA0) == 1 &&
                            word(0xB0) == 0x010005AA && word(0xA8) == word(0xAC) &&
                            word(0xA8) <= 59;
        if (!active) {
            fired = false;
            return false;
        }
        if (!fired && word(0x98) == 0x01000101 && word(0xA8) == 55) {
            fired = true;
            return true;
        }
        return false;
    }
};
