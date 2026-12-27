# Bros. Made Mod v3.6 — Steam Deck test

## Update instructions

1. Close the previous Bros. Made Mod emulator.
2. Extract the ZIP in Steam Deck Desktop Mode. Open the AppImage properties and allow it to run as a program if necessary.
3. Update the existing non-Steam shortcut to the new `Bros-Made-Mod-v3.6-x86_64.AppImage`, or launch it directly.
4. Your existing `~/.local/share/bros-mode/` folder is reused. On first launch the AppImage installs its three updated cheat files, backing up conflicting previous cheat files into a `bros-mode-backup-v3.6-exp-test-*` directory under `saves/Azahar/cheats/`. New options start disabled. Later launches retain your cheat settings. Your normal game saves, ROMs, states and screen preferences remain in place.

Open Gameplay > Cheats through L2, or use L2+R2. Press A to toggle an option. For best test isolation, close and reopen a title after changing a code-patching cheat, and use only one EXP multiplier. For Paper Jam's field transformations, enable before loading a normal in-game save so its action menu is rebuilt.

The Smart Second Screen remains available under L2 > Screens > ONE SCREEN. R2 shows or hides the second display. Touch Size supports 20–60%, Touch Opacity supports 20–100%, and Touch Position offers nine anchors. The default size is 25% for new profiles.

## Included completed gameplay work

All three US titles have Infinite HP, Infinite BP, Fixed Coins 20000, and 20x, 40x, 60x and 80x EXP. All 12 EXP multiplier victory-screen trials passed on Windows. Resource behavior differs by title: Dream Team periodically refills to the maximum; Paper Jam and Superstar Saga protect player battle resources against decreases, with healing permitted.

| Game | Field transformation options verified in isolated gameplay |
|---|---|
| Dream Team (US Rev 1) | Spin Jump, Side Drill, Ball Hop, Hammer, Mole Mario and early Luiginary Ball. Independent real-world and dream-world unlock entries are included. |
| Paper Jam (US) | Trio Grab, Trio Drill and Trio Glider. The runtime unlock must be enabled before loading the normal save. |
| Superstar Saga + Bowser's Minions (US) | Fire, Thunder, Dash and Tickle were enabled before acquisition and executed. Earlier moves were observed naturally at the test checkpoint. |

The optional transformation unlocks are experimental, disabled by default. Dream Team Mini Mario and remaining dream-world actions, Superstar Saga pre-hammer acquisition, subsequent story tutorials and long-term progression still need verification. All special-attack unlocks and automatic action commands remain in development. The earlier optional recovery, shields, Giant Battle and Battle Ring entries are retained when applicable. Fixed 20,000 Coins replaces the earlier currency and fixed-EXP entries in this update.

No ROMs or saves are included. The matching cartridge IDs and hashes are listed in `mod-pack/cartridges.json`. The game-specific tests used isolated Windows saves; Steam Deck gameplay testing is still pending.

Optional manual cheat reinstallation is available from the `mod-pack` folder with `python3 install.py --disable-all` while the app is closed.


## Experimental combat commands

Two optional per-game entries, Automatic Hammer Commands (test) and Automatic Jump Commands (test), are disabled by default. Hammer timing earned Excellent twice per title in isolated Windows native-core gameplay. Jump timing earned Excellent twice per title in live prototypes; native integration is experimental. Special attack unlocks, special timing, dodges and counters remain unverified. Existing cheat files are backed up during migration; review your enabled settings after updating.

## Partners in Time (Europe) test integration

The fourth game is supported by melonDS. CRC32 3184FBC4, game code ARMP revision 0. Fixed Coins 20000 was verified through the isolated DS save-state: control 0, enabled 20000 at guest address 0233C4A4. The bundled entry starts disabled. Open Gameplay > Cheats or press L2+R2 in-game. Toggle each option with A, and press B to close. All four HP refill fields were verified with deliberately injured copies of the Vim Factory save. Control: Mario 8/27, Luigi 9/37, Baby Mario 10/24, Baby Luigi 11/30. Enabled: all four restored to full. Ten Bros. Items inventory slots were verified by an isolated depleted-inventory comparison (counts 1 through 10 restored to 99). During the Kamek battle, a guarded HP refill restored all four seeded damaged actors from 8, 9, 10, and 11 to 40, 48, 35, and 38. Enemy damage to Mario was observed at 28 HP in the control and 40 HP with the guard. The Green Shell count fell 53 to 52 to 51 in the battle control, and remained 99 for both paired attacks with refill enabled. The native EXP multipliers 20x, 40x, 60x and 80x each passed the Kamek victory test against the natural 130 EXP reward. They awarded 2600, 5200, 7800 and 10400 to each of the four characters, respectively. Enable one multiplier and the core applies the reward once per detected victory. The DS core supports single screen, side-by-side, stacked and other layouts through its own screen settings. Bowser's Inside Story was removed from this update at the user's request.

## Interface update

Partners in Time now uses a lower-right second-screen inset in ONE SCREEN and PICTURE IN PICTURE. Press R2 to show or hide it. The shared settings overlay uses the full page without the Pokémon companion tab bar. All four library covers are supplied from Libretro's public thumbnail archive.

The four-game baseline removes legacy Pokémon gameplay options from the in-game settings. Cheats remain available in Gameplay for every supported game. Partners in Time also retains Instant Text and DS CPU Boost where offered.
