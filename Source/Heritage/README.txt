SLEX Classic Tiles 6.8    /    Heritage sheet

The previous audit identified 268 legacy entries connected by identical
or closely matching outlines. Their original pixels, names and stable
keys are in index.json. The original NetHack tiles are credited in
tile.doc and the bundled license. Only the selected 175 sprites receive
the overpaint in plates.py. The other 93 retain the original graphic.

The first number on each line is the zero-based sheet index. Each pair
after the number sets a two-digit hexadecimal column and row followed
by a literal stencil. A slash advances one row, a dot leaves an original
pixel showing, M paints the background and other letters use the classic
palette in tiles/pigment.py. The note follows the vertical bar.

To verify the original 6.8 installation from Source, run
    python3 -B Heritage/verify.py
This reads Audit and requires GCC to compare each of the 268 outlines
with the rest of the illustrated roster. The updated game only uses
finished pixels, and does not interpret the overpaint at runtime.

To export the revised drawings, supply a new path, for example
    python3 -B Heritage/plates.py /tmp/heritage.json
