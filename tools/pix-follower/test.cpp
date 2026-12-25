#include "follower_loader.h"
#include <cassert>
#include <chrono>
#include <iostream>

int main() {
    namespace fs = std::filesystem;
    const auto stamp = std::chrono::steady_clock::now().time_since_epoch().count();
    const auto root = fs::temp_directory_path() / ("pix-follower-test-" + std::to_string(stamp));
    fs::create_directories(root);
    const auto source = root / "plugin.3gx";
    std::ofstream(source, std::ios::binary) << "3GX$0002-test";
    const auto preset = root / PixFollower::settings_filename;
    std::ofstream(preset, std::ios::binary) << "preset";
    std::string error;
    const auto save = root / "saves";
    assert(!PixFollower::prepare(save, root / "missing.3gx", error));
    assert(PixFollower::prepare(save, source, error));
    const auto plugins = save / "Azahar" / "sdmc" / "luma" / "plugins";
    const auto folder = plugins / PixFollower::title;
    const auto target = folder / PixFollower::filename;
    assert(PixFollower::same_file(source, target));
    const auto settings = folder / PixFollower::settings_filename;
    assert(PixFollower::same_file(preset, settings));
    const auto old_preset = root / "Gen7FieldFollower-v7-fast.cfg";
    std::ofstream(old_preset, std::ios::binary) << "old fast preset";
    fs::copy_file(old_preset, settings, fs::copy_options::overwrite_existing);
    assert(PixFollower::prepare(save, source, error));
    assert(PixFollower::same_file(preset, settings));
    assert(PixFollower::same_file(old_preset, folder / "Gen7FieldFollower-v7-fast.cfg.bak"));
    std::ofstream(settings, std::ios::binary | std::ios::trunc) << "custom settings";
    assert(PixFollower::prepare(save, source, error));
    assert(!PixFollower::same_file(preset, settings));
    assert(PixFollower::prepare(save, source, error));
    std::ofstream(folder / "other.3gx") << "other";
    assert(!PixFollower::prepare(save, source, error));
    fs::remove(folder / "other.3gx");
    std::ofstream(plugins / "default.3gx") << "default";
    assert(!PixFollower::prepare(save, source, error));
    fs::remove(plugins / "default.3gx");
    std::ofstream(target, std::ios::binary | std::ios::trunc) << "old version";
    assert(!PixFollower::prepare(save, source, error));
    assert(!PixFollower::same_file(source, target));
    fs::remove_all(root);
    std::cout << "Follower install, idempotence and plugin conflict checks passed\n";
}
