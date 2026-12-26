"""Add a read-only, opt-in battle-state probe for the three US cartridges."""
from pathlib import Path
import sys

path = Path(sys.argv[1]) / "libretro/n3ds/pk_n3ds_core.cpp"
source = path.read_text(encoding="utf-8")


def replace(old, new):
    global source
    if source.count(old) != 1:
        raise RuntimeError(f"Expected one match for {old!r}")
    source = source.replace(old, new)


replace("#include <cstring>", "#include <cstring>\n#include <cstdio>\n#include <cstdlib>\n#include <array>")
replace("N3dsGameInput given;", """N3dsGameInput given;
BrosTitle probeTitle = BrosTitle::None;
std::FILE* probeFile = nullptr;
uint32_t probeTick = 0;""")
replace("// The window, as the host tells it: pokedaisy_panel's WxH.", """// Only read the small data regions suggested by existing title-specific battle codes.
// No writes occur, and the file is absent unless explicitly enabled by the local tester.
void probe_region(uint32_t address, size_t size)
{
    std::array<uint8_t,4096> bytes{};
    if (!probeFile || size > bytes.size() || !memory(address, bytes.data(), nullptr, size)) return;
    const uint32_t header[] = {probeTick, address, uint32_t(size)};
    if (std::fwrite(header, sizeof(uint32_t), 3, probeFile) != 3 ||
        std::fwrite(bytes.data(), 1, size, probeFile) != size) {
        std::fclose(probeFile);
        probeFile = nullptr;
    }
}

void probe_pointer(uint32_t address, uint32_t offset, size_t size)
{
    uint32_t pointer = 0;
    if (memory(address, &pointer, nullptr, sizeof(pointer)) &&
        pointer >= 0x00100000 && pointer <= 0x3FFFFFFF - offset)
        probe_region(pointer + offset, size);
}

void probe_frame()
{
    if (!probeFile) return;
    ++probeTick;
    if (probeTick % 15 != 0) return;
    switch (probeTitle) {
    case BrosTitle::DreamTeam:
        probe_region(0x006D2000, 4096);
        probe_region(0x006E8300, 1024);
        probe_region(0x1485B400, 1024);
        probe_region(0x1485C000, 1024);
        break;
    case BrosTitle::PaperJam:
        probe_region(0x30BDEAD4, 4);
        probe_region(0x30DB1958, 4);
        for (uint32_t actor = 0; actor < 3; ++actor) {
            probe_pointer(0x30BDEAD4, 0x600 + actor * 0xAA0, 0x300);
            probe_pointer(0x30DB1958, 0xE00 + actor * 0xAA0, 0x300);
        }
        probe_region(0x007BB000, 4096);
        break;
    case BrosTitle::SuperstarSaga:
        probe_region(0x310A1000, 4096);
        probe_region(0x004A2000, 4096);
        break;
    default: break;
    }
    if (probeFile && probeTick % 120 == 0) std::fflush(probeFile);
}

// The window, as the host tells it: pokedaisy_panel's WxH.""")
replace("    const BrosTitle brosGame = bros_title(info->path);", """    const BrosTitle brosGame = bros_title(info->path);
    probeTitle = brosGame;
    probeTick = 0;
    if (const char* trace = std::getenv("BROS_BATTLE_TRACE"); trace && *trace && probeTitle != BrosTitle::None) {
        probeFile = std::fopen(trace, "wb");
        if (probeFile) std::fwrite("BRT1", 1, 4, probeFile);
    }""")
replace("RETRO_API void retro_unload_game(void)\n{", """RETRO_API void retro_unload_game(void)
{
    if (probeFile) { std::fclose(probeFile); probeFile = nullptr; }
    probeTitle = BrosTitle::None;""")
replace("    azahar_retro_run();\n    n3ds_overlay_frame();", """    azahar_retro_run();
    probe_frame();
    n3ds_overlay_frame();""")
path.write_text(source, encoding="utf-8")
