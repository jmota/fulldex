"""Replay isolated hammer commands in Bros. Made Mod's Windows diagnostic host.

The assist schedules one button press relative to target confirmation. Profiles
are deliberately checkpoint-specific, pending an in-game timing-state detector.
No cartridge, original save state, or production cheat file is modified.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

PROFILES = {
    'dream-team': ('d-sandoons', 'unlock-attacks.ss', 'Mario & Luigi - Dream Team (USA) (En,Fr,Es) (Rev 1)-decrypted.3ds', 'b', 144),
    'paper-jam': ('p', 'next-turn.ss', 'Mario & Luigi - Paper Jam (USA)-decrypted.3ds', 'y', 234),
    'superstar-saga': ('ss-early', 'user-battle.ss', "Mario & Luigi - Superstar Saga + Bowser's Minions (USA) (En,Fr,Es)-decrypted.3ds", 'b', 144),
}


def sha256(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def run_case(battle, rom_root, output, title, assisted, confirm):
    source_folder, state_name, rom_name, button, delay = PROFILES[title]
    state = battle / source_folder / state_name
    rom = rom_root / rom_name
    assert state.is_file() and rom.is_file()
    before = sha256(state)
    mode = 'assist' if assisted else 'control'
    profile = output / f'{title}-{mode}'
    profile.mkdir(parents=True, exist_ok=False)
    (profile / 'states').mkdir()
    shutil.copy2(state, profile / 'states' / (rom_name + '.ss'))
    # Match the local diagnostic host's keyboard and screen settings.
    shutil.copy2(battle / 'ss-early' / 'host.ini', profile / 'host.ini')
    command = confirm + delay
    inputs = [f'{confirm-100}:right:2', f'{confirm-50}:{button}:2', f'{confirm}:{button}:2']
    if assisted:
        inputs.append(f'{command}:{button}:2')
    shots = [command + n for n in (15, 30, 45, 60, 90, 120)]
    environment = os.environ.copy()
    for name in ('BROS_BATTLE_TRACE', 'BROS_WRITE_WATCH', 'BROS_WRITE_LOG', 'POCKET_MOUSE', 'POCKET_MOUSE2'):
        environment.pop(name, None)
    environment.update(POCKET_KEYS=','.join(inputs), POCKET_RAWKEY='350:1073741885:2',
                       POCKET_SHOTS=','.join(map(str, shots)), POCKET_WINDOW='1280x800',
                       PD_N3DS_OVERLAY='1', POCKET_DUAL_SCREEN='0', POCKET_NO_SETUP='1',
                       POCKET_NO_SEASONAL='1', SDL_AUDIODRIVER='dummy')
    shot = profile / 'battle.png'
    host = battle / 'watch' / 'Bros-Made-Mod.exe'
    args = [str(host), '--data', str(profile), '--frames', str(command + 140), '--shot', str(shot), str(rom)]
    with (profile / 'host.log').open('wb') as log:
        subprocess.run(args, env=environment, stdout=log, stderr=subprocess.STDOUT, check=True,
                       creationflags=subprocess.CREATE_NO_WINDOW)
    assert before == sha256(state), f'Original checkpoint changed: {state}'
    captures = [Path(f'{shot}.{frame}.png') for frame in shots]
    assert all(p.is_file() and p.stat().st_size > 1000 for p in captures), 'Incomplete gameplay screenshots'
    result = dict(title=title, mode=mode, confirm=confirm, command_frame=command if assisted else None,
                  input=inputs, checkpoint_sha256=before, captures=[str(p) for p in captures])
    (profile / 'result.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(f'{title} {mode}: completed, original checkpoint unchanged; captured {len(captures)} frames', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--battle-root', required=True, type=Path)
    parser.add_argument('--rom-root', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--title', choices=tuple(PROFILES), action='append')
    parser.add_argument('--confirm-frame', type=int, default=550)
    args = parser.parse_args()
    if args.confirm_frame < 500:
        parser.error('Use confirm frame 500 or later to allow the saved battle to load')
    for title in args.title or PROFILES:
        for assisted in (False, True):
            run_case(args.battle_root, args.rom_root, args.output, title, assisted, args.confirm_frame)


if __name__ == '__main__':
    main()

