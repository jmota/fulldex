# FullDex Pix — experimental Ultra Sun follower integration

The optional Generation VII Field Follower plugin is created by Aqua_ and distributed unchanged under CC BY-NC-ND 4.0. Original release and instructions: https://gamebanana.com/mods/694400 . License: https://creativecommons.org/licenses/by-nc-nd/4.0/ .

The plugin is loaded only when launching the experimental AppImage with `--followers` (or `PIX_FOLLOWERS=1`) and selecting a recognized Ultra Sun title. The plugin is copied into the selected save directory's Azahar emulated SD card, without replacing a different or conflicting plugin. The normal launch leaves the 3GX loader disabled. A full game restart is required to switch loading modes.

In Steam, add `--followers` to the shortcut's launch options for the first test. Once in the overworld, open PokeDaisy settings, choose Gameplay, then Follower Settings to open Aqua_'s complete settings menu and toggle Follower Pokemon. Alternatively press Start + Select. The AppImage reserves this chord automatically in follower mode. The lead party member should appear when the field permits. Press B to close the menu. Keep normal in-game saves and test first in an ordinary outdoor map. The plugin author supports official Ultra Sun versions 1.0 and 1.2; ROM hacks with changed field offsets may be incompatible.

The original plugin is unmodified. No game or ROM assets are distributed. The user's Sweltering Sun ROM stays local. Testing this particular ROM and the Steam Deck frontend is still required.

## Faster follower preset

First-time follower launches install the tuned settings automatically: Trail delay 4 frames, Start running 80.0, Run speed 90.0 and Catch-up boost 5.0. Dynamic Follower is disabled by default to avoid performance-related disappearing during exploration. Scripted scenes and field transitions can still temporarily hide the follower. Existing follower settings are retained. To apply this preset to a prior v7 install, close the game, back up the file named `Gen7FieldFollower.cfg` in the Ultra Sun plugin folder, then copy the bundled preset there. The menu can still be used to adjust these settings or reset behavior defaults. The faster preset has a valid version-10 configuration checksum, but needs gameplay testing at the new speeds.
