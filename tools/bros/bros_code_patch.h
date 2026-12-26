#pragma once
#include <cstdint>
#include <sstream>
#include <string>
#include <vector>

struct BrosCodePatch {
    uint32_t address, original, replacement, anchorAddress, anchorValue;
};

inline std::vector<BrosCodePatch> bros_code_patches(const std::string& comments) {
    std::vector<BrosCodePatch> patches;
    std::istringstream lines(comments);
    std::string line;
    while (std::getline(lines, line)) {
        std::istringstream fields(line);
        std::string marker, excess;
        BrosCodePatch patch{};
        if (!(fields >> marker) || marker != "BROS_PATCH32") continue;
        if (!(fields >> std::hex >> patch.address >> patch.original >> patch.replacement
                     >> patch.anchorAddress >> patch.anchorValue) || fields >> excess) continue;
        if ((patch.address & 3) || (patch.anchorAddress & 3) ||
            patch.address < 0x100000 || patch.address > 0x3FFFFFFC ||
            patch.anchorAddress < 0x100000 || patch.anchorAddress > 0x3FFFFFFC ||
            patch.address == patch.anchorAddress || patch.original == patch.replacement) continue;
        patches.push_back(patch);
    }
    return patches;
}

template <typename ReadWord, typename WriteWord>
bool bros_sync_patch(const BrosCodePatch& patch, bool enabled, ReadWord readWord, WriteWord writeWord) {
    uint32_t anchor = 0, current = 0;
    if (!readWord(patch.anchorAddress, anchor) || anchor != patch.anchorValue ||
        !readWord(patch.address, current)) return false;
    const uint32_t expected = enabled ? patch.original : patch.replacement;
    const uint32_t desired = enabled ? patch.replacement : patch.original;
    if (current == desired) return true;
    return current == expected && writeWord(patch.address, desired);
}
