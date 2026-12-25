# FullDex Pix — experimental Ultra Sun follower integration

The optional Generation VII Field Follower plugin is created by Aqua_ and distributed unchanged under CC BY-NC-ND 4.0. Original release and instructions: https://gamebanana.com/mods/694400 . License: https://creativecommons.org/licenses/by-nc-nd/4.0/ .

The plugin is loaded only when launching the experimental AppImage with `--followers` (or `PIX_FOLLOWERS=1`) and selecting a recognized Ultra Sun title. The plugin is copied into the selected save directory's Azahar emulated SD card, without replacing a different or conflicting plugin. The normal launch leaves the 3GX loader disabled. A full game restart is required to switch loading modes.

In Steam, add `--followers` to the shortcut's launch options for the first test. Once in the overworld, open PokeDaisy settings, choose Gameplay, then Follower Settings to open Aqua_'s complete settings menu and toggle Follower Pokemon. Alternatively press Start + Select. The AppImage reserves this chord automatically in follower mode. The lead party member should appear when the field permits. Press B to close the menu. Keep normal in-game saves and test first in an ordinary outdoor map. The plugin author supports official Ultra Sun versions 1.0 and 1.2; ROM hacks with changed field offsets may be incompatible.

The original plugin is unmodified. No game or ROM assets are distributed. The user's Sweltering Sun ROM stays local. Testing this particular ROM and the Steam Deck frontend is still required.

## Controller and movement preset

With follower mode enabled, PokeDaisy Auto-Run is suspended to prevent it from injecting B when the D-pad is pressed in the native settings menu. Hold the physical B button while moving to run. Use the directional pad to navigate and A to select. Save in Pokémon itself and disable Resume Games in the APP settings before launching follower mode, because older emulator states can restore a game without the plugin.

The revised preset uses Trail delay 6 frames, Stop gap 35.0, Start moving 60.0, Start running 120.0, Walk speed 14.0, Run speed 45.0, Catch-up boost 2.5 and Teleport at 900.0. Dynamic Follower is off. The previous unmodified fast preset is backed up and replaced. Customized settings are retained. If the follower is stuck jumping with a customized setup, exit the game and back up the existing Gen7FieldFollower.cfg, then copy the bundled revised preset into the plugin folder. Gameplay testing on the Steam Deck is required to verify animation and speed.
