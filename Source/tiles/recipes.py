"""Explicitly assigned, layered 16x16 designs. No name guessing or random colors."""
def build():
 out={}
 def start():
  nonlocal a
  a=[['M']*16 for _ in range(16)]
 def stamp(x,y,pattern,swap='',flip=False):
  table=dict(zip('XYZ',swap))
  for v,row in enumerate(pattern.split('/')):
   for u,p in enumerate(row[::-1] if flip else row):
    if p=='.':continue
    if not (0<=x+u<16 and 0<=y+v<16):raise ValueError((pattern,x+u,y+v))
    a[y+v][x+u]=table.get(p,p)
 def save(group,name):
  out[group,name]=''.join(map(''.join,a))
 a=[]
 for name,size,pose,color in [('small ant',0,0,'AON'),('slow ant',1,1,'APO'),('ant',1,2,'AON'),('black ant',2,0,'AAP'),('red ant',2,1,'ADC'),('queen ant',2,2,'AIH')]:
  start()
  # Six jointed legs, head, two antennae, thorax and segmented abdomen.
  x=4-size;y=10-size+(pose==1)
  stamp(x+1,y-2,['X..X.X/.XX.X','X.X..X/.X.XX','X..X..X/.XX.XX'][pose],color)
  stamp(x+1,y+2,['.X.X.X/X..X..X','..X.X.X/.X.X..X','..X.X.X/.X..X..X'][pose],color)
  stamp(x-2,y-3,['X..X/.XX','X..X/X.X','X.X/.XX'][pose],color)
  stamp(x-1,y-1,'.XX/XZYX/XXY/.X',color)
  stamp(x+2,y,'XYXX/.XX',color)
  if name=='queen ant':
   stamp(5,2,'..BBB/.BNNB/BNOOB/BOOPB/PPPB/PP')
   stamp(0,4,'H.H.H/HHHHH/.CCC')
  stamp(x+5,y-1-size//2,['.XX/XYX/.XX','.XXX/XZYYX/XYYXX/.XXX','..XXX/.XZYYX/XYYXYYX/XYYXYXX/.XXXXX'][size],color)
  save('ant',name)
 for name,light,shape in [('firefly','NB',0),('lumineous firefly','HG',1),('bee','HC',2),('mithril beetle','NO',3),('roach','KJ',4)]:
  start()
  stamp(1,5,'X.X/.XX/...X','A')
  stamp(3,9,'..X.X.X/.X..X..X/X....X..X','A')
  stamp(2,7,'.AA/ANAA/AAA')
  if shape<=2:
   stamp(5,6,'AAAA/AXYXAA/AAXYYXA/.AAAAA',light)
   stamp(6,1,['...PP/..PNP/.PNOP/PNOP/POP/PP','PP...PP/PNP.PNP/.PNPNOP/.PNOOP/..POP/..P','..PP.PP/.PNPPNP/PNNPNOP/POOPOP/.PPPP'][shape])
   if shape==2:stamp(8,7,'AHAH./AHAAHA/AHAHA.A/.AAA')
   else:
    stamp(9,7,'.YYY/YXXXY/YXXXY/.YYY',light)
    stamp(11,4,'X...X/...X/....X/...../...../...../....X/...X/X',light)
  elif shape==3:stamp(4,4,'..AAAAAA/.APNANOPA/APNOAOOPPA/ANOOAOPPPA/APPPAPPPPA/.AAAAAAAA')
  else:stamp(4,6,'..AAAAAAA/.AKKKJJJJA/AKJAJJJJJJA/AJJJAAAJJA/.AAAAAAAA')
  save('ant',name)
 for name,hue,w in [('blue blob','EBN',0),('green blob','FGH',1)]:
  start()
  stamp(1,5 if not w else 4,['.....XXX/....XZZYX/...XZYXYYX/..XYYYYYYX/..XYXYYYXYX/.XYYYYYYYYYX/XYYXYYXXYYXYYX/.XXXXXXXXXXXX','...XXX/..XZZYX.XXX/.XZYXYYXYZYX/.XYYYYYYYYYX/XYXYYYYXYYYX/XYYYXYYYYXYYX/XYXYYYYYYXYYYX/XXYYYYXXYYYXX/..XXXX..XXX'][w],hue)
  save('blob',name)
 for name,wing in [('fruit bat','JKK'),('cave bat','APP')]:
  start()
  shape='...XX/..XYZX/.XYYXX/XYYX.X/XYX..X/XX' if name=='fruit bat' else 'XX/XZX/XYYX/XYYYX/XYXXYX/X.X.XX'
  stamp(0,3,shape,wing);stamp(10,3,shape,wing,True)
  stamp(5,4,'X....X/XX..XX/XYYYYX/XDYYDX/.XXXX/.XYYX/..XX/.X..X',wing)
  if name=='fruit bat':stamp(6,11,'.F/.CC/CHCC/.CC')
  else:stamp(6,8,'N..N')
  save('bat',name)
 return out
