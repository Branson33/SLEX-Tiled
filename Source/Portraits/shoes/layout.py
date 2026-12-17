"""Letterpress for individually laid-out footwear. Every block in the four
columns is an explicitly painted stamp. No inference, random or pose code."""
from pathlib import Path
import sys,json
q=Path(__file__).resolve().parent
from monster.paws import Canvas,colors,ANSI
rows=list(map(json.loads,(q/'list.jsonl').read_text().splitlines()))
# The baseline of the sole is row 11. Stamps are in world coordinates.
quarters={
'A':(7,1,'straight laced shaft','AAAAAAA/AZXXXYYA/AXOOXYA/AXYXXYA/AXOOXYA/AXYXXYA/AXOOXYA/AXYXXYA/XXXOXYA/XXXXYYA'),
'B':(6,0,'turned shearling cuff','.AAAAAAAA/AONNONOOA/AOOOONOQA/.AYYYYYA/.AZXXXYA/.AXOOXYA/.AXYXXYA/.AXOOXYA/.AXXXXYA/.XXXYYY A'.replace(' ','')),
'C':(6,1,'high front tongue','AAA/AZZA..AAA/AXXAAA XYA/AXOXXXYA/.AXXXXYA/.AXOOXYA/.AXXXXYA/.AXOXXYA/.XXXXYYA'.replace(' ','')),
'D':(6,0,'raked upper','..AAAAAA/..AZXXYA/..AZXXYA/.AZXXXYA/.AXXXYA/.AZXXYA/.AXQXQA/.AXXXYA/.AXXXYA/.AXXXXYA/.XXXXYYA'),
'E':(7,3,'combat cuff','..AAAAAA/AAZXOXXA/AZXXHXYA/AXOOXXYA/AYYYYXYA/AZOOXXYA/XXOXXXYA/XXXXYYYA'),
'F':(7,0,'flared collar','A.....AA/AZAAAAZA/AZXXXYA/.AXOOYA/.AXXXYA/.AXOOYA/.AXXXYA/AXOOXYA/AXXXXYA/XXZXXYA/XXXYXYA'),
'G':(6,2,'wrapped boot','AAAAAA/AZXXYA/AYYXYAA/.AZOOXYA/.AXYYYA/.AOXXYA/.AXYXYA/.XXOOXYA/.XXXXYYA'),
'H':(6,0,'broad buckled collar','..AAAAA/AAZXXXXAA/AZZZZXXYA/AYYYXHXXA/.AAXXXXA/..AZXXYA/..AZXXYA/.AZXXXYYA/.AXXHHXYA/.XXXXXYA/.XXXXYYA'),
'I':(7,1,'slanted riding boot','....AAAA/..AAZXYA/AAZXXXYA/AXXXXXYA/AYYYHYYA/.AZXXYA/.AXXXYA/AXXXXYA/AXXXXYA/XXXXYYA'),
'J':(7,0,'high narrow leg','..AAAA/..AZYA/..AXYA/.AZXYA/.AZXYA/.AXXYA/.AXXYA/AXXXYA/AXXXXYA/ZXXXXYA/XXXXYYA'),
'K':(7,2,'reinforced ankle','...AAAAA/.AAZXXYA/AXXXOOXA/AXOOXXYA/AXXXYYAA/AXOOXYA/XXXYXYA/XOXXXYYA/XXXXXYYA'),
'L':(7,3,'quilted cuff','AAAAAAA/AONOONA/AQOOOQAA/.AXXHXYA/.AXXXXYA/AXHXXXYA/XXZXXXYYA/XXXYXYYA'),
'M':(7,4,'running collar','AA....AA/AZAAAAZA/AXZOOXYA/AXXYYXYA/XOXZZXYA/XXXXXYA/XXXYYYA'),
'N':(7,5,'low trainer','...AAAA/AAAZXXA/AZOXYYAA/XXYXXXYA/XZZZZXYA/XXYYYXYA'),
'O':(6,3,'high-top tongue','AA/AZA....AA/AXXAAAAZA/AXOXXXZYA/.AXOOXXYA/.AXXOOXYA/.XXXXYYYA/.XYYXXYYA'),
'P':(7,6,'scooped pump','.....AAA/....AZYA/...AZXYA/.AZXXXYYA/XXXXYYYA'),
'Q':(7,5,'tapered heel cup','....AA/....AXA/...AZYA/..AZXXA/.AXXXYA/XXXYYYA'),
'R':(7,5,'crossed straps','AA....AA/.ZX..XA/.AXXAXA/..AXXYA/.XY.YXA/XXYYYYYA'),
'S':(7,3,'ankle loop','..AAAAA/.AXZZZXA/..AYYYA/.....XA/....AXA/..AZXXA/.AX..YA/XXXYYYA'),
'T':(7,5,'sling back','......AA/....AZXA/...AX.YA/.AZA..YA/AX...XYA/XXXXYYYA'),
'U':(7,4,'strapped ankle','AA..AAA/AZAAZYA/AXOOXYA/.A.Y.XA/..AZXXA/.AX..XA/XXXYYYA'),
'V':(6,6,'soft vamp','.......AA/.A...AZXA/.AZXXXYA/.XXZXXYA/.XXXYYYA'),
'W':(7,4,'two broad straps','...AAAAA/..AZXXYA/..AXYYAA/..XY.AA/.AZ..XA/AX..AXA/XYYYYYA'),
'X':(7,2,'cross-laced shaft','.....AA/..AAZA/AA.ZYA/AZZAYA/.AXYXA/..AZXXA/..AXYYA/.AZXYYA/XXXXYYA'),
'Y':(7,4,'stiff ankle collar','.....AA/.AAAAZA/.AXXHYA/AXXOOYA/AXXYYYA/XXOXXXYA/XXXXXYYA'),
'Z':(7,2,'plush winter boot','..AAAAA/.AOONOOA/ANOONOQA/AYYYYAA/.AZXXYA/.AZXXYA/.AXXXXYA/XXYXYXYA/XXXXYYYA')}
toes={
'a':(1,7,'round toe','....AAA/..AAZZX/.AZXXXO/AZXXXXY'),
'b':(0,8,'pointed toe','.....AA/..AAZZXX/AOZXXXYY'),
'c':(1,6,'steel toe','....AA/...AXXA/.AAZXXY/APZZPXX/AQQPPYX'),
'd':(2,6,'chunky tip','...AAA/.AAZXX/AZXXOX/AXOXXY/AXYYXX'),
'e':(0,6,'raised forefoot','......AA/.AA..AZX/AZXAAZXX/AXZZXXXX/.AYYXYXX'),
'f':(2,7,'peep toe','....AA/..AZXA/.AX.YX/AZ..YX'),
'g':(1,6,'toe loop','..AA/.AZXA/AZ.YA.A/AX.XXAX/AX..YYX'),
'h':(1,7,'lace panel','...AA.A/..AXOAX/AAZXOXX/AZZXXXY'),
'i':(0,8,'low slipper','..AA/.AZZAAAX/AXXXZZXX'),
'j':(1,5,'hiking toe','.....AA/....AZX/...AXXO/AAAZXOX/AZXXXOX/AYYYYXX'),
'k':(0,7,'twin loops','..AA.AA/.AXAAXXA/AZX.Y.YX/AX..X.XX'),
'l':(2,8,'narrow toe','...AAA/.AAZXX/AXZXXX'),
'm':(1,5,'curled toe','AA/AZA/AXA..AA/.AXAAZX/.AXZXXX/..AYYXX'),
'n':(2,6,'open strap','AA/AZA/.AXA.A/..AXAX/..AXXX'),
'o':(0,7,'bound toe','.....AA/.AAAAZX/AZXXXOO/AYOXXXX'),
'p':(1,7,'stitched toe','....AA/.AAAZXA/AOXOOXX/AYYXXXX'),
'q':(0,5,'stepped tongue','......AA/.....AZA/....AXXA/..AAZOOX/.AZXXXXY/AXXXYYXX'),
'r':(2,5,'high front loop','...AA/..AZA/.AZ.XA/AX..XA/AX..XX/AY...X'),
's':(0,6,'capped forefoot','....AAA/...AZXX/.AAZXOO/AOPPPXX/AQRRQXX'),
't':(3,7,'square toe','..AAA/.AZXX/AZXXY/AXYXX')}
soles={
'a':(1,11,'flat sole','AOOOOOOOQQQQQA/.AAAAAAAAAAAA'),
'b':(0,11,'cleats','ARQQQQQQQQQQQRA/.AAAAAA.AAAAAA/.AA.AA...A.AA'),
'c':(1,11,'platform','APPPPQQQQQQQQA/ARPPPPPRRPPQRA/ARRRRRRARRRRRA/.AAAAAA.AAAAA'),
'd':(1,11,'needle heel','AQQQQAAAARRRRA/.AAAA....A.AA/...........AA/...........AA'),
'e':(1,11,'block heel','AQQQQQQAARRRRA/.AAAAAA..ARRRA/.........ARRRA/.........AAAAA'),
'f':(1,11,'wedge','ARQQQQQQQQQQQA/.ARRXXXYYYRRA/...ARRXYYYRA/......AAAAA'),
'g':(0,11,'ridged sole','AAOZOZOOOOOQQAA/..ARPPRRRPPRRA/...AAA.AAA.AA'),
'h':(0,11,'cone heel','AQQQQQAAARRRRA/.AAAAA....ARA/..........AA/..........AA'),
'i':(2,11,'slim sole','AOOOOQQQQQRA/.AAAAAAA.AA'),
'j':(0,11,'raised heel','AAQQQQAAARRRRA/..AAAAA...ARA/...........AA/............AA/...........AAA'),
'k':(1,11,'lug sole','AQQQQRQRRRQQRA/.ARRRAA..ARRA/.AAA.....AAA'),
'l':(1,11,'thick platform','AROQQQQQQQQQRA/ARYYYYYYYYYYRA/ARRRRRRRRRRRRA/.AAAAAAAAAAAA'),
'm':(1,11,'wedge sole','AQQQQQQQQQRRRA/.AAXXXYYYYRRA/..AAAXXXYYRRA/....AAARRRRRA/.......AAAAA'),
'n':(1,11,'wooden risers','AXXXXXXXKKKKKA/.AJJA....AJJA/.AJJA....AJJA/.AAAA....AAAA'),
'o':(0,11,'narrow heel','AAQQQQQAAAQQQAA/..AAAAA....AA/..........AA/.........AA/.........AA'),
'p':(1,11,'deep tread','AOOOOOOOOOQQRA/.ARRRRRRRQRRA/.AA.AA.AA.AA/....AA....AA'),
'q':(2,11,'heavy block heel','AQQQRAAAARRRA/AAAAA..ARRRRA/.......ARRRRA/.......AAAAAA'),
'r':(0,11,'roller wheels','AAPPPPPPPPPPPAA/.AAA.AAA.AAA./.AOA.AOA.AOA./.AAA.AAA.AAA.'),
's':(1,11,'bevelled heel','AQQQQQAARRRRRA/.AAAAA..ARRYRA/.........ARRA/.........ARA/........AAA'),
't':(0,11,'upturned sole','AAQQQQQQQQQQAA/..AAARRRRAAA/.....AAAA')}
emblems={
'A':(4,4,'bow','X...X/ZX.XZ/.XHX./..X..'),
'B':(5,5,'buckle','..XXX/.AXAX/..XXX'),
'C':(11,2,'side plume','...Z/..ZX/.ZXX/XX.'),
'D':(3,3,'wing','Z.../XZ../.XZX/..XX/...X'),
'E':(13,5,'loop','XXX/X.Z/X.X/XX.'),
'F':(1,5,'flower','.U./UHU/.U.'),
'G':(4,5,'tongue','AX/AX/AZ/.X'),
'H':(11,6,'gilt clasp','.X./XHX/.X.'),
'I':(8,5,'zipper','P/Q/P/Q/P'),
'J':(4,2,'folded rim','AA/AZX/.AXX'),
'K':(12,4,'leather strap','..XX/.XZ./XX../X...'),
'L':(1,6,'stitching','..XX/.X.X/X..X'),
'M':(4,6,'strap','ZZXXX/..YYX'),
'N':(11,1,'trailing cord','XX../.XX./..X./..AX/...X'),
'O':(5,4,'brass ring','.XX./X..X/X..X/.XX.'),
'P':(0,5,'silver tip','P../.P./..P/..Z'),
'Q':(10,5,'cloth knot','X..ZX/.XHX./.ZXX.'),
'R':(3,5,'leaf','..F/FGF/.GG/..F'),
'S':(9,6,'stripe','...Z/..Z./.Z../Z...'),
'T':(13,3,'high tab','AXA/AXA/AYA/AX.'),
'U':(0,7,'pale stitching','AOOO/...O'),
'V':(11,5,'folded wing','....Z/..ZZX/.XXZ./.ZX..'),
'W':(3,4,'wide buckle','AOOOA/AO.OA/AOXOA/.AAA.'),
'X':(10,3,'top ties','X...X/.X.X./..H../.X.X.'),
'Y':(1,6,'bright edge','ZZ../.ZZ./..ZX'),
'Z':(5,5,'diagonal wrap','Z..../.ZX../..ZX./...XX')}
# Manual plate directions in roster order. Quarter, toe, sole, emblem.
codes="""
SgeH PadF BcbK IasX RkoQ MpgM GatA NhaZ XmoD UqfB
MhiS DasI CjpG HpeN AkcJ TndC FdlT WgiH JbsO EdkU
UfdO SkeE WnjB TfoR HchI EdbM OsgS NpaY FmsE KdeG
BjlN RgeV QcoH PbjQ XrdV SksC NhtL AspB OhdQ RkiY
QbdF HsbF VmiA WgfR KjpT UknB SfjO DpeX MaaF NogZ
XmoV GdfO VltS NfiA ZpdH IecC TkiH MqgW CmbO YltB
FesD QajI PloF GakE JmdN AebZ BdeQ KjgC RbdB VmtF
HksX FmhN NoaQ MdtB CslE ZjcA UgfF VdpL PfoM QtdK
WgcY KmkN QldH PaoA BpbT TkjW NdtZ XfaC VpgM EskG
HdlJ MpiF JmoC ZepK NqgO UfiA RgjX OabH TmoV VhtR
AmeJ SkcQ HdsK OpiG WflC DecX IceB UleO RncA BsqI
LdgF TgtZ JbkI HspT WleB MhaQ ZmsG SroV PbdH QajX
VksR QloS PbdY XmhN FqhJ NpiO VfoE KckW SgdR UksV
YliF QfoV EsmB RgfA CajK WkmE DbsH OmpE MptY HmeC
QbjA OqsD YmdV MebG VpaF NoiS SkoA ApsX ZecJ CbhU
LhbS HaeB IqdX GmtK FslG PfoQ DteM EchE VsdQ TmhN
XrnD OsgV JaeI FgdC NqaA KspB RnmY UffH MdgM WrdA
GcqN XpkR OehT TffF QkdE HgcX EsgH KcbQ MqgF NptA
PihF AqdO HcpI RntZ CjkK XmoC DldJ FteV BmdB VaiA
XjdV UpoD NdaF JtoI MpaR HceG QldX OegS PjoF LpkJ
NhiA ImsV QbjH WrfB YakS MobL GlsC KsqT PadK XemJ
FqoD SniM OscG NftY UgiE QndF WltA CdkO HrsI AhsE
TrmH UmdF XgfD SraA NpgQ BqsK OelZ PijI EcpT HadN
RkfO GmqJ KsoV WniY SkmR MjrS QaeF ZqlB UgnL HjqK
PdoI QfjB XrsE BmsN YdfO VotA KegG AipT JfdV CskB
QroW HcbD HmhX KckE VpaD NhiY VotZ PmtA VhaM OqgE
MabQ DskN TkiB PtdF NhdS EjpY CokL VltA LdlK AqbJ
OpaF QkjY PfdI GceE IpcX KqbO QadC WkoH SgnB NpgM
RroH PloQ UseX IdjI VmtL DnoE KseN MspU YbsG ViiR
OegA BdkX JmsK QeoB WdpF HjkN DaeH NsgY TftF VhaA
FmeQ MipL OdbZ KqeC QsdV PboH VljW UqoN MdtF VgaB
LmsE HfoA SgiF VftA UpiO PirL WfeC EshB QlkK DpkI
MolC RkeZ BdsT PedO XgsJ GekT VaiF IoeK AseB HfqE
EdrD YqjV FdsO NetQ RffA QgjW KcpK MhiF SroX IadV
AjeG BpeA OagM WkgB MsbS ZhlN CdpI HtcJ UinH LjbY
NpgV JkbT VtaR TgmO UfqQ FpeN YcbD RndH OhgM DjsI
WnmA QihF XqrO BafX PjoA NegY MdpF EseJ ZtbO WkjE
AreB QtdS ProF IakZ OqfD YhgV NibL HseT CpsC VqhB
KdeJ NhaB VliF EqpM SjdA PgoC BplK QfjS JndC PfdQ
ZmgN WomV OijQ GebR
""".split()
assert len(codes)==len(rows),(len(codes),len(rows))
retouches={}
pins={
'star':(0,0,'.AA../.ZH./AHHHA/.HZ./.A.'),
'lace':(1,2,'A.A..A/AZAZAA/.AXXA/A.AAZA/A...A'),
'flag':(2,1,'AAA./AZHA/AXXXAA/AAAA/A/A'),
'fur':(1,1,'...AA/..ANA.A/.ANONA/AONOOA/.AAPAA/..AA'),
'wing':(0,0,'AAA/AONAAA/.ANNOAA/..AONOA/...APPO/....AAA'),
'bow':(1,1,'AA..AA/AZAAZA/AXHHXA/.AXXA/AX..XA/A....A'),
'spur':(1,2,'.A.A/AHQHA/.QXQAA/AHQHA/.A.A'),
'ice':(0,1,'..AA/A.Z.A/.AZPA/AZZZZA/.APZA/A.Z.A/..A'),
'belt':(1,2,'AAAAAA/AHZHHA/AO..OA/AHHHHA/AAAAAA'),
'bubble':(2,0,'.AAA/AZZXA/AZXYA/AXYYA/.AAA'),
'heart':(0,1,'.AA.AA/AZZAIXA/AZIXXYA/.AXXYA/..AYA/...A'),
'flame':(1,0,'...A/..AD/..ACA/A.ACC/AADCHA/ADCHHA/.AAAA'),
'leaf':(1,0,'...AAA/..AGGA/.AGFGA/AGFGA/AFGA/A.A'),
'rose':(1,2,'.AAAA/AICIIA/AUUCCA/AIUIIA/.AAAA/.G.G'),
'bolt':(1,0,'..AAA/.AHHA/AHHA/ACHHHA/..AHA/..AA/..A'),
'heel':(12,0,'AA/AZA/AXA/AXA/AXA/AYA/AYA'),
'loop':(8,0,'.AAA/AZOZA/AX.YA/AZ.YA/AX.YA/AY.YA/AY.YA'),
'ring':(5,1,'.AAAA./AHHHHA/AH..HA/AH..HA/ACHHCA/.AAAA'),
'sun':(6,0,'..H/H.A.H/.AHHA/.ACCA/H.A.H/..H'),
'link':(1,0,'AA...A/AHA.AHA/AHAAAHA/.AHHHA/..AAA'),
}
edits={84:'fur',91:'bow',115:'loop',136:'lace',138:'heart',145:'wing',151:'belt',161:'ice',165:'star',168:'ring',177:'ice',178:'bolt',182:'flag',192:'bubble',194:'wing',195:'heart',197:'rose',205:'sun',217:'leaf',219:'lace',224:'loop',226:'ring',228:'star',237:'spur',246:'bolt',249:'flame',256:'leaf',259:'lace',260:'ring',263:'heel',265:'flame',266:'flag',274:'bow',275:'belt',279:'heel',281:'rose',284:'bow',286:'spur',290:'link',296:'wing',297:'star',302:'lace',303:'flame',308:'bubble',313:'rose',317:'link',322:'bubble',327:'belt',336:'flag',337:'fur',338:'sun',340:'bolt',341:'fur',342:'loop',344:'wing',345:'ice',346:'star',347:'spur',350:'lace',358:'heel',359:'link',364:'ring',365:'heart',371:'sun',377:'flag',380:'belt',381:'leaf',383:'bolt',386:'wing'}
def make():
 out={}
 for i,(m,code) in enumerate(zip(rows,codes)):
    c=Canvas()
    b,s,h,a=colors(m)
    note=[]
    for letter,bank in zip(retouches.get(i,code),(quarters,toes,soles,emblems)):
        x,y,label,tile=bank[letter]
        c.stamp(x,y,tile,b+s+h)
        note.append(label)
    if i in edits:
        x,y,tile=pins[edits[i]]
        c.stamp(x,y,tile,b+s+h)
        note.append(edits[i]+" detail")
    for x,y,ink in {0:[(4,7,"NW")],5:[(5,9,"DCHFET")],57:[(5,9,"DCHFETI")],118:[(4,9,"NN")],129:[(9,6,"NW")],372:[(8,10,"II")]}.get(i,[]):
        c.stamp(x,y,ink)
    out[m['key']]=[c.tile(),', '.join(note).capitalize()+'.']
 (q/'art.json').write_text(json.dumps(out))
make()
