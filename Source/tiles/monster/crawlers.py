"""Original 16x16 studies of SLEX's S_ANT and S_SPIDER monsters.

Each row is a literal pixel run in the game's A-Z palette. Dots are the
common slate ground (M). A trailing run of ground may be omitted. The
family/name pair stays stable when a new monster is inserted upstream.
"""


def drawings():
    images = {}

    def paint(name, brief, rows):
        key = (family, name)
        lines = rows.split()
        if key in images or not (1 <= len(lines) <= 16):
            raise ValueError(key)
        for y, row in enumerate(lines):
            if len(row) > 16 or not all(c == '.' or 'A' <= c <= 'Z' for c in row):
                raise ValueError((key, y, row))
        pixels = ''.join(row.ljust(16, '.').replace('.', 'M') for row in lines)
        images[key] = (pixels.ljust(256, 'M'), brief)

    family = 'ant'

    paint('techant',
          'A winding stem and brass clock abdomen suggest the technique delay inflicted by its bite.', """
    .
    .
    ..........AA
    ..........AXA
    .A..A....AAAAA
    ..A.A...AXONOJA
    ...AA..AXONANJJA
    ...AAA.AXNOAAOJA
    ..AXKAAAXONNNXJA
    .ANJAKJAAJXXXJA
    A.AAAJA.AAJJJA
    .A.A.A.A.AAAA
    ..A..A..A.A.A
    .A..A....A...A
    """)

    paint('trainant',
          'A squat smokestack, linked shells and wedge-shaped jaws turn the training pun into a tiny locomotive.', """
    .
    ...Q.NQ
    ....NQ
    ...AAAA
    ....KJ....A..A
    ..A.AA..AAA.AAA
    ...AA..AXKJAXKJA
    ..AXKAAAJXJAJXJA
    ..AHJKJAJJJAJJJA
    .AAXJAAAAAAAAAA
    .AKAAOA.AOA.AOA
    AJA.AA.AAA.A.A
    AA.A..A...A...A
    """)

    paint('mimic ant',
          'A false eye dominates the white folded abdomen. Find the real, much smaller face tucked under the front.', """
    .
    .
    .........AA
    ........ANOAA
    .......ANNNNOA
    ......ANOAAANOA
    .....ANOANAAANOA
    .A..AANOAAAAANOA
    ..AA.ANNOAAANOA
    ..ANOAONNNNNOA
    .ANAAAOPOOOOA
    A.AAA.PAAPAA
    .A..AA..AAA.A
    ...A..A.A..A.A
    """)

    paint('wallworker ant',
          'The terraced load of gray masonry echoes its ability to turn terrain into rock wall.', """
    .
    .
    ......AAAAA
    .....ANOQQA
    ...AAAAAAAAAA
    ...ANQQANQQRA
    ...AQRRAQRRAA
    .A.AAAAAAAAA
    ..AA.AQA..AAA
    .ANOAQQAAAQONA
    .AAQAARAAPQRRA
    A.AA.AA..AAAA
    .A..A.AA.A..A
    ...A..A.A....A
    """)

    paint('worker ant',
          'A low gray worker grips a fresh cut leaf. The light load leaves its narrow waist exposed.', """
    .
    .
    .GFF
    .FGGF
    ..FGGF
    ...FF.A..A
    ....F..AA
    ....FA.AAA..AAA
    ....AANQQAAANOQA
    ...A.AAQRQAAQRA
    ....A.AQA.A.AA
    .....A.AAA.A.A
    ....A.A..A..A.A
    """)

    paint('giant worker ant',
          'A wide brown head, large forked mandibles and a heavy banded abdomen give this worker more mass.', """
    .
    ..AA....A
    ....A..A
    .....AA
    ...AAAAA
    ..AXKKKJA..AAA
    .AXLKKJJA.AXKJA
    AAKNAKJA.AXLJKJA
    A.JJJAAAAXKJAKJA
    AA.JAAKJAAJJJJA
    .AAA.AJAA.AAAA
    ..A.AAA.AA.AJA
    .A..A.A.A.A..A
    ...A..A..A....A
    ..A..A....A...A
    """)

    paint('fire ant worker',
          'A red worker rears up to exhale a yellow flame. The low back plates stay clear of the fire.', """
    .
    .
    .D...A...A
    .CD...A.A
    .DHC..AAA
    C.HDCACDDA
    .CHHADNADYA
    C.HC.ADYAA..AA
    .CD..AAADAAACDA
    .D....ADYAACDDY
    .....A.AAAYDDYA
    ....A..AA.AYYA
    ......A...AAA.A
    .....A...A.A..A
    ........A...A.A
    """)

    paint('metal fire ant',
          'Riveted steel seams surround a red-hot core. The glow sits on the cutting jaw where the fire bite lands.', """
    .
    .
    ...A..A
    ....AA....AAA
    ...AAAA..ANOPA
    ..ANPRA.ANPPNPA
    ..APDDAAAPDDPDA
    C.ADAAPPAADDPDA
    .CHDYAARAAPPPPA
    HCAAAAPA.AARRA
    .D.A.AA.A.AAA
    ..A..A.A.A..A
    .A..A...A.A..A
    """)

    paint('winged soldier ant',
          'Two swept wings lift a bright blue soldier. Its tapered abdomen ends in a pale poison sting.', """
    .
    ............AA
    ......AAA..ANOA
    ......ANPAANOA
    ...A..AOPANPA
    .A.A...APOPA
    ..AA...APPA
    ..ABBA.AAA..AAA
    .ANAEABBAAABZBEA
    A.AABAEAAAAEBEEA
    .A.A.AA.A.AAAAE
    ...A.A.A.A....O
    ..A.A...A.A....O
    """)

    paint('real soldier ant',
          'A sidearm tucked against a grounded blue soldier references the pistol in its starting kit.', """
    .
    .
    ......A...A
    .......A.A
    ......AAAAA
    .....AZBBBEA
    ....AABBBBEAA
    .....ANAEBEA.AA
    AAAAAAAADA.ABZBA
    ANQPQPAABEAAEBEA
    AAAAARA.AEAAAEE
    ....ARA.AA..AAA
    ....AA.A.AA.A.A
    ......A.A..A...A
    """)

    paint('shock ant',
          'Raised feelers arc with electricity above a turquoise shell. A flash at the jaws marks the shock bite.', """
    .
    .......N
    ......NH...H
    ...A.HNNNHH
    ....AN...HA
    .....A..A
    ....AAAAA..AA
    ...ANWWVA.ANWA
    .H.AWAAVAAWWWVA
    HNHAWVVAAAVVWVA
    .HNAA.AWA.AVVA
    NH..AA.AA.AAA
    ...A..A..A.A.A
    ..A..A..A...A.A
    """)

    paint('giant grasshopper',
          'An angular knee rises well above its folded green wings. A long hind leg braces for a leap.', """
    .
    .A
    ..AA......AA
    A...A....AGFA
    .AAAAA..AGFFA
    ..AGGAAAGFAVA
    .ANAFFAGFFA.FA
    .AGGFFFGFAAA.A
    ..AFFGGFVVVFAA
    ...AAFVAFFVFFFA
    ....AAAF.AAAAAA
    ...AF.A...A...A
    ...A..A....A..A
    ..A..A....A..AA
    """)

    paint('green mantis',
          'Two far-set eyes, a narrow neck and folded sickle forelegs frame the green mantis in a stalking stance.', """
    ...A...A
    ....A.A
    ..AAAAAA
    .ANFGFGNA
    ..AGGGFA
    ...AFAA...AA
    ..A.AFA..AGA
    .AGA.AFAAGA
    .AGAAAFFFFAAA
    .AFAA.AFGGGFFA
    .A.A..AFFGFFFVA
    ......A.AAAAFFA
    .....A.A...A.AA
    .....A.A...A.A
    ....A.A.....A.A
    """)

    paint('flying toaster',
          'Toast pops above a cyan case with white wings. A loose cord curves behind it for the lash attack.', """
    .
    .....JJJJJ
    ....JXOOOXJ
    .....JOXOJ
    AA...JOOOJ....AA
    ANA..AAAAA...ANA
    .ANAVZZZZZZVANA
    AONAWVVVVVVWANOA
    .AOAWNWVVQAVAOA
    ..AAWWVVVAQA.AA
    ...AVVVVVXVA..A
    ....AAAAAAA...A
    .....A...A...A
    ..........AAA
    """)

    paint('bread-and butterfly',
          'Twin slices of bread with butter-yellow patches open over small scalloped hindwings.', """
    ....A......A
    .JJJ.A....A.JJJ
    JXXOJ.A..A.JOXXJ
    JXOOOJ.AA.JOOOXJ
    JOOHHOJAOJOHHOOJ
    JOOHHOJAOJOHHOOJ
    .JOOOXJAAJXOOOJ
    .JXOOXJAJAXOOXJ
    ..JJJJAAJAJJJJ
    .JXXOJ.AA.JOXXJ
    .JXOJ..AA..JOXJ
    .JOJ...A....JOJ
    ..J..........J
    """)

    paint('misinstruction reenlarged',
          'A speculative ant lord in heavy green plates. A two-way white marking on its shell suggests the passive swap effect.', """
    .
    ......X.X.X
    ..AA..XXXXX.AA
    ....AAAAAAAA
    ...AAGGGGGFAA
    ..AFANGAAGNAFA
    ..AFAGGFFGGAVA
    ...AAAOAAOAAA
    ..AAAGGGFFGAAA
    .AFAFGNFFNFGAVA
    AF.AVNNNNNNFVAFA
    A..AFGNFFNFFVA.A
    ..AAAFGFVVVAAA
    .A..AAAAAAAA..A
    AF..A......A..FA
    A..A........A..A
    """)

    paint('plunking embarked',
          'A headless red carapace floats like a hull on eight skimming legs. Green sludge beads at its rim.', """
    .
    .......AA
    ..A...ACDA...A
    .ADA.ACDDY.ADA
    ..ADACDDDDADA
    ...ACDDDDDYAA
    .AAADYCYYCDYAAA
    AYACDDYDDYDDCAYA
    A.ADYDYDDYDYDA.A
    .AYAYDYYYYDYAYA
    A.AAAYYYYYYAAA.A
    .A..GAAAAAAG..A
    A.A.F.A..A.F.A.A
    .A..G......G..A
    .WWV..WWW...VVW
    """)

    family = 'spider'

    paint('daddy longlegs',
          'The tiny white body hangs between eight threadlike legs with tall bent knees.', """
    .
    ....O......O
    ...O.O....O.O
    ...O.O....O.O
    ..O...O..O...O
    ..O...O..O...O
    .O..O.OAAO.O..O
    .O.O.OANNOA.O.O
    O.O..OAOOAA..O.O
    O.O.O.NAAO.O.O.O
    ..O.O.O..O.O.O
    .O.O..O..O..O.O
    .O.O.O....O.O.O
    .O.O.O....O.O.O
    ...O.O....O.O
    """)

    paint('spider',
          'Two ivory fangs point down beneath a rounded brown abdomen. The legs stay close to the floor.', """
    .
    .
    ......AAAA
    ....AAKXKJAA
    ..A.AKLKKJJA.A
    .A.AAKKKJJJAA.A
    .A..AJJJJJJA..A
    ..AA.AAAAAA.AA
    .AJAAKKXKKKAAJA
    .A.AADADDADAA.A
    ..AAAJJJJJJAAA
    .A.A.ANAAANA.A.A
    .A.A..N..N..A.A
    ...A........A
    """)

    paint('fiery scorpion',
          'The tail coils above a red body. Yellow fire pools in the pincers because the fiery attack uses a claw.', """
    .
    ......AAAAA
    .....ACDDYDA
    .....ADAAAYA
    ......AY.ADA
    .......A.ADA
    .C....AAAAA...C
    CHDA.ACDDYAAADHC
    .HDA.ADYYDA.ADH
    ACADAAADDAAADACA
    .AA.AAADDAAA.AA
    ...A..AAAA..A
    ..A.AADYYDAA.A
    ...A.AAAAAA.A
    ..A.A......A.A
    """)

    paint('spider drone',
          'A cyan sensor bar and two clipped claws front a boxy shell with angular, jointed struts.', """
    .
    .AA..........AA
    .ARA........ARA
    ...AA.AAAA.AA
    .AA.AAWWWWAA.AA
    ARA.AWVAAVWA.ARA
    A..AAWVVVVWAA..A
    .ARAAANNNNAAARA
    ARA.AWWWWWWA.ARA
    A..AAAVVVVAAA..A
    ..ARA.AAAA.ARA
    .ARA.A....A.ARA
    .AA.AW....WA.AA
    .....A....A
    """)

    paint('zebra spider',
          'Stark gray and ivory bands wrap the abdomen above two large forward-facing eyes.', """
    .
    .
    ......AAAA
    .....ANNNNA
    ..A.AAAAAAAA.A
    .AQAANNNNNNAAQA
    ..AAARAAAARAAA
    .A..ANNNNNNA..A
    .AQAAAAAAAAAAQA
    ..AAQNNQQNNQAA
    .A.ANAANNAANA.A
    .AQANAAOOAANAQA
    .AAAANNOONNAAAA
    ..AQ.AAAAAA.QA
    .AA..........AA
    """)

    paint('frostbite spider',
          'A faceted cyan abdomen rises above blue joints. Two long icicle fangs focus the cold bite.', """
    .
    .......N
    ......NZV...N
    .....ANZZV.A
    .A..ANWZZWVA..A
    .VA.AVWZWWVA.AV
    ..AAAVVVWVVAAA
    .A..AAAAAAAA..A
    AAVANWWWWWWNAVAA
    A.AAVAVWWAVAA.A
    ..A.AVVVVVVA.A
    .A.V.ANNNNA.V.A
    .A.A..Z..Z..A.A
    ..A...N..N...A
    """)

    paint('principal bongo',
          'A headless drum on eight marching legs. A single eye on the cyan drumhead supplies its gaze.', """
    .
    .A.A........A.A
    .A.A.AAAAAA.A.A
    .AAANWWWWWWNAAA
    ...AWWAAAAWWA
    ...AWNADDAWWA
    ..AAWWAAAAWWAA
    .AVAWNWWWWNWAVA
    .A.AAAAAAAAAA.A
    ..AAWXVWWVXWAA
    .A.AVWXVVXWVA.A
    A.AAVVVXXVVVAA.A
    A.A.AAAAAAAA.A.A
    .A.AA......AA.A
    .A.A........A.A
    """)

    paint('plof anje',
          'A red spider fans out six heeled shoes, one for each kick attack. A bare rear pair braces the pose.', """
    .
    ...A........A
    ....A.AAAA.A
    .D..AACDDDAA..D
    .DA..AYDDYA..AD
    DDDA.AYYYYA.ADDD
    ....A.AAAA.A
    ..A.AACDDCAA.A
    .A.AAYAYYAYAA.A
    .A..AAYYYYAA..A
    .D.A.AAAAAA.A.D
    DDDA.A....A.ADDD
    ....A......A
    ....D......D
    ...AD......DA
    ..DDD......DDD
    """)

    paint('fishel blubber',
          'A broad blue swimmer carries fin-like leg tips. The front pair curve inward to wrap prey near its jaws.', """
    .
    ...B........B
    ..BBA..AA..ABB
    .ABBAAZBBBAABBA
    ...AAZBBBEBAA
    .BAABBBBBBEEAAB
    .BEAEBBEBBEEAEB
    .AA.AEABBAEA.AA
    ..AAABNBBNBAAA
    .ABAAAEAAEAAABA
    .AEB.ANAANA.BEA
    ..AE..A..A..EA
    ..AE.A....A.EA
    ...ABBA..ABBA
    ....AA....AA
    """)

    return images
