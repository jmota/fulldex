"""Experimental Superstar Saga hammer timing detector for sampled guest memory.

The candidate object is validated against local isolated battle snapshots.
The fixed address is only known for the tested US battle allocation. It is not
safe to enable as a general-purpose cheat until allocation/actor checks pass.
"""
from dataclasses import dataclass
import struct

OBJECT_ADDRESS = 0x300D6558
OBJECT_SIZE = 0xB8


@dataclass(frozen=True)
class HammerState:
    target: int
    timer: int
    action: int
    phase: int


def read_hammer_state(read):
    """Return the recognized hammer animation state, or None on mismatch."""
    data = read(OBJECT_ADDRESS, OBJECT_SIZE)
    if data is None or len(data) != OBJECT_SIZE:
        return None
    def word(offset):
        return struct.unpack_from('<I', data, offset)[0]
    if word(0) != 0x00484C44 or word(0x10) != 0x300D5240:
        return None
    target = word(8)
    if not 0x30000000 <= target < 0x40000000:
        return None
    if word(0xA0) != 1 or word(0xB0) != 0x010005AA:
        return None
    timer = word(0xA8)
    if timer != word(0xAC) or timer > 59:
        return None
    return HammerState(target, timer, word(0xB0), word(0x98))


def ready_to_press(read):
    """Detect the observed Excellent window in the calibrated hammer action."""
    state = read_hammer_state(read)
    return state is not None and state.phase == 0x01000101 and state.timer == 55
