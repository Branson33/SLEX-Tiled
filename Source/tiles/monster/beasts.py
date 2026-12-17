"""Pilot bestiary. Each matrix is an original pose at native tile resolution.

Dots mark the classic slate background. # is the original black ink.
A key is always a (symbol family, exact display name) pair, never a game slot.
"""
def drawings():
    out = {}
    def draw(family, name, reason, grid):
        key = (family, name)
        rows = grid.split()
        width = max(map(len, rows))
        if key in out or width > 16 or len(rows) > 16:
            raise ValueError((key, width, len(rows)))
        left = (16 - width) // 2
        top = (16 - len(rows)) // 2
        canvas = ['.' * 16 for _ in range(16)]
        for y, line in enumerate(rows):
            canvas[top+y] = ('.' * left + line).ljust(16, '.')
        pixels = ''.join(canvas).replace('.', 'M').replace('#', 'A')
        if len(pixels) != 256 or any(p < 'A' or p > 'Z' for p in pixels):
            raise ValueError(key)
        out[key] = pixels, reason

    draw('dog', 'baby husky',
         'A gray pup sits on oversized paws. The snow mask and small icy breath hint at its freezing bite.', """
       .##....##
       .#R#..#R#
       .#UQ##QU#..Z
       .#QQNNQQ#..BZ
       #QQNQQNQQ#
       #N#BNNB#N#..Z
       .#NN##NN#..BNB
       ..#N#UN#....B
       ..#QNNOQ#.##
       .#RQNOOQR#N#
       .#RQOQQQRQN#
       .#NN#NN#O##
       ..######""")

    draw('dog', 'evasive fox',
         'The red fox slips into a flat running leap with a white brush streaming high behind it.', """
       ....#........###
       .#..##.....##ON#
       .##.#D#...#DNN#
       .#D#DD#####CDY#
       .#CDDCCDDDDDY#
       #D#DCDDDYYDY#
       #OOONDYYY#Y#
       .###NON##D#
       ..#D###..#Y##
       .#Y#......#YY#
       .##........##""")

    draw('dog', 'xof',
         'The name reads like fox backwards. A red fox looks back over its own curled brush, with false eyes for the hallucinatory bite.', """
       .W..#.....#..I
       ...#D#...#D#
       ...#CD###CD#
       .I.#DDCCCDD#.W
       ...#W#DDD#I#
       ...#NODDDON#
       ....#NN#NN#
       ...#DY###Y##..
       ..#DDYDDCY#N#
       .#CDDYYDD#NW#
       .#DD######NO#
       .#YDDCCDCCI#
       ..#YYDDDDY#
       ...#######""")

    draw('dog', 'fog dog',
         'A red muzzle forms at the leading edge of a floating cloud. Curling mist replaces the feet of this engulfing, unsolid dog.', """
       ...#..#.....OO
       ..#D##D#...OP
       ..#CDDYY##.P##
       .#N#DDCCDD###QP
       ##OOOYDDDYYQP#O
       #Y###DDNNDDYQ#
       .N.#DYNOOPDDDR
       ..#Y#N#YQ#YDYQO
       ..##O.#QP.OYQPO
       ....P#.P...QP.
       ..OP.....OP""")

    draw('dog', 'skeletal hound',
         'A long black spine links an ivory skull and pelvis. Gaps between ribs and a pale blue eye keep the undead hound legible.', """
       ...#.........##
       ..#O#.......#O#
       .#NNN#######Q#
       .#Z#OONONONO#
       #NNNO##O#O#NO#
       #O#O#O#N#N#O##
       .N#.#O#O#O#N#
       .#O##O#####O#
       ...#N##...#Q##
       ...#O#.....#N#
       ..#ON#....#ON#
       ..####....####""")

    draw('feline', 'fluffy cat',
         'The broad brown ruff has pointed tufts on both cheeks. A high plumed tail and two tiny forepaws distinguish its seated pose.', """
       .#.....#...##
       .#L#.#L#..#XK#
       .#KKXKK#.#XKJ#
       #K#XK#XK#.#KJ#
       #XLGJGLK#.#KJ#
       .#LOJOL#..#KJ#
       #KXLXLXK##KJ#
       .#XLLLKKKJJ#
       #KKLOLXKJKJ#
       .#JJLKJKJJ#
       .#OO#OO#JJ#
       ..########""")

    draw('feline', 'lazy cat',
         'Low cyan shoulders, shut eyes and a stretched paw let the cat use its laziness claw without getting up.', """
       .#...#..#####
       .#W##W##ZWWWV#
       .#WWWWWWVWWVV#
       #W##W##VWWVVV#
       .#ZO#OZVV###VW#
       #OZZZ#WWV#..#V#
       .####OZZ#####V#
       ....####VVVVV#
       ........#####""")

    draw('quadruped', 'imipig',
         'I read its imitation call and mirror headbutt as a black pig with a polished brow. The paired pale reflections frame a broad pink snout.', """
       .##.......##
       .#UR#####RU#
       .#R#PZQNP#R#
       ..#QZPZQZQ#
       .#RRRQQQRRR#
       .#N##RRR##N#
       .#RR#LLL#RR#
       .##LU#U#UL##
       ..#YLUUULY#
       ..#R#####R#
       ..##R###R##
       ...##...##""")

    draw('quadruped', 'mini elephant',
         'A curled trunk, small ivory tusk and enormous folded ear carry the likeness at half scale. Stout gray legs are planted for its slow headbutt.', """
       .....####....
       ...##OQQQ####
       ..#OQ#OUUQQQQ#
       .#QQQ#QUUQQQR#
       .#Q#QQ#UQQQQR##
       .#QQRQQ#RQQQR#R
       .#Q#NO#QQQQQR##
       .#Q#N.#QR##QR#
       ##R#..#QR##QR#
       #Q#...#OO##OO#
       .#....###..##""")

    draw('rodent', 'church mouse',
         'A small brown thief crouches over a coin. The round ear and curling tail leave space to show the gold-stealing bite.', """
       ....##..
       ...#UL###...##
       ...#ULKKJ#.#LL#
       ..#XKJKKJJ#L##.
       .#K#KJLJJJ##
       #UOLO#JJJ#
       .#HH#LL##
       .#XX####
       ..##""")

    draw('unicorn', 'winged white unicorn',
         'The long gold horn leads a leaping white horse. A fan of separate white and blue-shadowed flight feathers rises above the mane.', """
       ......##......N#
       .X....#N##..#NZ#
       .HX#..#NN###NN#
       ..#H##.#NNNNZ#
       ..#NNN##NNZZNP#
       .#N#NPZ#NZNNNP#
       #NNNPZNZ#ZZP###.
       #PQ#NNNZNPZNZ#NN
       .##.#NNNNNZPN#Z#
       ...#ZZNNZZ##NZ#
       ..#NN#P###.#NP#
       .#N##NZ#..#PP#
       .#X#.#N#...#ZX#
       ..#..#X#....###
       ......#""")

    draw('unicorn', 'blue nightmare',
         'The electric-blue horse has a jagged ice mane and frozen muzzle. One raised hind hoof winds up its kick.', """
       ...#.#..Z.....
       ..#B#B#Z#......
       ..#ZBBBW##....Z#
       ..#BNEBBWW#..#B#
       .#BBBBEB#Z###ZB#
       #ZP#BBE#BBBBBE#
       .Z#.#BBEBEBBE##.
       Z...#BBEBEEEBE##
       ...#EBBEEE#EBBP#
       ...#BB####.#BE##
       ...#B#....#BB#..
       ..#BP#...#BP#...
       ..###....###....""")

    draw('bat', 'one-winged bat',
         'One brown membrane fans out from the right shoulder. Tilted ears and dangling feet show how this tiny flier balances.', """
       ..........####
       ........##XKJ#
       ..#...##KKJJ#
       ..#K##XKJ#JJ#
       #.#KKKKJ#J#J#
       #KK#HKJ#JJ#J#
       .#H#NJJ#J#.#.
       ..#KJKJ##
       ...##J#
       ...#.#""")

    draw('bat', 'mohat',
         'I gave this shrieking black bat an open pink mouth and long swept wings. Sharp wing tips suggest its exceptional speed.', """
       ##............##
       #R##........##R#
       .#PR#......#RP#
       .#R##.#..#.##R#
       ..#RR##RR##RR#
       ..#R##H##H##R#
       ...##RN##NR##
       ...###RUUR###
       ...#.#RUUR#.#
       ......#RR#
       .......##""")

    draw('dragon', 'tiny dragon',
         'A round brown hatchling sits with wings absent. It has a kitten-like face for its mew, a single fang and a curled tail.', """
       .#..#....
       .#K#X#..
       .#XXKK#..
       #KK#XJ#..
       #LOLKJ#.#
       .#N###.#X#
       .#YL#K#KK#
       ..#OLXK#K#
       ..#OJ#KJJ#
       ..#LL#L##
       ...####""")

    draw('dragon', 'fiery drakken',
         'A hot red flier hovers on two upturned wings. A single ember of fire fits its tiny breath attack.', """
       .....#......##
       .....#D#...#C#
       .....#CD#.#CD#
       ...##.#DD##DY#
       ..#DC##D#CDC#
       .#DH#CDDCDY#
       .#YDDDY#YYD#
       CH#N##D#..#D#
       .X..#Y#....#D#
       .....#......#""")

    draw('dragon', 'baby golden dragon',
         'A round gold belly sits under a short muzzle and a small folded wing. Its mouth shows the bite it has before gaining light breath.', """
       ..##..#.....
       ..#H##X#..#.
       .#NHXXK#.#H#
       #HH#HXK##HX#
       #XHHXX##XKK#
       .#N###XXK#X#
       .#XXHX#X#X#
       ..##OHXKX##..#
       ...#NHXKHX#.#H#
       ...#OXX#XK##X#
       ..#OKKO#OKXK#
       ..##########""")

    draw('dragon', 'adult golden dragon',
         'A huge ridged gold wing arches over the open jaws. A white ray, raking foreclaw and whip tail show the adult attack set.', """
       .........#####..
       .......##NHX#...
       ....#.#NHX##....
       ...#H##HX#K#....
       ..#HHXXK#K#X#.#.
       .#HN#HHXK#K###X#
       .#XHHXXKHXKX##X#
       #NN###HXHHHX##X#
       NHN#Y#NOHXXXKXK#
       .#N###NOHXKXXK#.
       .#XKK#OOXXKX##..
       ..###XNN#K#K#...
       ....#NN#KX#X#...
       ......#HKX##K#..
       .....#NNN##NNN#.
       .....####.####..""")

    draw('dragon', 'three-headed hydra',
         'Three orange heads on separate heavy necks converge above one wide swimming body. Pale teeth and yellow eyes hint at a frightening gaze.', """
       ......###.......
       .....#CXK#......
       .....#H#CK#..##.
       .###.#KCN##.#XC#
       #XCK#.##C#.#C#H#
       #H#K#..#K#.#NCK#
       #KCC#..#C#..#C#.
       .N#K#..#K#.#CK#.
       ...#C##CX##CK#..
       ...#KXCCCXKK#...
       ..#CKCCKKCCCK#..
       .#KKCXXCCKCCKK#.
       #OW#CKKKKKKK#WZ#
       ..WZ#WWWWWW#ZW..""")

    draw('snake', 'two-headed snake',
         'Two green necks fork above a short low coil. Left and right bites emerge from the same small body.', """
       ..###.....##
       .#GFG#...#GF#
       #GHFF#..#FGHG#
       #FF#F#..#F#FF#
       .D.#G#.#GF#.D.
       ...#F##GF#....
       ..#FGFGF##..#.
       .#GF####FG##G#
       .#FFGFGFFFGF#
       ..##########""")

    draw('snake', 'three-headed snake',
         'Three red snake heads fan up in a crown. Each eye gets a distinct color for the three different gazes above the venomous coil.', """
       ......###.......
       .....#CDC#......
       .###.#WDY#.###..
       #CDD##DDY##DDC#.
       #H#D#.N#D#YD#I#.
       #DDY#..#Y#.#DD#.
       .N#D#.#DD#.#YN..
       ...#D#YD###DY#..
       ....#DDDDYY#....
       ..###YDDY###....
       .#DCD####DCD##.#
       #CDYYDDCDYDDDY#D
       .#YY#####YYYDDY#
       ..##.....######.""")

    draw('eel', 'tiny goldfish',
         'A rounded yellow swimmer has a tiny parted fan tail, one black eye and a pale belly. No teeth or attack effects.', """
       ...##.....
       ..#XX#..##
       .#HHHX##H#
       #H#HXXHHX#
       #NOHHX##X#
       .#OOX#..##
       ..###""")

    draw('eel', 'snipehaha',
         'I interpreted this tiny flying swimmer as a black needlefish. A swept sail fin rises above the snout that aims its thin beam.', """
       ........##...
       .......#P#...##
       ......#PR#..#R#
       ....##PR##.#R#
       WZW#RWHR####P#
       ....###PRR#####
       .......#R#..#R#
       ........#....##""")

    draw('eel', 'laser shark',
         'The tall dorsal fin and crescent tail frame a gray shark. I read its weapon attack and name as a small red-tipped emitter.', """
       ........#.......
       .......#Q#....##
       .....###RQ#..#Q#
       ..D##PPP#Q#..#Q#
       ...##RRR##Q##Q#.
       ..#OQQRQRQQQRQ#.
       .#Q#QQRQRQQQR#..
       #QQQQQQQPPQQRQ#.
       .##NNNOOPP###Q#.
       ..#R###OPPQ#.#Q#
       ..#NNN###PQ#..##
       ...###...##.....""")

    draw('lizard', 'pinball newt',
         'A bright yellow newt banks off a white impact spark. Its bent tail and spread toes suggest a bouncing arc through the air.', """
       ..N......###..
       .NHN....#X#H#.
       ..N..#..#HXX#
       .....#H#HX##..
       ....#XHH#.....
       ...#HHX#H#....
       ..#XXH#.#H#...
       .#X#H#...#....
       #H#.#H#.......
       .#X#.##.......
       ..##..........""")

    draw('lizard', 'sqaaker',
         'I read the tiny amphibian with a mumbling call as a squat green frog. A pale, puffed throat hangs below the broad mouth.', """
       ..##...##
       .#HN###NH#
       .#F#GGG#F#
       .#GFFFFFG#
       .#F#####F#
       #GF#ONNO#G#
       #FF#NOOO#F#
       .#G#OOO#G#
       .##G###G##""")
    return out
