#pragma once
#include <string.h>

// All four multipliers are mutually exclusive. Other cheats remain independent.
static inline int bros_exp_multiplier(const char* name) {
    if (!name) return 0;
    if (!strcmp(name, "EXP multiplier 20x")) return 20;
    if (!strcmp(name, "EXP multiplier 40x")) return 40;
    if (!strcmp(name, "EXP multiplier 60x")) return 60;
    if (!strcmp(name, "EXP multiplier 80x")) return 80;
    return 0;
}
