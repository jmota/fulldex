# FullDex Pix 3DS experimental

This AppImage defaults to the PokeDaisy 1.7.2 SDL frontend with its Azahar core built from the pinned source and patched by this repository. Use --fulldex to launch the upstream FullDex launcher.

Place a copy of your decrypted Pokémon Sun cartridge dump in ~/.local/share/fulldex-pix/3ds-experimental/roms (the folder is created on first launch). The backend's native save directory is separate from FullDex. The built-in PokeDaisy controls and screen-layout settings are retained. Select ONE SCREEN for adaptive layout. Touch menus in Gen 7 display both screens without overlap, with delayed dismissal during short state changes, and the manual touch toggle can suppress automatic display until the menu closes. The backend writes pix.log in the experimental directory.

No ROM is required to compile. The build fetches the released GPL source archive and frontend, rebuilds the Azahar emulation core with the Pix changes, and packages them with the original FullDex image. Source and license references are included in the package; the Pix modifications are in this directory. Gameplay and Steam Deck performance are still to be verified.
