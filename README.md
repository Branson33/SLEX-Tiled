# SLEX-Tiled
SLEX with a tile for every single entity in the game. Self updating launcher and all.

## 1.2 release project

Independent Windows distribution based on [Amy's SLEX](https://github.com/SLASHEM-Extended/SLASHEM-Extended). The game and update client run without Ubuntu, WSL, Python or a compiler on the player's PC. The Windows launcher uses the built-in Windows PowerShell client for update operations.

**Private development stage.** Public downloads are disabled until the owner reviews the package and approves publication. The private release page requires GitHub access. No credentials are embedded in the player build. The anonymous client needs a public channel before it can install hosted updates.

### For players

Download the complete Windows archive from a release, extract it into a fresh folder and double-click the top-level SLEX Tiled.exe. See [START-HERE.txt](START-HERE.txt) for saves, rollback, channels and script policy. The source checkout is for maintainers. Keep 1.0 and 1.1 installations intact for previous characters.

### For maintainers

1. In **Actions → SLEX Tiled releases**, run **check** on main. Changes to the release workflow, client, CI or source on main also request a build. Scheduled checks are opt-in. Set the repository Actions variable `SLEX_AUTOBUILD` to `true` for checks at minutes 17 and 47 UTC. Check account limits first. Private runs can use Actions minutes and artifact storage. Scheduled runs can be delayed or skipped.
2. An unchanged game revision and port commit skip the build. A new revision has to descend from the recorded upstream history. Every build uses the exact pinned archive. A force-push, incompatible port change or failed test stops the release. Inspect the failed job and any uploaded build log.
3. Linux compiles the data, engine and renderer, tests the game and produces three archives. A separate Windows job checks the update client and launches the application. Only a successful candidate goes to the isolated publisher job with write access. Compiling upstream runs third-party code. Use disposable GitHub-hosted runners and keep credentials out of build and Windows jobs.
4. Test the Experimental package yourself. Run **promote** with the exact build ID to mark it Stable. The ID is printed in the job output and in the tag after `tiled-`. **withdraw** removes a known build from channel selection and attempts to remove its published release. The channel revocation is written first. If release deletion fails, review the release manually. **rebuild** issues a new ID for unchanged source. A withdrawn ID cannot be reused.
5. The separate `channels` branch contains the release catalog. A failed build leaves the previous selections alone. Keep the same repository name and protect main and the publisher workflow. Repository rules must permit the Actions token to publish assets and update the catalog. Use the GitHub Releases page for manual downloads. Validate the Stable channel before public launch.
6. Keep this project private pending distribution review. If the owner later chooses to make the repository public, review licensing, source notices, game content and release history first. Enable `SLEX_PUBLIC_RELEASES=true` only after deciding to publish. Public visibility exposes existing repository contents and releases independently of this flag.

The launcher verifies the client script against a digest compiled into the executable. The client checks TLS, package size and SHA-256 against the selected repository catalog. Publisher account integrity remains part of the trust model. Only the game is updated in place as a new version folder. Client upgrades use a complete archive.

### Local build and QA

Use a fresh x64 Ubuntu environment with GCC, binutils, make, Python 3.10 or later, pexpect and libtinfo6. Install Zig 0.13.0 using the pinned wheel in Source/compiler.txt or set ZIG to the absolute path of an equivalent 0.13.0 binary. The workflow contains the complete tool setup.

```bash
python3 -B ci/restore.py
python3 -B ci/test_channels.py
export SLEX_INPUT="$PWD/Source/SLASHEM-Extended-master.zip"
export SLEX_STAGE="$(mktemp -d)/game"
bash ci/compile.sh
```

The restore step verifies and reassembles the original ZIP and two large artwork inputs from Source/packs. The supplied base is commit 13efc660e71721074e77677bb09cd9dacef52611. For another release use its accompanying upstream.zip and its release.json metadata. Use the invocation in the workflow to package it. The source archive includes the pinned SLEX source, original artwork, port scripts and additions. [NOTICE.md](NOTICE.md) and [LICENSE](LICENSE) accompany the distribution.
