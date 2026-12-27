#pragma once
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstring>

enum class BrosTitle { None, DreamTeam, PaperJam, SuperstarSaga, BowsersInsideStory };

inline BrosTitle bros_title(const char* path)
{
    if (!path) return BrosTitle::None;
    std::FILE* file = std::fopen(path, "rb");
    if (!file) return BrosTitle::None;
    std::array<unsigned char, 512> header {};
    bool ok = std::fread(header.data(), 1, header.size(), file) == header.size();
    if (ok && !std::memcmp(header.data() + 0x100, "NCSD", 4)) {
        uint32_t offset = 0;
        for (unsigned i = 0; i < 4; ++i) offset |= uint32_t(header[0x120 + i]) << (8 * i);
        ok = offset && offset <= 0x3fffff && std::fseek(file, long(offset * 512), SEEK_SET) == 0 &&
             std::fread(header.data(), 1, header.size(), file) == header.size();
    }
    std::fclose(file);
    if (!ok || std::memcmp(header.data() + 0x100, "NCCH", 4)) return BrosTitle::None;
    if (header[0x11c] != 0 || header[0x11d] != 0x00 ||
        header[0x11e] != 0x04 || header[0x11f] != 0x00) return BrosTitle::None;
    const uint32_t id = uint32_t(header[0x118]) | uint32_t(header[0x119]) << 8 |
                        uint32_t(header[0x11a]) << 16 | uint32_t(header[0x11b]) << 24;
    switch (id) {
    case 0x000d5a00: return BrosTitle::DreamTeam;
    case 0x00132700: return BrosTitle::PaperJam;
    case 0x001b8f00: return BrosTitle::SuperstarSaga;
    case 0x001d1500: return BrosTitle::BowsersInsideStory;
    default: return BrosTitle::None;
    }
}

inline const char* bros_name(BrosTitle title)
{
    switch (title) {
    case BrosTitle::DreamTeam: return "Dream Team";
    case BrosTitle::PaperJam: return "Paper Jam";
    case BrosTitle::SuperstarSaga: return "Superstar Saga + Bowser's Minions";
    case BrosTitle::BowsersInsideStory: return "Bowser's Inside Story";
    default: return "";
    }
}

enum class BrosLayout { Panel, Main, Touch, Split };
inline BrosLayout bros_next(BrosLayout layout)
{
    return static_cast<BrosLayout>((static_cast<unsigned>(layout) + 1) % 4);
}
