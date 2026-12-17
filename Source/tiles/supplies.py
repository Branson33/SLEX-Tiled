"""Pictograms of provisions, tools, currency and loose materials.
Only the currently visible text is used. Uppercase letters are palette
indices, lower-case b is the supplied body color, h is its highlight.
"""
from terrain import Canvas

# Hand-authored cells. Each slash begins a new row. M is the untouched ground.
FOOD = {
 'tripe ration':'.KKKKKKK/KKLKKLKJJ/KLOKLOKKJJ/LKKKKLKKJJ/KKLKOOKKJ/KLOKKLKJJ/KKKKKKJJ/.JJJJJ',
 'corpse':'...NN....O/...OO...NO/....O..O/..QQQQRRR/.QNNNQQRRR/QQQQQQQRRR/.RRRARRRA/...O..O/..NO..ON/..N....N',
 'egg':'...NNN/..NNNNO/.NNNNNOO/.NNNNNOO/NNNNNNOOO/NNNNNNOOO/NNNNNNOOP/ONNNNOOOP/OOOOOOOPP/.OOOOOPP/..PPPPP',
 'meatball':'..KKKKK/.KKLKKKJ/KKLKKKJJ/KKKKYKKJ/KKJKKJJK/KJKKJJJJ/.KJJJJJ/..JJJJ',
 'meat stick':'.........KJ/........KKJ/.......KCKJ/......KCKJ/.....KKKJ/....KCKJ/...KCKJ/..KKKJ/.KCKJ/KCKJ/KKJ/JJ',
 'huge chunk of meat':'.........NN.NN/.........OOONN/..........OOO/....YYY..OO/..YDDDDYYO/.YDULLDDYY/YDLDDDDDDYY/DDLDDDDDKKY/DDDDDDDKKKY/YDDDKKKKKY/YYKKKKKKY/.YYYYYYY',
 'meat ring':'..KKKKKK/.KLLKCKKJ/KLK....KJJ/KK......JJ/KK......KJ/KJ......KJ/JKK....KKJ/.JKKKKKKJ/..JJJJJJ',
 'eyeball':'..NNNNN/.NNNNOON/NNOOONNOO/NNNBEBNNN/ONBEAEBNO/ONNBEBNNO/ONNNNNNOO/.OOOOUOO/..OOOOO',
 'severed hand':'...L.L/.L.L.L.L/.L.L.L.L/.LLLLLLL/.LLLLLLL..L/.LLLKKLLLLL/.LLLLLLKK/.KLLLLKK/..KKKKK/..KKKKK',
 'kelp frond':'...FF....G/..FGF...GF/..FF...GF/..G..FGFF/..FG.FF/..FGFF..F/..FF...FGF/G.F..FGFF/FFFF.FF/..FFFF/..FF/..F',
 'eucalyptus leaf':'.........F/......FGGF/....FGGGF/...FGGGFF/..FGGGFF/.FGGGFF/.FGFFF/FGFFF/GFF/FF/F',
 'clove of garlic':'....NN/....NO/...ONO/..ONNNO/.ONNNNNO/ONNONNNOO/NNNONNONO/NNNONNONO/ONOOONOOO/.OOOOOOP/..OLOL',
 'sprig of wolfsbane':'....TT/..TTNTT/..SSSTT/....F..TT/..G.F.TTNT/.FGFFTSSST/..FFF/....F.GG/...GGFG/..FFF/..F',
 'apple':'....J..FF/....JFFF/.DDD.J.DDD/DLLDDDDDYY/DLNDDDDDDY/DDDDDDDDDY/DDDDDDDDDY/DDDDDDDDYY/.DDDDDDYY/.YDDDYYYY/..YYY.YY',
 'carrot':'......G..G/......GG.GF/......GGFF/....CCCFFFFG/...CLLCCK..F/..CLCCCCK/.CCCCCCK/.CCCKKK/CCKCK/CCKK/CK/C',
 'pear':'.....JFF/....JF/....J/...GGG/...GGF/..GGGGF/.GNGGGFF/GNGGGGGFF/GGGGGGGFF/GGGGGGGFF/FGGGGGGFF/.FGGGFFF/..FFFFF',
 'asian pear':'....J.FF/....JF/..GGJGG/.GGHGGGF/GONGGGGGF/GHGGHGGGF/GGGGGGHGF/GGHGGGGGF/.GGGGGHF/..FFFFF',
 'lemon':'........H/....HHHHH/..HHOOHHH/.HNOHHHHX/HHHHHHHHX/HHHHHHHXX/HXHHHHXX/XXXXXX',
 'cherry':'.....FFGG/....F.F/...F...F/..F....F/..F.....F/.DDD....F/DLDDY..DDD/DDDDY.DLDDY/YDDYY.DDDDY/.YYY..YDDYY/.......YYY',
 'banana':'...........J/..........HH/.........HHX/........HHHX/......HHHHX/K....HHHHXX/HHHHHHHHXX/.XHHHHHXX/..XXXXXX',
 'orange':'....FFG/...FF/..CCCCCC/.CLLCCCCK/CLLCCCCCCK/CLCCCCCCCK/CCCCCCCCCK/CCCCCCCCCK/CCCCCCKCKK/.CCCCCKKK/..KKKKKK',
 'mushroom':'....KKK/..KKLLKKK/.KKLKKKKKJ/KKKKKKKKKJJ/JJJJOOJJJJJ/....ONO/....ONO/...ONNNO/...OOOOO',
 'melon':'...GGGGG/..GNGGGGF/.GNGHGHGGF/GGNGHGHGGGF/GGGGHGHGGGF/FGGGHGHGGGF/.FGGHGHGGF/..FGGGGGF/...FFFFF',
 'black henbane':'..A.A...A/.ARARA.ARA/..AAA...A/...F...F/..G.F.F.G/.FGFFFGF/..FFFF/...FGFF/..FF.F/.....F',
 'meadowfoam':'..H.....H/.HNH...HNH/..H..H..H/..F.HNH.F/.GF..H.FG/..FG.FGF/...FFFF/....F/....F',
 'motherwort':'....UN/...NUN/....F/..NNFNN/..NUFUN/....F/.FGFFF/GGFFFGGF/..FFF/....F',
 'vermilion sponge':'....DDDD/.DDDDCCDD/DDYDDDDYDD/DCCDDYDDDY/DDDDCCDDDY/.DYDDDDYY/...YYYYY',
 'swamp tentacle':'...QQQQQ/.QQPPPPQ/QQP...QP/QP...QP/QP..PP/QPP...R/.QPPR/..QPPPR/...QPPPR/..QQPPPR/..RRRR',
 'water hyacinth':'....TTT/...TNTTT/....TST/....F/.GG.F..GG/GGFFFFGGG/..FGGGFF/BBB..FF..BB/..BBBBBB',
 'spiddal stick':'.....H/..H.HOH/.HX.HX/..HXHX/....K/...HKH/..HXKXH/....K/....K/...K',
 'harrada':'..K....K/.CKJ...JK/KCJ...KCK/.JJ..KCJ/..KK.KJ/..JKKJ/....J...K/....KKKKJ/.....J/....JJ',
 'lichor':'....G/...GG/...GGG/..GNGG/.GNGGGF/.GGGGGF/.FGGGF/..FFF',
 'ambrosia':'....H..N/.N.HNH/....H/...UUUUU/..UUIIUUI/.OOOOOOOOO/..XXHHHXX/...KXXXK/.....X/....XXX/...XXXXX',
 'slime mold':'..KK..KK/.KLKKKKKK/KKKKLKKKKJ/KKJKKKJKKJ/.KKKKKKKJJ/JJ.JJJJ..J',
 'peanut bag':'..KKKKKK/..JKKJKJ/..JAAAJ/.KLLLLKKJ/KLOOOKLKKJ/KLOKOOJKKJ/KLKOOOKKKJ/KKLOOOKKKJ/KJKKKKKKJJ/.JJJJJJJJ',
 'lump of royal jelly':'....HHX/..HNOHHX/.HNOHHHHX/HHHHHHHHXX/XHHHHHHHXX/.XXXXXXXX',
 'honeycomb':'..HHH.HHH/.HXXXHXXXH/.HXXXHXXXH/..HHHHHHH/..HXXXH/..HXXXH/.HHHHHHHH/HXXXHXXXH/HXXXHXXXH/.HHH.HHH',
 'cream pie':'....NNN/..NNONNNN/.NONNNONNN/NONNNNNONNN/KLLLLLLLLLK/.KKKKKKKKK/..JJJJJJJ',
 'sandwich':'...OOOOOO/.OONNNNNNO/ONNNNNNNNOK/KKKKKKKKKKK/FGLGLGFGGFF/DDDDDDDDDDY/OOOHOOOHOOO/KKKKKKKKKKJ',
 'candy bar':'..........U/........UUN/.......UUUK/......JKKJ/.....KKJJ/....KKJJ/...KKJJ/..KKJJ/.UIIJ/UIII/U.N',
 'digestion cake':'...KKK/..KLKCK/.KKKKKKK/LLLLLLLLL/KKJJKKJJK/KKKKKKKKK/JJJJJJJJJ',
 'fortune cookie':'...HHHHH/..HOOHHHX/.OHHHHHHHX/HXHHXXHHHXX/HXHX..XHHHX/.XX....XHX/.......NNNN/.........NN',
 'pancake':'...HHHHHH/..HHOOLHHX/.HHHXXHHHHX/..XXXXXXXXX/HHHHHHHHHHHX/.XXXXXXXXXX/HHHHHHHHHHHX/.XXXXXXXXXX',
 'tortilla':'..OOOOOO/.ONNNNNNO/ONNOLNNNNO/ONNNNNNONO/ONLLNNONNO/.ONNNNNNO/..LLLLLL',
 'ugh memory to create inventory window':'PPPPPPPPPPP/PBBBBBBBBBP/PNNNNNNNNNP/PNNRNRNRNNP/PNNNNNNNNNP/PNNRRRRRNNP/PNNNNNNNNNP/PPPPPPPPPPP',
 'sheaf of straw':'H.H.HX.H.H/HHX.HXH.HH/.HHXHHXHH/..XHXHHX/...XHHX/...JJJJ/...XHHX/..XHXXHX/.HHXHHHXH/HXHHXHHXHH',
 'cotton':'..NNN.NN/.NNNNNNNO/NNNONNNNNN/NNNNNONNNO/.NNNNNNOO/...OO.OO/....K/.....K',
 'onion':'....F.G/....FF/....K/...KLK/..KLLKK/.KLLLKKJ/KLLKLKKKJ/KLKLKKJKJ/KKKLKKKKJ/.KKKKKKJ/..JJJJJ',
 'welsh onion':'.......G.G/......G.GF/.....F.GF/....F.GF/....FGF/...GGF/...OF/..OOO/.ONO/ONO/OO',
 'watermelon':'.....DD../...DDDDDD/..DDADDADD/.DADDDDDDD/DDAADDDADD/OODDDDDDDO/FGOOOOOOOF/.FFGGGGFF/...FFFF',
 'white peach':'....FFGG/...JF/..NNN.NNN/.NNOONNNNU/NNNNNOONNU/ONNNNOUNNU/ONNNOLLNU/.ONNNLLU/..OOUUU/...UUU',
 'sentou':'....U/...UUU/..UNUUU/.UNNUUUU/UUNUUUUI/UUUUUUII/.UUIUII/..UIII',
 'bean':'....FFFF/..FGGGGGF/.FGNGGGGF/FGGGFFFF/FGGF/FGGF/FGGGF/.FFF',
 'senzu':'...GGGG/..GGNHHG/.GNGGGGG/FGGGFFFG/FGGFFF/FGGGGF/.FGGGG/..FFFF',
 'parfait':'...DDD/..NNNDN/.ONNNONN/ZUUOUUUUZ/.ZNNNNNZ/.ZDDDDDZ/..ZHHHZ/..ZNNNZ/...ZZZ/....P/..PPPPP',
 "x'mas cake":'..G.D.G/..DGGDG/.NNNNNNNN/NNONONONON/ONNNNNNNNO/KKOKKKOKKK/UUUUUUUUUU/KKKKKKKKKK/OOOOOOOOOO',
 'bunny cake':'.NN...NN/.NUN.NUN/.NUN.NUN/..NNNNN/.NNNNNNN/NNANNNNAN/NNNNUUNNN/.NONNNON/.LLLLLLL/..KKKKK',
 'baked sweet potato':'......SSS/....STTTS/..STTTHHHX/.STTTHHHHHX/STTTHHHHHHX/SSSTHHHHHX/..SSXXXX',
 'bread':'...KKKKKK/..KLLKKLKK/.KLOKLOKLKK/KLKKLKKLKKKJ/KKKKKKKKKKKJ/.JJJJJJJJJJ',
 'pasta':'...H.HH.H/..XHHXHHHX/.HHXXHHHHXH/XHHHHXHXHHX/OOONNNNNNOO/.POOOOOOOP/..PPPPPPP',
 'charred bread':'..RRRRRRR/.RAAARRAAR/RAARARAARAA/RAAARAARAAA/JAAAAAAAAAJ/.JJJJJJJJJ',
 'slice of pizza':'KKKKKKKKKKKK/CLLLLCLLLLCK/CHDDHHHHDDCK/.HDDHHCHDDK/..CHHHHHCK/...HHDDHK/....HDDK/.....HK/.....K',
 'bota mochi':'...RRRR/.RARARRA/RAARRRRAR/ARRARARAA/AAAAARARA/.AAAAAAA',
 'kibi dango':'........K/......LLL/.....LLOLK/.....LLLLK/...HHHKKK/..HHOHX/..HHHHX/.LLLXX/LLOLK/LLLLK/KKKK',
 'sakura mochi':'...UUUU/..UNNUUU/.UNUUUUUU/FUUUUUUIU/FGFUUUIUI/FGGFFFFUI/.FFGGGFF/..FFFFF',
 'kouhaku manjyuu':'...UUU..NNN/..UNUUNNNNNO/.UUUUUNNNNNO/UUUUUUNNNNNNO/.IIIIIOOOOOO',
 'youkan':'..KKKKKKK/.KJJJJJJJK/KKKKKKKKKK/KYYYYYJYYJ/KJJJJJJJJJ/JJJJJJJJJJ',
 'chocolate':'..KKKKKKKKK/.KLKKJKKKJ/KKKKJKKKJ/JJJJJJJJ/KKKJKKKJ/KKJKKKJ/JJJJJJ',
 'chocoegg':'...KKK/..KLLKK/..KLKKJ/.KLKKKKJ/.KKKKKKJ/.KKKKKJJ/.KKKKJJJ/..JJJJJ',
 'wakame':'..F..G..G/.GFG.GFGF/GGF.FGGG/.GFGFGFF/..GFFFF.G/G..FF.GGF/.FGFFFF/...FFF',
 'magic banana':'..N......X/.NHN....NO/..N....NNO/......NNOX/.N..NNNNOX/NNNNNNOOX/.OOOOOOXX/...XXXX',
 'lunch of boiled egg':'..OOOOOO/.ONNNNNNO/ONNHHHHNNO/NNHHXXHHNN/ONNHHHHNNO/.ONNNNNNO/..OOOOOO',
 'pizza':'...KKKKKKK/..KLHHDDHLK/.KLDDHDDHHLK/KLHDDHHHHDDLK/KHHHHHHHHDDHK/KHDDHHDDHHHHK/KHDDHHDDHDDHK/.KHHHHHHHDDK/..KLHHHHHLK/...KKKKKKK',
 'cheese':'......HHHH/....HHXXHHH/..HHHHHHHHHH/HHHHHHHHHHHH/XXKXXKKXXXKK/XXXXXXXXXXXX/XKKXXXXKXXXX/XXXXXXXXXXXX',
 'twelve course dinner':'..D.F.KK.G..D/.DDDGKLKKGGDDD/OOOOKKKKJOOOOO/PPPPPPPPPPPPPP/.NNNNNNNNNNNN/..R.R.R.R.RR',
 'pill':'.....OOO/....NNNO/...UNNNO/..UUUOO/.UUNUU/UUNUU/UUUU/.II',
 'holy wafer':'..NNNNN/.NNNXNNN/NNNNXNNNN/NNXXXXXNN/NNNNXNNNN/.NNNXNNN/..OOOOO',
 'lembas wafer':'...OOO/..OOOOO/.OOLLOOO/OOOLLOOOO/FOOOOOOOF/FGFOOOFGF/.FGFFFFF/..FFFFF',
 'cram ration':'KKKKKKKKK/KLKKLKKLK/KLKKLKKLK/KKKKKKKKK/JJJJJJJJJ',
 'food ration':'KKKKKKKKKK/KLKLKKLKLK/KLLOOOOLLK/KLLLKKLLLK/KOOKKKKOOK/KLKKKLLLKK/JJJJJJJJJJ',
 "hacker's food":'..QQQQQQQQ/.QNNQQNNQQ/QWVVWVVWVQ/QVWVVWVWRQ/QWVVWVVWVQ/QWWWWWWWWQ/RRRRRRRRRR',
 'k-ration':'KKKKKKKKKK/KLOLOOLOLK/KLOLLOOLLK/KLOLOOLOLK/KLOLOOLOLK/KLLLLLLLLK/JJJJJJJJJJ',
 'c-ration':'KKKKKKKKKK/KLLOOOOLLK/KLOLLLLLLK/KLOLLLLLLK/KLLOOOOLLK/JJJJJJJJJJ',
 'tin':'..PPPPPP/.PNNZOZZP/PPPPPPPPPP/PQQQPQQQQP/PNNNNNNNNP/PQQQPQQQQP/PQQQPQQQQP/.RRRRRRRR',
}
TOOLS={
'key':'.bbb/.b.b/.bbb/..b/..b/..bb/..b/..bbb/..b',
'secret key':'..b/.bhb/bh.hb/.bhb/..b/..b/.bb/..b/.bb/..b',
'controversy code':'bbbbbbbbbbb/bhbbhbbhbhb/bbAAhAhAbhb/bhAbhbhAhbb/bhAAhAhAhbb/bbbbbbbbbbb',
'lock pick':'.........bb/.........b/.......bb/......b/.....b/....b/...b/..b/.b/bb',
'hairclip':'.......bbb/.....bbhhb/...bb..bb/.bb..bb/bhhbb/bbb',
'credit card':'bbbbbbbbbbbb/bhbbbbbbbbbb/AAAAAAAAAAAA/bbbbbbbbbbbb/bXXbbRbbRRbb/bXXbbbbbbbbb/bbbbbbbbbbbb',
'data chip':'.P.P.P.P/PbbbbbbbP/.bRRRRRb/PbRXXRRbP/.bRXRRRb/PbRRXRRbP/.bbbbbbb/.P.P.P.P',
'candle':'...C/..CHC/..CH/..A/.bObb/.bhbb/.bhbb/.bhbb/.bhbb/.bhbb/XXXXXX/.KKKK',
'lamp':'.......X/......XXX/...XXXXXXXX/.XXLLLXXXXXX/XXXKKKKKKX.X/..XXXXXXXXXX/.....KKK/....XXXXX',
'whistle':'.....bbbbbb/..bbbhhhhhh/.bhhbbbbbbb/bhhbbb/bbRRbb/.bbbb',
'flute':'..........b/.........bb/........bb/.......Ab/......bb/.....Ab/....bb/...Ab/..bb/.bb/bb',
'set of pipes':'b.b.b.b.b.b/b.b.b.b.b.b/b.b.b.b.b.b/bbbbbbbbbbb/b.b.b.b.b/b.b.b.b/b.b.b/b.b/b',
'harp':'KKKKKKKKK/KXH.H.HXK/.KX.H.HXK/..KXH.HXK/...KX.HXK/....KXHXK/.....KXXK/......KKK/.....KKKKK',
'bugle':'.........XX/.......XXXK/XX...XXXXKK/XXXXXXXXXKK/..X....XXKK/..XX...XX.X/...XXXXX',
'drum':'..OOOOOO/.ONNNNNNO/OOOLLLLOOO/bhbbbbbbhb/bbhbhbbhbb/bbbhbbhbbb/bbhbbhbhbb/bhbbhbbbhb/LLLLLLLLLL',
'land mine':'....DDDD/...YYYDDD/..RRRRRRRR/.RbbbQbbbbR/RbbbbbbbbbbR/RRRRRRRRRRRR',
'beartrap':'P.P.P.P.P.P.P/PPP.P.P.P.PPP/.PPPP...PPPP/..PRRRRRRRP/...PRRPRRP/..PPPPPPPPP/.P.P.P.P.P.P',
'spoon':'.......bbb/......bhhbb/.....bhhhbb/.....bhbbb/.....bbbb/....bb/...bb/..bb/.bb/bb',
'fishing pole':'.....bbbbb/....b....b/...b.....P/..b......P/..b......P/.b.......P/.b.......P/.b.......P/b......P.P/b.......PP/b',
'jack knife':'........b/......bhb/.....bhb/....bhb/...bhb/..Rbb/.YYR/YYR/YR',
'iron hook':'...bbb/...b.b/...bbb/....b/....b/....b/....b/b...b/bb.bb/.bbb',
'guitar':'..........bb/.........bbb/........bX/.......bX/....bbbX/...bhbXb/.bbbbXXb/bhbbAAb/bhbbAAb/bhbbbbb/.bbbbb',
'banjo':'..........KK/.........KKK/........KK/.......KK/....OOKK/..OOONKKO/.ONNNKKNN/OONNKKNNNO/ONNNNNNNNO/.ONNNNNNO/..OOOOOO',
'piano':'RRRRRRRRRRRR/RRRRRQQQRRRR/RAAAAAAAAAAR/ROOAOAOAOAOR/RNNNNNNNNNNR/RRRRRRRRRRRR/.R........R/.R........R/.R...XX...R',
'torch':'....D/..DC.D/.DCHDC/.CHHHC/DCHNHC/.DCHC/..JJJ/..KKJ/..KKJ/..KJ/..KJ/..KJ',
'laser swatter':'.....bbbbb/....b.h.h.b/....bh.h.hb/....b.h.h.b/....bh.h.hb/....bbbbbb/...bb/..bb/.bb/bb',
'nano hammer':'.....bbbb/....bhhbb/....bbbbb/.....bbbbb/....bb.bbb/...bb/..bb/.bb/bb',
'lightwhip':'..bbbbbbb/.b.......b/b.........b/b....bbb..b/b...b...b.b/.b..b....b/..b..bb/...b/..RR/.RR/RR',
'electric cigarette':'..........U/.........b/........bb/.......Nb/......bN/.....bb/....Nb/...bb/..bb/.RR',
'starwars mace':'......b.b/.....bbbbb/....bbhbb/.....bbbbb/....b.b.b/...R/..R/.R/R',
'laserdent':'.....b..b..b/.....b..b..b/.....bb.b.bb/......bbbbb/......bb/.....bb/....bb/...bb/..RR/.RR',
'laser flyaxe':'.....b...b/....bbbbb/....bhbbhb/....bbbbb/....bb..b/...bb/..bb/.bb/RR',
'laserxbow':'....b....b/....b...bb/....b..bb/....b.bb/....bbb/...bbb/..bb.b/.bb...b/RR.....b',
'kliusling':'b......b/b......b/.b....b/..b..b/..bbbb/...bb/...bb/...bb/...bb',
'expensive camera':'...QQQQ..Q/.RRRRRRRRRRR/RQQQQQQQRRRR/RRRRPPPRRNNR/RRRPWBBPRRRR/RRRPBBEPRRRR/RRRRPPPRRRRR/RRRRRRRRRRRR',
'looking glass':'..PPP/.PZZZP/PZNZZZP/PZNZZZP/PZZZZZP/.PZZZP/..PPP/...X/...X/...X/..XXX',
'glass orb':'...ZZZ/..ZNWZZ/.ZNWWBBZ/ZNWWBBBBZ/ZWWBBBBBZ/ZBBBEBBBZ/.ZBBBBBZ/..ZZZZZ/..KKXKK/.KXXXXXK',
'blindfold':'bb.......bb/.bbbbbbbbb/bhbbbbbbbbbb/bbbRbbbbRbbb/.bbbbbbbbbb/bb.......bb',
'eyecloser':'bbbbbbbbbbbbb/bhbbbbbbbbbhb/bbbRRbbbRRbbb/bbbbbbbbbbbbb/.bbbbbbbbbbb',
'dragon eyepatch':'b........b/.bbbbbbbb/..bWGGWb/..bGGWbb/...bGGb/....bb',
'towel':'bbbbbbbbbbb/bhbbbbhbbbb/bhbbbbhbbbb/bhbbbbhbbbb/bhbbbbhbbbb/bNhNNNNNNNb/bNNNNNNNNNb/b.b.b.b.b.b',
'condome':'ObbbbbbbO/bOOOOOOOb/bObbbbbOb/bObNNNbOb/bObNNNbOb/bObbbbbOb/bOOOOOOOb/ObbbbbbbO',
'climbing set':'..bbbbbb/.b......b/b..bbbb..b/b.b....b.b/b.b.XX.b.b/b..bXXb..b/.b..bb..b/..bbbbbb/....b..P/....b.PPP',
'soft chastity belt':'bbbbbbbbbbbbb/bOObbXXXbbOOb/bbbbbXAXbbbbb/bbbbbXXXbbbbb/..bbbbbbbbb/....bbbbb/.....bbb',
'saddle':'..K.......K/.KKK.....KKK/.KLLKKKKKLKK/KKKKKKKKKKKJ/KJJJJLJJJJJJ/.K...L...J/.K...L...J/.....XX/.....X.X/.....XXX',
'leash':'..bbbbb/.b.....b/b..bb..b/b.b..b.b/.b...bb/..b/...bbbb/...R..bb/..RP....b/..PP....b',
'can of grease':'...PPPPPP/.PPNNNNNNPP/PPPPPPPPPPPP/PQQQQQQQQQQP/PQPQKXKXQPQP/PQQQXKXKQQQP/PQQQQQQQQQQP/.PPPPPPPPPP',
'lubricant can':'........P/.......P/......P/..bbbbP/.bhhhbbb/bbhbbbbbb/bhbbbbbbb/bbbbbbbbb/RRRRRRRRR',
'figurine':'...bbb/..bhhbb/..bbbbb/...bbb/..bbbbb/.bbbbbbb/.b.bbb.b/...bbb/..bb.bb/..bb.bb/.bbbbbbb/bbbbbbbbb',
'switcher':'..bbb/.bhhbb/.bbbbb/...R/...R/..RRR/.PPPPP/RRRRRRR',
'bitcher':'..bbbb/.b.hh.b/.b....b/..bbbb/...bb/..bRRb/.bbRRbb/bbbbbbbb',
'charger':'..P...P/..P...P/.bbbbbbb/bbbbhbbbb/bbbhhbbbb/bbhhhhhbb/bbbbhhbbb/bbbbhbbbb/.bbbbbbb/....R/....RRR',
'energy sap':'....W/...WN/...ZNW/..WZNWW/.WZNNWWB/.WNNWWWBB/.WWWWWBBB/..BBBBBB',
'symbiote':'....bb..b/..bbhbbbb/.bIhbhbb/bbhbbbIb/bbbIbbbbb/.bbbbbb.b/b..b.b..b/..b..b...b/.b....bb',
'infusion':'NNNNNNNNN/NZZZZZZZN/NZBBBBBZN/NZBBBBBZN/NZWWWWWZN/.NZZZZZN/....P/....P/...P/..P',
'blesser':'....b/...bhb/..bhhhb/bbhhhhhbb/..bhhhb/...bhb/....b/....X/....X/..XXXXX',
'rad-x':'..RRRRR/..OOOOO/.OCCCCC/OCCCCCCC/ONNNNNNO/ONDCNDNO/ONNDDNNO/ONDCNDNO/OCCCCCCC/.OOOOOO',
'radaway':'...RRR/..RNNNR/.OOOOOOO/ONNNNNNO/ONCCCCNO/ONCCCCNO/ONCCCCNO/.OOOOOO/...OO/....P/.....PP',
'casino chip':'...RRNNRR/..NGGGGGGN/.RGGNNNNGGR/.NGNGRRGNGN/.NGNGRRGNGN/.RGGNNNNGGR/..NGGGGGGN/...RRNNRR',
'acid syringe':'.........P/........P/.......PP/.....PPGPP/....PPGGP/...PPGGP/..PPGGP/..PPPP/.P.PP/P.P/.P',
'bandage':'.......NOO/......NNNOO/.....NNNNNO/....NLLLNO/...NNLLLN/..NNNLLN/.NNNNNN/ONNNNN/OONNN/.OOO',
'bottle':'...JJJ/..NPPPN/...NZN/...NZN/..NZZZN/.NZZZBBN/NZZZZBBBN/NZBBBBBBN/NZBBBBBBN/NBBBBBBBN/.NNNNNNN',
'phial':'..XX/..NN/..ZN/..ZN/..ZN/.ZZZN/ZZWWWN/ZWWWWN/ZWWWWN/.NNNN',
'candelabrum':'H....H....H/N....N....N/N....N....N/X....X....X/XX...X...XX/.XXXXXXXXX/....XXX/.....X/.....X/....XXX/...XXXXX',
'strange object':'..bbb/.bhhbb/bb..bb/....bb/...bb/..bb/..bb/..../..bb',
'gold piece':'..XXXXXX/.XHHHHHHX/XHNXHXHHXK/XHXXXXXHXK/XHHXHHHHXK/XHHXXXHHXK/XHHHHXHHXK/XHXXXXXHXK/.XHXHXHXK/..XXXXKK',
'boulder':'....bbbbbb/..bhhhbbbbbb/.bhhhbbbbbRbb/.bhhbbbbbbbRR/bhhbbbbbbbbRR/bbhbbbbbbRRRR/bbbbbbbbbRRRR/bbbbbbbbRRRRR/bbbRRbbRRRRR/.RRRRRRRRRR',
'statue':'....bbb/...bNNbb/...bNbbb/....bbb/...bbNbb/..bhhbbbb/..b.hbb.b/....hbb/....bbb/...bhbbb/...bhbbb/..bbbbbbb/.RRRRRRRRR',
'splash of venom':'.....b.b/.b...b...b/...b.h.bb/...bhhbb/b.bhhbbbb.b/.bbbbbbb/...bb.b..b/..b...b',
}
def draw(family,label,colors,seed):
 n=label.casefold();b=colors[0];h='O' if b in 'NPQZ' else 'Q' if b in 'AR' else 'N'
 a=Canvas()
 def stamp(x,y,rows):
  a.stamp(x,y,rows.replace('b',b).replace('h',h))
 def center(s):
  grid=s.split('/')
  stamp((16-max(map(len,grid)))//2,(16-len(grid))//2,s)
 def finish(shape):
  old=a.p[:]
  for i,c in enumerate(old):
   if c!='M':
    x=i%16;y=i//16
    for u,v in ((x,y+1),(x+1,y),(x,y-1),(x-1,y)):
     if 0<=u<=15 and 0<=v<=15 and a.p[v*16+u]=='M':a.dot(u,v,'A')
  return a.tile(),shape
 # Identified aliases are selected only by the engine's known-appearance path.
 if n=='tail spikes':
  center('..b....b....b/..hb...hb..hb/..hbb..hbb.hb/...bb..hbbbbb/..bbbbbbbbb/bbbbbbbb/bbbb');return finish('tail spikes')
 if n=='ice block':
  center('..hhhhhhhhh/.hbbbbbbbbh/hhhhhhhhhhB/hbhbbbbbbhB/hbbbbbbhbhB/hbbbhbbbbhB/hbbbhbbbbhB/hbbbbbhbbhB/hbbbbbbbbhB/hhhhhhhhhh');return finish('ice block')
 if n.endswith('lightsaber') and n not in ('lightsaber','double lightsaber'):
  dual='double' in n
  for i in range(1,15):
   c=colors[(i-1)*len(colors)//14]
   for dy in (-1,0,1):a.dot(i,15-i+dy,c)
   if i%4==0:a.dot(i,15-i,'N')
  lo=6 if dual else 1
  for i in range(lo,lo+4):
   for dy in (-1,0,1):a.dot(i,15-i+dy,'R' if dy else 'Q')
  a.dot(lo+2,13-lo,'A')
  if len(colors)>1:
   for i,c in enumerate(colors):a.dot(i*2+2,15-i*2,c)
  return finish('double glow blade' if dual else 'glow blade')
 if n in ('large box','large box of digestion'):
  center('..bbbbbbbbbbbb/.bhhhhhhhhhhhb/bbhbhbbhbbbbbb/RRRRRRRRRRRRRR/bKbbbbXbbbbKbb/bKbbbhhbbbbKbb/bKbbbbbbbbbKbb/bKbbbbbbbbbKbb/bKbbbbbbbbbKbb/RRRRRRRRRRRRRR')
  if 'digestion' in n:stamp(4,7,'N.N.N.N/.N.N.N')
  return finish('large box')
 if n=='skeleton key':
  center('.bbb/bhbhb/bAbAb/.bbb/..b/..b/..b/..bbb/..b/..bbb');return finish('skull key')
 aliases={'lead box':'metal box','chest':'loot chest','chest of holding':'treasure chest','nano chest':'high-tech container','dispersion box':'liquid box','sack':'bag','oilskin sack':'leather bag','titan sack':'rugged sack','bag of holding':'handybag','bag of digestion':'bag','bag of tricks':'potato bag'}
 if n in aliases:n=aliases[n]
 elif n.startswith('ice box'):n='cooling box'
 elif n.endswith(' candle'):n='candle'
 elif n.endswith(' lamp'):n='lamp'
 elif n.endswith(' whistle'):n='whistle'
 elif n.endswith(' flute'):n='flute'
 elif n.endswith(' harp'):n='harp'
 elif n in ('leather drum','drum of earthquake'):n='drum'
 elif n.endswith(' leash'):n='leash'
 elif n in ('tooled horn','fog horn','frost horn','fire horn','tempest horn','ether horn','shadow horn','chrome horn','death horn','horn of plenty'):
  center('.......bbb/.......bhb/.......bhb/b.....bhbb/bb...bhbbb/bbb.bhbbb/.bbbbbbb/..bbbbb')
  stamp(6,2,{'tooled horn':'..X.X.X/...XXX','fog horn':'..PQPP/PQPP.P','frost horn':'..B.B.B/...BBB/..BBBBB','fire horn':'..D.C./.DCHCD/DCHHHC','tempest horn':'...BHH/..HHH/...HHH/...H','ether horn':'..I..T/.I.TI../..TT','shadow horn':'..RRR/.RAAAR','chrome horn':'..NPPP/..NPPP','death horn':'..NNNN/..NAAN/..NNNN/..N.N','horn of plenty':'..DFGH/.GDCGHC/..HHHH'}[n]);return finish('horn')
 if n in FOOD or n in TOOLS:
  center(FOOD.get(n) or TOOLS[n]);return finish({'ugh memory to create inventory window':'inventory window','condome':'sealed packet','soft chastity belt':'belt','harrada':'branch','lichor':'droplet','bitcher':'handheld device','corpse':'crossed bones','severed hand':'palm'}.get(n,n))
 if n.endswith(' sweets'):
  typ=['white','brown','green','pink','black','yellow'].index(n.split()[0])
  center(['hh..bbbb..hh/hhhbhhbbbhhh/hbbbbbbbbbbh/hhhbbbbbbhhh/hh..bbbb..hh','..bbbbb/.bhhbbbb/bhhbbbbbb/bbbbbbbbb/.bbbbbbb/..bbbbb/...OO/....O/.....O','.....hh../....hhh.h/...bbbbhh/..bhhbb/.bhhbbb/hbbbbb/hhhbb/hhh','..bb....bb/.bhhb..bhbb/bhhbbbbbbbb/bhbbbbbbbbb/.bbbbbbbbb/..bbbbbbb/...bbbbb/....bbb/.....b','..bbb.bbb/.bhbbbhbbb/bhbbbbbbbbb/bbbbbbbbbbb/.bbbbbbbbb/..bbbbbbb','bb...bb/.bb.bbb/..bbbb/.bhhbbb/bhhbbbbb/bbbbbbbb/.bbbbbb/..bbbb'][typ]);return finish('sweet')
 if 'box' in n or 'container' in n or 'chest' in n or n.endswith((' kit',' pack')):
  if 'chest' in n:
   center('..bbbbbbbbbb/.bhbhbbbbhbbb/bhhhhhhhhhhbbb/bKbbbbbbbbbbKb/bbbbbbbbbbbbbb/KKKKKKXXKKKKKK/bbbbbbXAbbbbbb/bbhbbbbbbbbhbb/bbhbbbbbbbbhbb/JJJJJJJJJJJJJJ')
   if 'treasure' in n:stamp(4,2,'XHHX.XHX/XNHHXXNH')
   return finish('arched chest')
  center('..bbbbbbbbbb/.bhhhhhhhhbb/bbbbbbbbbbbbR/RRRRRRRRRRRRR/bbbbbbbbbbbbR/bhbbbbbbbhbbR/bbbbbbbbbbbbR/bbbbbbbbbbbbR/RRRRRRRRRRRRR')
  if 'kit' in n or 'pack' in n:stamp(5,1,'RRRRRR/R....R')
  mark={'wooden box':'L.....L/.L...L/..L.L/...L','wooden container':'L..L..L/L..L..L/L..L..L/L..L..L','metal box':'PhPPPhP/PPPRPPP/PhPPPhP','top box':'..X/.XXX/XXXXX/..X','high-tech container':'EWWWE/WAAAW/EWWWE','cooling box':'B.B.B/.BBB/BBBBB/.BBB/B.B.B','liquid box':'...Z/..ZZZ/.ZZBBZ/BBBBBBB','defusing box':'HHHHHHH/H.AR.AH/HHHHHHH','tinning kit':'PPPPPP/PNPNPP/PQPPPP/PPPPPP','binning kit':'KKKKK/KLKLK/KLKLK/KKKKK','intelligence pack':'..RRRR/...RR/...RR/..RRRR','beauty pack':'U.U.U/.UUU/UUUUU/..U','material kit':'QH..X/QQHHX/QKXXX','box containing little plastic cards':'PNNNNN/PPNNNNN/PPPNNNNN','box of obscure-looking glass devices':'Z.Z.Z/ZNZNZ/ZZZZZ/ZZZZZ'}
  stamp(4,7,mark[n]);return finish('fitted case')
 if 'bag' in n or 'sack' in n:
  center('..bb.bbbb/..bhbbbb/...bbbb/...XXXX/..bbbbbb/.bhbbbbbb/bhhbbbbbbb/bhbbbbbbbb/bbbbbbbbbb/bbbbbbbbbb/.bbbbbbbb')
  stamp(5,8,{'bag':'..J./.J/J','rugged sack':'LLL/LJL/LLL','handybag':'KKKK/K..K/KKKK','leather bag':'XXXX/..X/..J','potato bag':'KLLK/KLKK/.KKK'}[n]);return finish('drawstring sack')
 if 'lantern' in n:
  center('...bbb/..b...b/..b...b/.bbbbbbb/bbbbbbbbb/.bOOOOOb/.bOHXHOb/.bXHHHXb/.bXCHCXb/.bbbbbbb/bbbbbbbbb')
  if 'dwarven' in n:stamp(3,6,'X...X...X/X...X...X/X...X...X/X...X...X')
  if 'dim' in n:stamp(5,6,'RRRRR/RRKRR/RXKXR/RKKKR')
  return finish('lantern')
 if 'bell' in n:
  center('...bb/...bb/..bhbb/.bhbbbb/.bhbbbb/.bhbbbb/.bbbbbb/bbbbbbbb/..bbbb')
  if 'silver' in n:stamp(5,9,'NNNNNN')
  return finish('bell')
 if 'pick' in n:
  center('...bbbbbb/..bhhhbbbb/.bb..KK..bb/b...KK.....b/...KK/..KK/.KK/KK')
  stamp(5,3,{'pick-axe':'..bh','unwieldy pick':'bbbbbb/bhhhhh/bbbbbb','conglomerate pick':'.bhR/bRhb','conundrum pick':'...bh/.hbh','bronze pick':'..XX/.X..X','brick pick':'..bbb/bbRbb/bRbbb','nano pick':'..bhh/..hhb/.bb','mysterious pick':'h..b/..bhb','mystery pick':'...b/h.bb/.hb'}[n]);return finish('mining pick')
 if 'horn' in n:
  if 'unicorn' in n:
   center('.........h/........bh/.......bh/......hbb/....bhbb/...bhbb/..hbbb/.hbbb/bbbb/bbb')
   if 'replica' in n:stamp(3,9,'X..X/.XX/..X')
  else:
   center('.......bbb/.......bhb/.......bhb/b.....bhbb/bb...bhbbb/bbb.bhbbb/.bbbbbbb/..bbbbb')
   stamp(6,3,{'dark horn':'..S..S/..SSSS','titanium horn':'..PPPP/..ZZZZ','sky horn':'Z....Z/.ZZZZ','arcane horn':'.I.I/.III','brick horn':'..R.bR/..bbRb','bubblehorn':'Z.Z..Z/.Z.Z.Z','horn':'...hbb'}[n])
  return finish('horn')
 if n in ['lightsaber','double lightsaber','lower arm sword','sith staff','laser pole','laser sword','lighttorch','pink lightsword','pink double lightsword','beamsword','jeontu geom','budo no sasu']:
  a.path(b,2,14,14,2);a.path(b,1,14,14,1);a.path(h,1,13,13,1)
  if 'double' in n:
   a.path('R',6,9,9,6);a.path('Q',6,10,10,6)
   if 'pink' in n:a.path('U',2,12,12,2)
  else:
   a.path('R',1,14,4,11);a.path('Q',2,14,5,11)
   if 'sword' in n:a.path('X',3,8,8,13)
   stamp(10,2,{'lightsaber':'..bh','lower arm sword':'..bh/.bbh/bbh','sith staff':'b.b.b/.bbb/..b','laser pole':'..hbb/..b','laser sword':'...b/..hh','lighttorch':'bhbh/.bbh/.bhh','pink lightsword':'..UU/.UUU','beamsword':'bbb.b/bbb/.bb','jeontu geom':'...h/..bh/.bh','budo no sasu':'b..b/.bbb/bbb'}[n])
  return finish('double beam' if 'double' in n else 'long beam')
 if n in ('lenses','shield pate glasses','radioglasses','boss visor','night vision goggles','protective glasses'):
  center('.bbbb...bbbb/bhZZZbbbZZZhb/bZZPPb.bPPZZb/bZPPPb.bPPPZb/.bbbb...bbbb')
  stamp(2,4,{'lenses':'..Z......Z','shield pate glasses':'...bbbbbb/..bbbbbbbb','radioglasses':'C.........C/CC.......CC/CCC.....CCC','boss visor':'bbbbbbbbbbb/bbbbbbbbbbb/bbbbbbbbbbb','night vision goggles':'...bbbb/..bGGGGb/.GGGGGGGGG/.GRRG.GRR','protective glasses':'NNNNNNNNNNN/N.........N'}[n]);return finish('eyewear')
 if 'stethoscope' in n:
  center('b....b/b....b/b....b/.b..b/..bb/..b...bb/..b..bhhb/..b...bb/...b..b/....bb')
  if 'unstable' in n:stamp(9,4,'HH/..H/.HH')
  return finish('stethoscope')
 if 'opener' in n:
  center('.......bbb/......b.bb/.....bb.b/....bb/...bb/..bb/.bb/RR')
  if 'laser' in n:stamp(9,3,'HHH/HHH')
  return finish('can opener')
 if 'marker' in n:
  center('.........K/........bb/.......bHb/......bbb/.....bbb/....bbb/...bbb/..bbb/.RRR/RRR/RR')
  if 'magic' in n:stamp(3,3,'.H/HNH/.H')
  return finish('marker')
 if 'fist' in n:
  center('.bb.bb.b/bhbhbhbhb/bbbbbbbbb/bRbbRbbRb/.bbbbbbbbb/.bhbbbbbbb/..bbbbbbb/..RRRRRR')
  stamp(5,7,{'powerfist':'..HH/.HH/HHHH/..H','laserfist':'b.bb.b/b.hh.b','saturnite fist':'..b./.hbh/hbbbh'}[n]);return finish('gauntlet')
 if 'wired' in n or 'electronic' in n:
  center('bbbbbbbbb/bRRRbbRRb/bRWRbbRRb/bRRRbbRRb/bbbbbbbbb')
  count={'two':2,'three':3,'four':4,'many':5,'highly':6}[n.split('-')[0]]
  for i in range(count):a.path('DBHGUP'[i],3+2*i,5,3+2*i,3,2+2*i,2)
  return finish('wired device')
 raise ValueError((family,label))
