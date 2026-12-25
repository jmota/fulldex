#pragma once
#include <filesystem>
#include <fstream>
#include <iterator>
#include <string>
#include <system_error>
#include <vector>

namespace PixFollower {
namespace fs = std::filesystem;
constexpr const char* title = "00040000001B5000";
constexpr const char* filename = "Gen7FieldFollower.3gx";
constexpr const char* settings_filename = "Gen7FieldFollower.cfg";

inline bool same_file(const fs::path& left, const fs::path& right) {
    std::ifstream a(left, std::ios::binary), b(right, std::ios::binary);
    if (!a || !b) return false;
    return std::vector<char>(std::istreambuf_iterator<char>(a), {}) ==
           std::vector<char>(std::istreambuf_iterator<char>(b), {});
}

// Install the author's unchanged plugin into this frontend's actual save directory.
// Refuse ambiguous installations instead of overwriting another plugin.
inline bool prepare(const fs::path& save, const fs::path& source, std::string& error) {
    std::error_code ec;
    if (!fs::is_regular_file(source, ec)) { error = "Follower plugin is missing"; return false; }
    const auto root = save / "Azahar" / "sdmc" / "luma" / "plugins";
    const auto folder = root / title;
    const auto target = folder / filename;
    if (fs::exists(root / "default.3gx", ec) || ec) {
        error = "A default 3GX plugin is installed or cannot be inspected"; return false;
    }
    fs::create_directories(folder, ec);
    if (ec) { error = "Cannot create follower plugin directory: " + ec.message(); return false; }
    for (fs::directory_iterator it(folder, ec), end; !ec && it != end; it.increment(ec)) {
        if (it->path().extension() == ".3gx" && it->path().filename() != filename) {
            error = "Another Ultra Sun 3GX plugin is installed"; return false;
        }
    }
    if (ec) { error = "Cannot inspect plugin directory: " + ec.message(); return false; }
    const bool existing = fs::exists(target, ec);
    if (ec) { error = "Cannot inspect follower plugin: " + ec.message(); return false; }
    if (existing && !same_file(source, target)) {
        error = "A different follower plugin is already installed";
        return false;
    }
    if (!existing && !fs::copy_file(source, target, fs::copy_options::none, ec)) {
        error = "Cannot install follower plugin: " + ec.message(); return false;
    }
    const auto preset = source.parent_path() / settings_filename;
    const auto settings = folder / settings_filename;
    const bool configured = fs::exists(settings, ec);
    if (ec) { error = "Cannot inspect follower settings: " + ec.message(); return false; }
    const auto previous_preset = source.parent_path() / "Gen7FieldFollower-v7-fast.cfg";
    if (configured && same_file(previous_preset, settings) && fs::is_regular_file(preset, ec)) {
        const auto backup = folder / "Gen7FieldFollower-v7-fast.cfg.bak";
        if (!fs::exists(backup, ec) && !ec) {
            fs::copy_file(settings, backup, fs::copy_options::none, ec);
            if (!ec) fs::copy_file(preset, settings, fs::copy_options::overwrite_existing, ec);
            if (ec) { error = "Cannot update follower preset: " + ec.message(); return false; }
        }
    }
    if (!configured && fs::is_regular_file(preset, ec)) {
        if (!fs::copy_file(preset, settings, fs::copy_options::none, ec)) {
            error = "Cannot install follower settings: " + ec.message(); return false;
        }
    }
    return true;
}
}

