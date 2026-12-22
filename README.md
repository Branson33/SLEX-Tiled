# SLEX-Tiled
SLEX with a tile for every single entity in the game. Self updating launcher and all.

## The Living Dungeon · Renderer 1.6 for Windows x64

Independent Windows distribution based on [Amy's SLEX](https://github.com/SLASHEM-Extended/SLASHEM-Extended). The game and update client run without Ubuntu, WSL, Python or a compiler on the player's PC. The Windows launcher saves your channel preference offline. A bundled native helper handles updates, rollback and recovery.

### Explore the dungeon

The new health and mana bars show your current and maximum values. Health pulses at or below 25% when Windows animations are enabled. Click your hero or the bar for attributes and full status.

The creature list follows the visible part of the map. Hover over a row to highlight the creature, then click the row or its tile to inspect without spending a turn. Conditions belong to the individual. Base armor, speed, attacks and innate resistances come from the species. Scroll over a card or list to read more. Press **Esc** to close the card.

Monster health follows the game's wound descriptions. Healers, Scientists, Empaths, Necromancers, Undertakers, Herbalists and Alchemists see a six-section bar. Other characters see it only for creatures that signal pain. Six lit sections mean healthy. The remaining five follow the game's uneven wound thresholds. The list and card never show exact monster HP. A stethoscope still gives its normal reading.

Press **F2** for controls, **F3/F4** to zoom, **F5** to fit the level and **F11** for fullscreen.

### Dungeon lighting

In 1.6, water ripples across connected pools, lava flows beneath cooling crust, ice catches passing highlights and fountains splash into their basins. Light picks out the edges of individual bricks. Dust drifts through lit patches of floor. Visible creatures, equipped heroes and loose items cast small shadows where they meet the ground.

Brief sparks mark hits, spells and injuries. They follow displayed messages, explosion tiles, your own health and the wound bands SLEX already allows. A strike can pass without sparks when the target is ambiguous or the message stays unchanged. The effects never delay your next move.

Press **F6** to cycle through animated lighting, still lighting and the original tiles. The footer shows the current mode. This setting lasts for the current session. If Windows animations are disabled, F6 switches between still lighting and the original tiles.

Room floors flicker blue and corridor sparks follow the colors SLEX draws. When terrain leaves sight, it fades over 200 milliseconds to a slightly less colorful view at 70% brightness. Explored floors keep their softer glow while they remain on your map. The terrain brightens again when you look back. Still mode changes the shading immediately.

Only terrain fades. Remembered loose items disappear immediately when you lose sight of them. The renderer uses SLEX's own map memory and never looks up unseen creatures or items to light a square.

Fountains cast light through clouds and across visible items. Solid walls and closed doors stop the light. Your character casts light only while carrying a lit source such as a torch, candle or lamp. Lighting never extends sight, reveals a covered trap or spends a turn. At tile sizes below 16 pixels the renderer skips particles for readability.

### Play

**Already using a 1.4.x or 1.5.0 launcher?** Open your current top-level **SLEX Tiled.exe** and let the startup check finish. Keep your existing game folders in place. The launcher and renderer have separate version numbers. Look for **TILED 1.6** in the game window.

On both Stable and Experimental, a save or interrupted game in the active build pauses automatic game updates. Play continues that build. Updates resume on the next launch after the run ends. The Update button asks before switching away from a saved character. Launcher updates continue independently.

**New installation** — Download [SLEX-Tiled-Windows-x64.zip](https://github.com/Branson33/SLEX-Tiled/releases/latest/download/SLEX-Tiled-Windows-x64.zip) from the latest Stable release and extract it to a new writable folder. Choose Experimental in the same launcher.

**Upgrading from 1.3, 1.3.1 or 1.3.2** — Close the game and launcher. Download the [1.5.0 launcher patch](https://github.com/Branson33/SLEX-Tiled/releases/download/launcher-1.5.0/SLEX-Tiled-1.5.0-Launcher-Patch.zip) once. Extract it into the folder containing **SLEX Tiled.exe**, **Games** and **Client**. Replace the launcher and merge Client. Leave Games and Releases intact.

**Open SLEX Tiled.exe** to check for launcher and game updates. Wait for the check to finish, then choose Play. If a check fails, your installed copy remains available offline. Set the environment variable `SLEX_OFFLINE=1` to skip startup checks.

On builds with the close fix, confirming a window close without saving returns a loaded character to the last save. Use Shift+S to keep your latest progress. A new unsaved character will be lost.

Rollback and automatic first-launch recovery pause automatic game changes. Press **Update** to resume. See [START-HERE.txt](START-HERE.txt) for save locations and recovery.

| Channel | Game source | When a build is selected |
| --- | --- | --- |
| [Stable](https://github.com/Branson33/SLEX-Tiled/releases/latest) | An official release tag from Amy | Automatically after Windows and gameplay tests, artwork checks and asset verification |
| Experimental | A specific commit on Amy's master branch | After automated tests pass |

Use the channel button to change your preference, then **Update** to install. **Play** works offline. A switch never transfers a character. Each installation keeps its own saves, settings and scores. Keep all earlier folders, especially if you have a game in progress. Back up the entire folder before changing versions.

### How new tiles work

The build compares actual compiled records with a preserved catalog. It binds by family, appearance, name and definition checks. A changed slot alone never determines the picture. Entries missing from a release stay out of its active game tables. The reference artwork remains in the project.

For new ordinary monsters the builder reads anatomy, attacks, names, size, behavior and color. It compares candidate silhouettes with the existing gallery, including mirrored and translated shapes. New bosses and unusual monsters get deterministic portraits with the same palette and silhouette checks. Items are drawn from the visible description until identified. A missing visible map tile gets a provisional icon from its displayed symbol and tint. Hidden identities remain hidden.

The game folder includes **Update-report.html**, **Artwork.json** and **Art-review.json**. The report compares against the bundled artwork baseline. A missing tile or pending review prevents Stable approval. A source or layout incompatibility can stop a build until someone updates the port.

### Maintain releases

Use [SLEX Tiled releases](https://github.com/Branson33/SLEX-Tiled/actions/workflows/release.yml) on main. The [catalog](https://github.com/Branson33/SLEX-Tiled/blob/channels/channels.json) lists the two current selections, any pending official candidate, withdrawals, build IDs and checksums.

1. **check** looks for changes to the selected sources. The public project requests checks at minutes 17 and 47 of each hour UTC. GitHub may delay or skip runs. Set the repository Actions variable `SLEX_AUTOBUILD` to `false` to pause scheduled checks. Manual runs remain available. Changes to the port, client, CI or release workflow on main also request builds.
2. **rebuild** always gives a build a fresh ID. Choose **official** to pin an optional published release tag, or leave the tag blank for the latest official release. **experimental** follows master and checks ancestry independently. A changed tag or rewritten master history requires investigation.
3. Linux builds the game and checks its mappings and gameplay. Windows tests the real launcher, update payload, channel and game window. Separate jobs publish successful builds. A failure in one track leaves the other independent. Keep third-party code in disposable, read-only runners.
4. **promote** selects a tested official candidate by build ID after checking the tag, review counts and all three asset digests. Copy the exact ID following `tiled-` in its release tag. Shared game and renderer changes build on both channels. The latest tested official candidate advances automatically when the artwork checks pass and all three downloads match their checksums. Scheduled checks retry interrupted promotions. Explicitly pinned older releases still require manual promotion.
5. **withdraw** revokes a known ID in the catalog before attempting to remove its release. Affected clients learn of the change on their next update check. If deletion fails, review the release page. Keep repository permissions configured for the publisher to update the catalog branch and release assets.

The launcher verifies Client/Update.exe against a digest compiled into the executable. The client checks TLS, package size and SHA-256 against the selected repository catalog. Publisher account integrity remains part of the trust model. Game updates go into separate folders. The original launcher checks [launcher.json](https://github.com/Branson33/SLEX-Tiled/blob/launcher-feed/launcher.json) at startup. It verifies the patch and both executables, installs newer launcher pairs under Client, and starts the selected launcher. Keep the original top-level executable and Client folder together.

### Local build and QA

Use Go 1.24 or newer for launcher packages. The hosted build pins its toolchain in ci/go-toolchain.sh. Use a fresh x64 Ubuntu environment with GCC, binutils, make, Python 3.10 or later, pexpect and libtinfo6. Install Zig 0.13.0 using the pinned wheel in Source/compiler.txt or set ZIG to the absolute path of an equivalent 0.13.0 binary. The workflow contains the complete tool setup.

```bash
python3 -B ci/restore.py
python3 -B ci/test_channels.py
export SLEX_INPUT="$PWD/upstream.zip"
if [ ! -f "$SLEX_INPUT" ]; then export SLEX_INPUT="$PWD/Source/SLASHEM-Extended-master.zip"; fi
export SLEX_STAGE="$(mktemp -d)/game"
bash ci/compile.sh
```

The restore step verifies and reassembles the original ZIP and two large artwork inputs from Source/packs. The supplied base is commit 13efc660e71721074e77677bb09cd9dacef52611. For another release use its accompanying upstream.zip and its release.json metadata. Use the invocation in the workflow to package it. The source archive includes the pinned SLEX source, original artwork, port scripts and additions. [NOTICE.md](NOTICE.md) and [LICENSE](LICENSE) accompany the distribution.
