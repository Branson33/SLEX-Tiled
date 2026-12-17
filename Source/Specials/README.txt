Classic Tiles 6.8   /   Tilde family

This sheet contains 95 hand-painted tiles on the classic 16 by 16 grid.
Each entry in drawings.txt gives a local reference number, the origin of
the first painted row, a short description, and the literal color rows.
A slash starts another row. A dot preserves the slate background.
The A through Z palette is defined in tiles/pigment.py.

subjects.tsv connects these local references with the original monster
identity keys and names. A sheet reference does not represent a monster
table position. Keep those keys stable across updates. Use the Workshop
for overrides to specific game drawings.

To check every plate against the bundled game catalog, run this inside
the Source directory with Python 3.

    python3 -B Specials/plates.py

Why this family looks different

The source groups these records under S_WORM_TAIL, the tilde class.
The 91 entries before the long worm tail can represent distinct beings
even when their names resemble menu text or game messages. For example,
the living polearm receives a ranseur and bow.row gets a bow and arrows.
Others have bodies or attacks that vary between games. Their drawings
show one interpretation. The names on the screen remain SLEX's own text.

The main references are src/monst.c for the species definitions and
the SPECIAL_PM boundary, src/makemon.c for the class's special handling,
src/mondata.c for glorkum growth, and src/display.c for body segments.
The long worm tail at sheet position 91 keeps its existing segment tile.
The four unique training dummies after it have separate figures. This
sheet changes neither the generation rules nor the game's visibility
checks. It only supplies artwork when the game displays the species.
