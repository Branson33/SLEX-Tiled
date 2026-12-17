# SLEX-Tiled
SLEX with a tile for every single entity in the game. Self updating launcher and all.

## 1.3 for Windows x64

Independent Windows distribution based on [Amy's SLEX](https://github.com/SLASHEM-Extended/SLASHEM-Extended). The game and update client run without Ubuntu, WSL, Python or a compiler on the player's PC. The Windows launcher uses the built-in Windows PowerShell client for update operations.

### Play

From [Releases](https://github.com/Branson33/SLEX-Tiled/releases), open the desired build and download **SLEX-Tiled-Windows-x64.zip**. Extract everything to a fresh writable folder. Start **SLEX Tiled.exe** in the top folder. See [START-HERE.txt](START-HERE.txt) for saves and recovery. A full ZIP is required to upgrade the launcher itself.

| Channel | Game source | When a build is selected |
| --- | --- | --- |
| [Stable](https://github.com/Branson33/SLEX-Tiled/releases/latest) | An official release tag from Amy | After automated tests, complete artwork and maintainer approval |
| Experimental | A specific commit on Amy's master branch | After automated tests pass |

Use the channel button to change your preference, then **Update** to install. **Play** works offline. A switch never transfers a character. Each installation keeps its own saves, settings and scores. Keep all earlier folders, especially if you have a game in progress. Back up the entire folder before changing versions.

### How new tiles work

The build compares actual compiled records with a preserved catalog. It binds by family, appearance, name and definition checks. A changed slot alone never determines the picture. Entries missing from a release stay out of its active game tables. The reference artwork remains in the project.

For new ordinary monsters the builder reads anatomy, attacks, names, size, behavior and color. It compares candidate silhouettes with the existing gallery, including mirrored and translated shapes. Named, unique and boss candidates or uncertain matches can require original artwork. Items are drawn from the visible description until identified. A missing visible map tile gets a provisional icon from its displayed symbol and tint. Hidden identities remain hidden.

The game folder includes **Update-report.html**, **Artwork.json** and **Art-review.json**. The report compares against the bundled artwork baseline. A missing tile or pending review prevents Stable approval. A source or layout incompatibility can stop a build until someone updates the port.

### Maintain releases

Use [SLEX Tiled releases](https://github.com/Branson33/SLEX-Tiled/actions/workflows/release.yml) on main. The [catalog](https://github.com/Branson33/SLEX-Tiled/blob/channels/channels.json) lists the two current selections, any pending official candidate, withdrawals, build IDs and checksums.

1. **check** looks for changes to the selected sources. The public project requests checks at minutes 17 and 47 of each hour UTC. GitHub may delay or skip runs. Set the repository Actions variable `SLEX_AUTOBUILD` to `false` to pause scheduled checks. Manual runs remain available. Changes to the port, client, CI or release workflow on main also request builds.
2. **rebuild** always gives a build a fresh ID. Choose **official** to pin an optional published release tag, or leave the tag blank for the latest official release. **experimental** follows master and checks ancestry independently. A changed tag or rewritten master history requires investigation.
3. Linux builds the game and checks its mappings and gameplay. Windows tests the real launcher, update payload, channel and game window. Separate jobs publish successful builds. A failure in one track leaves the other independent. Keep third-party code in disposable, read-only runners.
4. **promote** selects a tested official candidate by build ID after checking the tag, review counts and all three asset digests. Copy the exact ID following `tiled-` in its release tag. The project owner authorized the first 2.99 approval on the 1.3 migration push only, contingent on both tracks passing. Future candidates require manual approval.
5. **withdraw** revokes a known ID in the catalog before attempting to remove its release. Affected clients learn of the change on their next update check. If deletion fails, review the release page. Keep repository permissions configured for the publisher to update the catalog branch and release assets.

The launcher verifies the client script against a digest compiled into the executable. The client checks TLS, package size and SHA-256 against the selected repository catalog. Publisher account integrity remains part of the trust model. Only the game is updated in place as a new version folder. Client upgrades use a complete archive.

### Local build and QA

Use a fresh x64 Ubuntu environment with GCC, binutils, make, Python 3.10 or later, pexpect and libtinfo6. Install Zig 0.13.0 using the pinned wheel in Source/compiler.txt or set ZIG to the absolute path of an equivalent 0.13.0 binary. The workflow contains the complete tool setup.

```bash
python3 -B ci/restore.py
python3 -B ci/test_channels.py
export SLEX_INPUT="$PWD/upstream.zip"
if [ ! -f "$SLEX_INPUT" ]; then export SLEX_INPUT="$PWD/Source/SLASHEM-Extended-master.zip"; fi
export SLEX_STAGE="$(mktemp -d)/game"
bash ci/compile.sh
```

The restore step verifies and reassembles the original ZIP and two large artwork inputs from Source/packs. The supplied base is commit 13efc660e71721074e77677bb09cd9dacef52611. For another release use its accompanying upstream.zip and its release.json metadata. Use the invocation in the workflow to package it. The source archive includes the pinned SLEX source, original artwork, port scripts and additions. [NOTICE.md](NOTICE.md) and [LICENSE](LICENSE) accompany the distribution.
