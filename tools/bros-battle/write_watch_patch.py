"""Optional interpreter write watch for game-specific cheat development."""
from pathlib import Path
import sys

root = Path(sys.argv[1])

def patch(path, old, new):
    data = path.read_text(encoding="utf-8")
    if data.count(old) != 1:
        raise ValueError(f"Expected one match in {path}")
    path.write_text(data.replace(old,new),encoding="utf-8")

memory = root / "src/core/memory.cpp"
patch(memory, "#include <cstring>", "#include <cstring>\n#include <cstdio>\n#include <cstdlib>")
patch(memory, "template <typename T>\nvoid MemorySystem::Write(const std::shared_ptr<PageTable>& page_table, const VAddr vaddr,\n                         const T data) {", """// Diagnostic builds only: exact guest addresses are selected locally through the environment.
struct BrosWriteWatch {
    std::array<u32, 32> addresses{};
    size_t count = 0;
    std::FILE* file = nullptr;
    BrosWriteWatch() {
        const char* list = std::getenv("BROS_WRITE_WATCH");
        const char* output = std::getenv("BROS_WRITE_LOG");
        if (!list || !output) return;
        while (*list && count < addresses.size()) {
            char* end = nullptr;
            unsigned long address = std::strtoul(list, &end, 0);
            if (end == list || address < 0x00100000 || address > 0x3FFFFFFF) break;
            addresses[count++] = static_cast<u32>(address);
            if (*end != ',') break;
            list = end + 1;
        }
        if (count) file = std::fopen(output, "w");
    }
    ~BrosWriteWatch() { if (file) std::fclose(file); }
};

static BrosWriteWatch& bros_write_watch() {
    static BrosWriteWatch watch;
    return watch;
}

template <typename T>
void MemorySystem::Write(const std::shared_ptr<PageTable>& page_table, const VAddr vaddr,
                         const T data) {
    auto& watch = bros_write_watch();
    if (watch.file && impl->system.IsPoweredOn()) {
        for (size_t i = 0; i < watch.count; ++i) {
            if (vaddr <= watch.addresses[i] && watch.addresses[i] - vaddr < sizeof(T)) {
                std::fprintf(watch.file, "%08X %08X %zu %08X\\n", impl->GetPC(), vaddr,
                             sizeof(T), static_cast<u32>(data));
                std::fflush(watch.file);
                break;
            }
        }
    }""")
# The fast JIT memory path bypasses MemorySystem::Write. Force the interpreter only for watches.
settings = root / "src/citra_libretro/core_settings.cpp"
patch(settings, "#include <boost/hana/string.hpp>", "#include <boost/hana/string.hpp>\n#include <cstdlib>")
patch(settings, "LibRetro::FetchVariable(config::cpu::use_cpu_jit, config::enabled) == config::enabled;", "LibRetro::FetchVariable(config::cpu::use_cpu_jit, config::enabled) == config::enabled;\n    if (std::getenv(\"BROS_WRITE_WATCH\")) Settings::values.use_cpu_jit = false;")

