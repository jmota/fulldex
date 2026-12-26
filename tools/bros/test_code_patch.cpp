#include "bros_code_patch.h"
#include <cassert>
#include <unordered_map>

int main() {
    const auto patches = bros_code_patches(
        "BROS_PATCH32 004FEEC0 E1A01000 EA04F542 004FEEC4 E59F3204\n"
        "BROS_PATCH32 004FEEC1 0 1 004FEEC4 E59F3204\n"
        "BROS_PATCH32 004FEEC0 0 1 004FEEC0 E59F3204\n"
        "BROS_PATCH32 004FEEC0 0 1 004FEEC4 E59F3204 trailing\n");
    assert(patches.size() == 1);
    const auto& patch = patches.front();
    std::unordered_map<uint32_t,uint32_t> memory{{patch.address,patch.original},
                                                 {patch.anchorAddress,patch.anchorValue}};
    int writes = 0;
    auto read = [&](uint32_t address, uint32_t& word) {
        auto it = memory.find(address);
        if (it == memory.end()) return false;
        word = it->second;
        return true;
    };
    auto write = [&](uint32_t address, uint32_t word) {
        memory[address] = word;
        ++writes;
        return true;
    };
    assert(bros_sync_patch(patch,true,read,write));
    assert(memory[patch.address] == patch.replacement && writes == 1);
    assert(bros_sync_patch(patch,true,read,write) && writes == 1);
    assert(bros_sync_patch(patch,false,read,write));
    assert(memory[patch.address] == patch.original && writes == 2);
    memory[patch.anchorAddress] = 0;
    assert(!bros_sync_patch(patch,true,read,write) && writes == 2);
    memory[patch.anchorAddress] = patch.anchorValue;
    memory[patch.address] = 123;
    assert(!bros_sync_patch(patch,true,read,write) && writes == 2);
}
