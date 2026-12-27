#pragma once
#include <cstdint>
#include <cstddef>

enum class BrosHammerProfile { SuperstarSaga, PaperJam, DreamTeam };

// Experimental matching-US battle animation signatures. These calibrations
// have been exercised only for the corresponding actor and battle allocation.
struct BrosHammerDetector {
    bool fired = false;

    bool update(const uint32_t* object, bool readable,
                BrosHammerProfile profile = BrosHammerProfile::SuperstarSaga) {
        const auto word = [object](std::size_t offset) { return object[offset / 4]; };
        bool active = false;
        bool ready = false;
        if (readable && profile == BrosHammerProfile::DreamTeam) {
            active = word(0) == 0x0070E868 && word(4) == 0x1400ECC4 &&
                     word(0xC) == 0xA6 && word(0x10) == 8;
            ready = word(0x2C) == 81;
        } else if (readable && profile == BrosHammerProfile::PaperJam) {
            active = word(0) == 0x0070713C && word(0x10) == 0x300972F8 &&
                     word(8) >= 0x30000000 && word(8) < 0x40000000 &&
                     word(0xA0) == 1 && word(0xB0) == 0x01000B0D &&
                     word(0xA8) == word(0xAC);
            ready = word(0x98) == 0x101 && word(0xA8) == 104;
        } else if (readable) {
            active = word(0) == 0x00484C44 && word(0x10) == 0x300D5240 &&
                     word(8) >= 0x30000000 && word(8) < 0x40000000 &&
                     word(0xA0) == 1 && word(0xB0) == 0x010005AA &&
                     word(0xA8) == word(0xAC) && word(0xA8) <= 59;
            ready = word(0x98) == 0x01000101 && word(0xA8) == 55;
        }
        if (!active) {
            fired = false;
            return false;
        }
        if (!fired && ready) {
            fired = true;
            return true;
        }
        return false;
    }
};
