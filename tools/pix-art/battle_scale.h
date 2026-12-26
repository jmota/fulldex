#pragma once
#include <algorithm>

namespace PixBattleScale {
constexpr int min_percent = 80;
constexpr int step = 10;
constexpr int count = 9;
constexpr int default_index = 4;
inline int percent(int index) { return min_percent + step * std::clamp(index, 0, count - 1); }
inline int logical_size(int physical, int scale) { return (physical * 100 + scale - 1) / scale; }
inline int source_at(int dest, int physical, int logical, int scale) {
    return logical - 1 - (physical - 1 - dest) * 100 / scale;
}
inline int edge(int source, int physical, int logical, int scale) {
    return std::clamp(physical - ((logical - source) * scale + 99) / 100, 0, physical);
}
inline int fitted(int requested, int width, int height, int minimum_width, int minimum_height) {
    return std::max(1, std::min({requested, width * 100 / minimum_width, height * 100 / minimum_height}));
}
}
