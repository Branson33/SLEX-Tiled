Classic Tiles 6.7    /    Original portrait sheets

Each directory holds the fixed layouts for one part of this collection.
The list.jsonl index ties a sheet position to a stable monster key, a name
and its source palette. Sheet positions are local to these files. They
are independent of the game's table order. Keep the index in that order.

The artists used shared pixel stencils, individual layer selections and
local touch-ups. The lettering is specific to each sheet. A slash starts
a new pixel row. A dot lets the layer underneath show through. The final
A through Z colors are in tiles/pigment.py. M is the dungeon background.

Use python3 -B Portraits/verify.py from Source to assemble the original
layers in a temporary directory and compare every pixel and note against
tiles/monster/portraits.json.gz. Only the finished archive is used by
the updater. For a local override, edit the monster in the Tile Workshop,
export the decisions file, and apply it to the matching source.

These are interpretations of the SLEX entries. Several share a family
of costumes, props or anatomy. The game chooses which species to show.
Dynamic modifiers and individual pets do not get new portrait IDs.
