#pragma once
#include <cstdint>
#include <cstddef>
#include <array>

// Opt-in jump calibrations for the verified US practice/tutorial sequences.
struct BrosJumpDetector {
    enum class Profile { DreamTeam, PaperJam, SuperstarSaga };
    struct Action { uint32_t timer = 0; uint32_t instance = 0; bool active = false; };
    struct Sample { uint32_t clock = 0; Action first; Action second; bool valid = false; };
    unsigned stage = 0;
    uint32_t due = 0;
    uint32_t lastClock = 0;
    uint32_t lastInstance = 0;
    bool armed = false;
    bool sawLanding = false;

    void reset() { *this = {}; }

    static Sample dream(const uint32_t* clock, const uint32_t* first, const uint32_t* second) {
        Sample sample;
        sample.valid = clock[0] == 0x0070E868 && clock[1] == 0x140089C4 &&
                       clock[3] == 0x8B && clock[4] == 0 && clock[11] != 0;
        sample.clock = clock[11];
        sample.first = {first[11], first[1], first[0] == 0x0070E868 &&
                        first[1] == 0x1400E844 && first[3] == 0x202 && first[4] == 0x15};
        sample.second = {second[11], second[1], second[0] == 0x0070E868 &&
                         second[1] == 0x1400E3C4 && second[3] == 0x206 && second[4] == 0x13};
        return sample;
    }

    static Sample pool(const uint32_t* words, std::size_t count, Profile profile) {
        Sample sample;
        const bool paper = profile == Profile::PaperJam;
        const uint32_t vtable = paper ? 0x0070713C : 0x00484C44;
        const uint32_t clockAction = paper ? 0x0100000B : 0x010001C6;
        const uint32_t clockTag = paper ? 0x281 : 0x2D1;
        for (std::size_t i = 2; i + 3 < count; ++i) {
            if (words[i] == clockAction && words[i+1] == clockTag &&
                words[i+2] == 0x3F800000 && words[i+3] == 0x3F800000 &&
                words[i-2] == words[i-1] && words[i-2] != 0) {
                sample.clock = words[i-2];
                sample.valid = true;
                break;
            }
        }
        if (!sample.valid) return sample;
        for (std::size_t i = 0; i + 0xB8/4 <= count; ++i) {
            if (words[i] != vtable || words[i+0xA0/4] != 1 ||
                words[i+0xA8/4] != words[i+0xAC/4]) continue;
            const auto owner = words[i+0x10/4];
            if (owner < 0x30000000 || owner >= 0x40000000) continue;
            const auto action = words[i+0xB0/4];
            const Action state{words[i+0xA8/4], words[i+0xB4/4], true};
            if (action == (paper ? 0x01000218u : 0x01000593u) &&
                (!sample.first.active || state.instance > sample.first.instance)) sample.first = state;
            if (!paper && action == 0x010005D2) sample.second = state;
        }
        return sample;
    }

    bool update(const Sample& sample, Profile profile) {
        if (!sample.valid || (lastClock && sample.clock < lastClock)) {
            reset();
            return false;
        }
        lastClock = sample.clock;
        if (profile == Profile::PaperJam) return updatePaper(sample);
        if (stage == 2) {
            if (sample.first.active && sample.first.timer < 10) reset();
            return false;
        }
        const Action action = stage == 0 ? sample.first : sample.second;
        if (profile == Profile::SuperstarSaga && stage == 1) {
            if (action.active && action.timer >= 48 && action.timer <= 50) {
                ++stage;
                return true;
            }
            if (sample.clock > due + 90) reset();
            return false;
        }
        const uint32_t low = profile == Profile::DreamTeam ? (stage == 0 ? 45 : 50) : 24;
        const uint32_t high = profile == Profile::DreamTeam ? (stage == 0 ? 56 : 63) : 28;
        const uint32_t target = profile == Profile::DreamTeam ? (stage == 0 ? 89 : 109) : 36;
        if (!armed && action.active && action.timer >= low && action.timer <= high) {
            due = sample.clock + target - action.timer;
            armed = true;
        }
        if (armed && sample.clock >= due) {
            if (sample.clock > due + 2) { reset(); return false; }
            armed = false;
            ++stage;
            return true;
        }
        if (stage == 1 && !armed && sample.clock > due + 160) reset();
        return false;
    }

    bool updatePaper(const Sample& sample) {
        static constexpr std::array<uint32_t,6> offsets{0,18,32,48,60,82};
        if (stage == offsets.size()) {
            if (sample.first.active && sample.first.timer <= 2 && sample.first.instance != lastInstance) reset();
            return false;
        }
        if (!armed && sample.first.active && sample.first.timer >= 6 && sample.first.timer <= 12) {
            due = sample.clock + 14 - sample.first.timer;
            armed = true;
            sawLanding = true;
            lastInstance = sample.first.instance;
        }
        if (!armed) return false;
        if (sample.first.active && sample.first.instance != lastInstance) {
            sawLanding = true;
            lastInstance = sample.first.instance;
        }
        const uint32_t landing = due + offsets[stage];
        if (sample.clock < landing) return false;
        if (!sawLanding || sample.clock > landing + 2) { reset(); return false; }
        sawLanding = false;
        ++stage;
        return true;
    }
};
