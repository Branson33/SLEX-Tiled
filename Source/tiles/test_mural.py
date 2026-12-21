"""Reconcile final tiles with every gameplay reference and the painting log."""
import gzip
import json
import sys
from pathlib import Path

import mural_scene as scene
from registry import check, read, sha, table


def test_joins():
    # The end of a course must meet the same stones on every rotation.
    joint = scene.ground("hwall")[::16]
    check(len(set(joint)) > 1, "Missing wall connector")
    for symbol, exits in scene.WALLS.items():
        p = scene.ground(symbol)
        check(not set(p).intersection("MO"), f"{symbol} shows floor under masonry")
        edges = (p[:16], p[15::16], p[-16:], p[::16])
        for side, edge in zip("nesw", edges):
            check(edge == (joint if side in exits else "A"*16), f"{symbol} broken edge {side}")
    for symbol in ("hcdoor", "vcdoor"):
        check(not set(scene.ground(symbol)).intersection("MO"), f"{symbol} has gaps")
    for symbol in ("hodoor", "vodoor", "ndoor"):
        p = scene.ground(symbol)
        rows = [p[i:i+16] for i in range(0, 256, 16)]
        if symbol != "hodoor":
            check(all(row == "M"*16 for row in rows[6:10]), f"{symbol} blocks east-west travel")
        if symbol != "vodoor":
            check(all(row[6:10] == "MMMM" for row in rows), f"{symbol} blocks north-south travel")
        if symbol == "hodoor":
            check(p[::16] == p[15::16] == joint, "Broken horizontal door jamb")
        if symbol == "vodoor":
            check(rows[0] == rows[-1] == joint, "Broken vertical door jamb")
    check(len(set(scene.TRAP_PLATES.values())) == len(scene.TRAP_PLATES),
          "Duplicate named trap plates")


def validate(root):
    art = read(root / "art.json")
    with gzip.open(root / "mural.json.gz", "rt", encoding="ascii") as f:
        trace = json.load(f)
    check(len(trace) + 1 == len(art), "Missing or extra tile records")
    active = {665}
    for row in table(root / "catalog.tsv"):
        active.add(int(row["tile"]))
    for item in read(root / "items.json").values():
        active.update(x["tile"] for x in item.values() if x)
    active.update(a["tile"] for a in read(root / "artifacts.json"))
    for room in read(root / "rooms.json").values():
        active.update(room["tiles"])
    for sequence in read(root / "effects.json").values():
        active.update(sequence)
    active.discard(0)
    live = set()
    seen = {}
    for t, (kind, design, before, after) in enumerate(trace, 1):
        name, p = art[t]
        check(after == sha(p), f"Final art disagrees with log at {t} ({name})")
        if kind in ("archive", "workshop"):
            check(before == after, f"Protected tile overwritten at {t} ({name})")
        if kind == "archive":
            continue
        live.add(t)
        if kind == "workshop":
            continue
        if kind == "dungeon" and design == "stone":
            check(p == "A"*256, "Unexplored space must stay black")
        else:
            check(len(set(p)) > 1, f"Blank tile at {t} ({name})")
        if after in seen:
            check(seen[after][0] == before,
                  f"Two distinct sprites became identical at {t} and {seen[after][1]}")
        seen[after] = before, t
    check(live == active, f"Gameplay tile coverage mismatch {sorted(live ^ active)[:20]}")
    print(f"PASS {len(trace)} tile records, {len(active)} live, {len(trace)-len(active)} historical")


if __name__ == "__main__":
    test_joins()
    validate(Path(sys.argv[1]))
