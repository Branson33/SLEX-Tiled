#!/bin/bash
set -euo pipefail
unset PYTHONOPTIMIZE PYTHONPATH
export PYTHONDONTWRITEBYTECODE=1 LC_ALL=C.UTF-8
cd "$(dirname "$0")"
here=$PWD
export SLEX_PORT_TOOLS="$here"
if [[ -n "${SLEX_STAGE:-}" ]]; then
 work="$SLEX_STAGE"
 [[ "$work" = /* ]] && mkdir "$work" || exit 1
else
 work=$(mktemp -d)
fi
stage(){ printf '\n== %s ==\n' "$1"; }
echo "Build directory $work"
stage "Inspecting SLEX source"
python3 "$here/sourcezip.py" "${1:-$here/SLASHEM-Extended-master.zip}" "$work"
export SLEX_SAVE_TAG="$(cat "$work/storage-tag")"
stage "Compiling game data"
cp -r "$work/SLASHEM-Extended-master" "$work/native"
cp data "$work/native"
(cd "$work/native"; bash data;cd util; ./makedefs -a; ./makedefs -z; ./makedefs -f; ./makedefs -m)
dest="$work/SLASHEM-Extended-master"
mkdir "$dest/build"
cp cc game port sizes.c "$dest/build/"
cd "$dest"
cp ../native/include/{date,filename,pm,onames,verinfo,vis_tab}.h include
cp ../native/src/{monstr,vis_tab}.c src
chmod +x build/cc
stage "Applying the Windows port"
bash build/port
python3 "$here/align.py"
python3 "$here/hooks.py"
python3 "$here/locks.py"
python3 "$here/desktop.py"
build/cc -c "$here/trace.c" -o build/trace.o
cp "$here/tiles/oracle.h" "$here/tiles/bridge.h" "$here/tiles/zone.h" "$here/tiles/itemgate.h" "$here/tiles/inventory.h" include/
gcc -w -I../native/include "$here/tiles/list.c" ../native/src/{monst,objects}.o -o build/extract
build/extract > build/entities.tsv
gcc -std=gnu89 -w -I../native/include "$here/tiles/relic_list.c" -o build/extract_relics
build/extract_relics > build/artifacts.tsv
stage "Matching sprites and building the registry"
(cd include && python3 "$here/tiles/atlas.py" .. ../build/entities.tsv "$work/Workshop")
coverage=()
if [[ "${SLEX_FULL_ART:-0}" = 1 ]];then coverage=(-DSLEX_FULL_ART);fi
gcc "${coverage[@]}" -w -std=gnu89 -Iinclude "$here/tiles/test.c" ../native/src/objects.o -o build/testmap
build/testmap
(cd build && python3 "$here/tiles/icon.py" "$work/Workshop" && "${ZIG:-zig}" rc /fo hero.res hero.rc)
stage "Building the renderer and Windows game"
python3 "$here/tiles/hook.py"
python3 "$here/tiles/shortcuts.py"
build/cc -c "$here/tiles/view.c" -o build/view.o
bash build/game
stage "Checking compiled Windows tables"
python3 "$here/verify_win_tables.py" build/objects.o build/monst.o build/entities.tsv
# Produce an optional compatibility executable. Only the data definitions,
# storage paths and tile presentation differ from the corrected edition.
legacyflag=()
if [[ "${SLEX_BUILD_50:-0}" = 1 && -z "$SLEX_SAVE_TAG" ]];then
legacyflag=(--old)
gcc "${coverage[@]}" -DSLEX_V50 -w -std=gnu89 -Iinclude "$here/tiles/test.c" ../native/src/objects.o -o build/testmap50
build/testmap50
mkdir legacy
for src in src/objects.c src/monst.c src/files.c sys/share/pcmain.c win/tty/wintty.c "$here/tiles/view.c" "$here/trace.c"; do
  build/cc -DSLEX_V50 -c "$src" -o "legacy/$(basename "$src" .c).o"
done
objs=()
for f in build/*.o;do
 v=legacy/$(basename "$f")
 if test -e "$v";then objs+=("$v");else objs+=("$f");fi
done
build/cc "${objs[@]}" build/hero.res -lgdi32 -lwinmm -luser32 -ladvapi32 -o legacy/Continue-5.0.exe
python3 "$here/verify_win_tables.py" --old legacy/objects.o legacy/monst.o build/entities.tsv
mkdir -p "$work/Compatibility"
build/cc -std=gnu11 -DSLEX_V50 -Wl,--subsystem,windows -Os "$here/desktop.c" build/hero.res -luser32 -o "$work/Compatibility/Continue Tiled.exe"
cp legacy/Continue-5.0.exe "$work/Compatibility/"
cp "$here"/{Continue-5.0.cmd,Continue-5.0.txt} "$work/Compatibility/"
cp "$here"/license win/share/tile.doc "$work/Compatibility/"
fi
stage "Packaging game files and catalogs"
for f in nhdefkey nh340key nhraykey; do build/cc -DBUILD_DLL -shared sys/winnt/$f.c -o build/$f.dll -luser32;done
if [[ -n "${legacyflag[*]}" ]];then cp build/*.dll "$work/Compatibility/";fi
mkdir -p ../SLEX/save
cp build/*.dll build/SLEX.exe dat/{opthelp,license} ../SLEX/
cp ../native/dat/nhdat ../SLEX/nhshare
touch ../SLEX/{record,perm,logfile,xlogfile,livelog}
# This port selects its window system before reading options. An explicit
# windowtype makes SLEX stop at a bad-syntax dialog on a clean install.
printf 'OPTIONS=color,number_pad:1,toptenwin\r\n' > ../SLEX/defaults.nh
build/cc -std=gnu11 -Wl,--subsystem,windows -Os "$here/desktop.c" build/hero.res -luser32 -o "../SLEX/SLEX Tiled.exe"
cp "$here"/Play.cmd win/share/tile.doc ../SLEX/
cp "$here"/PLAYER.txt ../SLEX/README.txt
python3 "$here/Controls/guide.py" ../SLEX/SLEX-Controls.html
cp win/share/{objects,other,monsters}.txt ../SLEX/
python3 "$here/tiles/preview.py"
cp SLEX-Tile-Preview.html ../SLEX/
cp "$work/Workshop/SLEX-Workshop.html" ../SLEX/
gcc -std=c11 -Iinclude "$here/tiles/test_zones.c" -o build/test_zones
build/test_zones
python3 "$here/tiles/field.py" "$work/Workshop"
cp SLEX-Dungeon-Atlas.html "$work/SLEX/"
python3 "$here/tiles/item_atlas.py" "$work/Workshop"
cp SLEX-Item-Atlas.html "$work/SLEX/"
python3 "$here/tiles/hazards.py" "$work/Workshop" "$work/SLEX/SLEX-Hazards.html"
stage "Validating the Windows executable and game data"
python3 "$here/verify_release.py" "$work" "${legacyflag[@]}"
(cd "$work";python3 "$here/check.py")
python3 "$here/test_lock.py"
gcc -std=c11 -Wall -Wextra -Werror "$here/tiles/test_itemgate.c" -o build/test_itemgate
build/test_itemgate
launchers=("$work/SLEX/SLEX Tiled.exe")
if [[ -n "${legacyflag[*]}" ]];then launchers+=("$work/Compatibility/Continue Tiled.exe");fi
python3 "$here/test_desktop.py" "${launchers[@]}"
python3 "$here/tiles/test_keyrelay.py" "$work/native"
gcc -std=c11 -Wall -Wextra -Werror "$here/tiles/test_oracle.c" -o build/test_oracle
build/test_oracle
python3 "$here/tiles/test_wounds.py" src/hack.c
python3 "$here/tiles/test_panels.py"
cp build/{entities,artifacts}.tsv "$work/Workshop/"
cp include/{date,onames,pm}.h "$work/Workshop/"
python3 "$here/tiles/test_current.py" "$work/Workshop"
python3 "$here/tiles/test_held.py" "$work/Workshop"
python3 "$here/tiles/test_mural.py" "$work/Workshop"
stage "Classifying monsters and checking silhouettes"
python3 "$here/tiles/monster/guide.py" "$work"
python3 "$here/tiles/monster/validate.py" "$work"
stage "Build verified"

