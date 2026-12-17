"""Original pixel studies. Items on figures are graphic cues, not loot promises."""

def drawings():
    art={}
    def tile(family,name,note,body):
        rows=body.split()
        if (family,name) in art or len(rows)>16 or max(map(len,rows))>16:
            raise ValueError((name, max(rows,key=len)))
        p=''.join(row.replace('.','M').ljust(16,'M') for row in rows)
        art[family,name]=(p.ljust(256,'M'),note)
    tile('lich','tiny lich',
         'A low ragged cowl, one frost spark and an exposed bone hand carry the cold touch. Leave the other side of the cloak empty.',"""
    .
    .
    .
    .
    ........AAA
    ......AAQQQA
    .....AQNQQRA
    ..Z..ANOONRA
    .ZNZ.AABABRA
    ..B..AQOARQA
    ...OOARQPRRRA
    ...AARQRRQARA
    ....ARQRPRRA
    ...AQRRARRQRA
    ...AAA.AA.AAA
    """)
    tile('lich','real tiny lich',
         'Both liches are gray and have the same attacks. This one covets the Book, so a wide open folio frames its skull. The book is a motif.',"""
    .
    .
    .
    .
    .......AAA
    .....AARRQAA
    .....AQNNORA..Z
    .....AOBABQA.ZNZ
    ..AA.ARAOARRA.B
    ..AXXAQRQRAAA
    ...AANAAXANNA
    ...AXONANONXA
    ...AJXXAXXXJA
    ...AQRRAARQRA
    ..AAAAA.AAAAAA
    """)
    tile('orc','boot goblin',
         'The source specifies orcish boots. Put the front boot a full step ahead, with an upturned steel toe and two brass buckles.',"""
    .
    ......AAAA
    .....AQOQQA
    ..AA.AQQPRA.AA
    ..AGAFGFAFAAFA
    ...AAFAGGAFA
    .....AFNONA
    .....ARAAARA
    ....AQRRRQQA
    ...AFAAXXRAFA
    ....AARARQAA
    .....AXAAXA
    .AA..AJA.AJA
    .APAARJA.AJRRA
    .AQQQJJA.AJJQA
    ..AAAAAA.AAAAA
    """)
    tile('orc','goblin smith',
         'A broad ivory apron above an anvil, a raised cross peen and a single hot spark distinguish the smith from a raider.',"""
    .
    .AAAAA
    .ANQQA..AAAA
    .ARPAA.ANOOOA
    ...AJAAFGGFAA.A
    ....AJAFAGGAFA
    .....AFGNNFAA
    .....AANOOFRA
    ..H...ANNOOAFA
    .C..AAAAANORA
    ...ANQQQQAAOA
    ....AAQRAANNA
    .....AQRAARAA
    ....ARQQRAJJA
    ...AAAAAA.AAA
    """)
    tile('humanoid','kniver',
         'The knife rises above the red hood, with a white edge, a plain guard and a bent off arm. Its source entry explicitly mentions a knife.',"""
    .
    ..A.....AAA
    .ANA...ADYYA
    .ANA..ACDDYYA
    .AOA..ADALAYA
    .APA..AYLLAYA
    .AXXA..AYAAYA
    ..ALA.ADDCDYA
    ..AADAADDYYALA
    ...AYAXXXDADAA
    .....ADDDYA
    ....ADYAYYYA
    ....AAA.AARA
    ....AJA..AJA
    ...AJJA..AJJA
    """)
    tile('ghost','glib hand',
         'SLEX gives this apparition a slippery touch. Leave the palm open, with separate fingertips and a dribble curling off the wrist.',"""
    .
    .......AA
    ....AA.AGA.AA
    ....AGAAGANGA
    ....ANGAGAGFA
    ....AGGGGGFAAA
    .AA.AGNWGGFAGA
    .ANGAGGGGGGFA
    ..AGGGGWWFFA
    ...AFGGGGFA
    ....AFFFFA
    .....AGFA
    .....AGA...G
    ..G...AGFA
    ........AGA
    .........A
    """)
    tile('gnome','firework cart',
         'Two wheels and a slanted rack of fuses turn this gnome-class machine into a cart. Red nose cones and sparks suggest its fire burst.',"""
    .
    ............H
    ...D...D...CHC
    ..DND.DND...C
    ..AQA.AQA..AJ
    ...AQA.AQA.AJ
    ...ANA.ANAJA
    ....AQAAQAA
    .AAAAAAAAAAAA.AA
    .ANOQPOQQPOQAAJA
    .AQQRRPPRRQQAJAA
    .AAAAAAAAAAAA
    ..ARA....ARA
    .ARXRA..ARXRA
    ..ARA....ARA
    """)
    tile('gnome','clockwork dood',
         'A little green spring walker has a winding loop, one luminous slit, a squat flywheel and widely spaced claw tips.',"""
    .
    .
    .........AXA
    .........AAA
    ..........J
    .....AAAAAJA
    ....AGGGGFJA
    ....AFHHHFFA
    ....AAFFFRAA
    ..AA.AAXXA.AA
    .AXAAFGOXFAAXA
    .A.AAFXJXFRA.A
    ......AAAA
    .....AXAAJA
    ....AGFA.AFFA
    """)
    tile('gnome','clockwork soldier',
         'The soldier and dood are both green claw attackers. A high crested helm, vertical riveted chest and raised pincer give the soldier a different footprint.',"""
    .
    .......XXA
    ......XJAA
    .....AAXAA
    ..A.AFGGGFA
    .AXAAGFFFAA
    .A.AAFHHAFA
    .AXA.AAFFAA
    ..J.AGGGFXAA
    ..AAAFXXXFFA
    ....AGFFFXAA
    ....AAXXXAAJA
    .....AFAGAA.A
    .....AX.AXA
    ....AGAAAGFA
    """)
    tile('human','dualwield human',
         'Two weapon attacks, two separate white blades. A high crossed guard leaves a dark gap above the helmet.',"""
    .
    .A............A
    .NA...AAA....NA
    .ANA.ANONA..ANA
    ..ANAAPAPA.ANA
    ...APALALARPA
    ....AXAOAAXA
    ...ALAANNAALA
    ....AAPONPAA
    .....ANNNOA
    .....AJXXJA
    ....APPAAPPA
    ....AOA..ARA
    ....ARA..AJA
    ...AJJA..AJJA
    """)
    tile('human','human thief',
         'The stealing touch drives the pose. A long gray hood points back toward a cinched pouch while one bare hand reaches forward.',"""
    .
    ........AAAA
    ......AAQQRAA
    .....AQNQQRRA
    .....ARALALRA
    .....ARRLRRA
    ......ARARQA
    ..AAAAQQQRAAA
    .LLAAARPPAAXJA
    ......AXRAJXJA
    .....ARQRRAAA
    ....AQARQA..A
    ....ARAAARAA
    ...AJJA..ARA
    ...AAA...AJJA
    """)
    tile('zombie','rat zombie',
         'An arched back, a bitten ear and a tapering naked tail carry the rat outline. Ivory ribs interrupt the brown hide.',"""
    .
    .
    .
    .
    .
    .
    ......AAAA
    ....AAJKKJAA
    ...AJAJOJOJJA
    ..AKJAAOJOJA.AA
    .AHJJJJJJJJA..JA
    ANOOAJRRAAA..AJA
    .AAA.AOA.AAA.JA
    .....AA..AOA.JJ
    """)
    tile('zombie','newt zombie',
         'A low swimmer seen from above, with tiny splayed yellow toes, an exposed spine and a bent tail.',"""
    .
    .
    .
    ...A.AA
    ...AHAHAA
    ...AHAHCA..H
    ..AACHHAA.AH
    ..HHACOHAAH
    ....AHOHAA
    ...AHHOCHA
    ..HHACHAAA.H
    .....AAHHAHH
    .......AAHA
    .........ACHA
    ...........AH
    """)
    tile('ghost','minighost',
         'Short rising wisps, a broken outer contour and one trailing arm convey the silent wall walker.',"""
    .
    .
    .
    ......AAAA
    .....AQNOQA
    ....AQNNNOQA
    ....AQAOOAQA
    ....AOOQQOQA
    ..QQAQOQQQAA
    ..AQQQQQQRA
    ....ARQQRA
    ....AQQA.AQ
    ...AQR.A
    ..QQ..R
    """)
    tile('humanoid','hobbit merchant',
         'A turquoise waistcoat and a high pack of rolled goods make this trader as wide as tall. The feet show beneath the coat.',"""
    .
    .
    ..........AAA
    ....AAA..ANOA
    ...AKKJA.AAAA
    ...AJLALAAWWA
    ...ALLOAAAXXA
    ....AAAWVAWVA
    ...AWVWWAAXXA
    ...ALAXJXAJJA
    ....AWWVAJJA
    ....AVAAAVA
    .....AJAJA
    ....ALLAALA
    """)
    tile('demon','horned creature',
         'Inward curving white horns bracket the face. A high shoulder line and cloven feet frame the humanoid body.',"""
    .
    ..AA.......AA
    .ANA.......ANA
    .AOA..AAA..AOA
    ..ANOANNNAONA
    ...AAOQAQOAA
    .....ADDDA
    .....AOQOA
    ...AANOAONAA
    ..AOAANNNAAOA
    ..ANAANNQAAOA
    ...AAAOOOAAA
    .....AOAAQA
    ....AOA..AQA
    ...ARA...ARRA
    """)
    return art
