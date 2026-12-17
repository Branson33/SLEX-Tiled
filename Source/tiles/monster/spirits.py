"""Undead. Local anchors tie the hands, worn layers and trailing cloth to the
same gesture. The face comes last so that the silhouette can vary without
a shoulder or a cape covering the expression. All art uses the 16px grid.
"""
import re
from .paws import Canvas, colors, rng

def bound(i,lo=1,hi=14):
    return max(lo,min(i,hi))

# X body, Y shadow, Z light, * spell. Separate expressions for the
# solid bone mask, the swept hairline and the highly simplified apparitions.
FACES={
    'lich':(
        '.ONNO./ONNOOQ/OAAOAA/O*AO*A/.OAOO./.OAOA.',
        '.OOO./ONNOQ/A*OA*/OOAOQ/.OAQ./.Q.Q.',
        '..ONN./.ONOOQ/.AAOAQ/.A*OA*/.OAOO./..OAO.',
        '.NNOO./ONNOOQ/OAAOAQ/O*OO*A/..AOQ./.OAOA.'),
    'mummy':(
        '.ZZXX./ZZXXXY/XAAAXX/X*A*AY/.XXXZY/.ZZXY.',
        '.ZXXY./ZZXXXY/ZXXAAA/AA*X*A/.XXXYY/.ZXXY.',
        '.ZZZX./ZZXYYY/XAXAAY/X*XX*Y/.ZXYY./.XXXY.',
        '..ZXX./.ZZXXY/XXYYYY/A*A*AA/.XZZXX/.ZXXY.'),
    'vampire':(
        '.RAAR./ARRRAA/OAAOAA/O*OO*Q/.OYYO./.NQQN.',
        '.RAAA./ARAAAR/AAOOAA/ODQODQ/.OYYO./.NQQN.',
        '.RRAA./AAAAAR/OAAOOA/DQODQA/.YYYQ./.NONQ.',
        '.RAAA./RAAAAA/AAOOAQ/ODQODQ/.OYYO./.NQQN.'),
    'wraith':(
        '..ZXX./.ZXXXY/XAAAAY/X*A*AY/XXAAYY/.XYAY.',
        '...XZ./..ZXXY/.XXXYY/XAAAAY/.*A*AY/.XAAYY',
        '..ZXX./.ZXYYY/XXAAAY/X*A*AY/.XAAYY/.XYAY.',
        '.ZXX./.XXXY/XAAAY/X*A*Y/.XXYY'),
    'ghost':(
        '..ZXX../.ZZXXXY/ZXXAXAY/ZXAAXAY/.XXAAAY/.XXXXY.',
        '.ZXXX./ZZXXXY/XAAXAY/XAXXAY/.XAAAY/.XXXY.',
        '.ZXXX./ZZXXXY/XAXXAY/XAXXAY/XAAXXY/.XXXY.',
        '.ZZXX./ZZXXXY/XAXAAY/ZXAXXY/.XAAXY/.XXXY.')
}
def spirit_light(n,fx,f):
    for kw,dmg,paint in (
        ('fire|flame|hell|volcan|lava|hot|inferno|burn','AD_FIRE','HC'),
        ('acid|corro|poison|slime|venom|toxic|noxious','AD_ACID AD_DRST AD_SLIM','GF'),
        ('thunder|electr|lightning|shock|tazer|volt','AD_ELEC','HX'),
        ('blind|flash|light |holy|bright|solar|sun','AD_BLND','NH'),
        ('ice |frost|snow|cold|freez|chill|winter|frozen','AD_COLD','ZB'),
        ('memory|brain|psych|dream|soul|mind|mana','AD_CONF AD_DRIN','UT'),
        ('shadow|dread|doom|midnight|dark','AD_DARK','TI'),
        ('blood|vamp|suck','AD_DRLI AD_DRCO','DY')):
        if re.search(kw,n) or any(t in fx for t in dmg.split()):return paint
    return {'ghost':'WB','lich':'EZ','wraith':'WH','mummy':'DH','vampire':'DY'}[f]

class Haunt:
    def __init__(self,m,j):
        self.m=m
        self.r=r=rng(m,j)
        self.attempt=j
        self.f=f=m['family']
        self.k=k=m['form']['shape']
        self.fl=fl=set(m['flags'])
        self.n=n=m['name'].lower() if 'M5_JONADAB' not in fl else ''
        self.a={t[0] for t in m['attacks']}
        self.fx={t[1] for t in m['attacks']}
        self.gear=' '.join(m['gear']).lower().replace('_',' ')
        self.e,self.e2=spirit_light(n,self.fx,f)
        b,d,h,_=colors(m)
        if b=='A':b,d,h='R','A','Q'
        if b=='R':h='P'
        if b=='N':d,h='P','Z'
        if b=='J':d,h='A','X'
        if b=='R':h='Q'
        if b=='D':d,h='Y','L'
        if b=='F':d,h='A','G'
        if b=='Q' and f=='mummy':h='N'
        if b=='Q':d,h='R','O'
        if b=='E':d,h='S','B'
        self.b,self.d,self.h=b,d,h
        self.c=c=Canvas()
        self.notes=[]
        self.float=f in ('ghost','wraith') and k!='wight' or f=='vampire' and ('M1_FLY' in fl and r.randrange(3)==0 or 'fog ' in n)
        self.nohead='M1_NOHEAD' in fl or 'headless' in n
        self.noeyes='M1_NOEYES' in fl
        self.hands=not fl.intersection(('M1_NOLIMBS','M1_NOHANDS'))
        self.limbs='M1_NOLIMBS' not in fl
        self.royal=bool(re.search(r'queen|\bking\b|lichking|phara|farao|lord|emperor|ruler|prince|royal|matriarch|lichperor',n) or fl.intersection(('M2_PRINCE','M2_LORD')))
        self.small=bool(re.search(r'\b(young|petty|tiny|mini|micro|small|baby|little)\b',n) or m['size']<2)
        self.large=not self.small and (m['size']>=3 or bool(re.search(r'\b(big|broad|mega|bodybuilder|great|giant|large|giga|huge)',n)))
        self.lean=r.choice([-2,-1,-1,0,1,2]) if m['speed']>9 else r.randint(-1,1)
        self.x=r.randint(6,9)
        self.hx=bound(self.x+self.lean,5,10)
        self.y=3 if self.small else r.choice((1,2,2,3))
        if self.royal:self.y=max(3,self.y)
        self.sy=self.y+5
        self.w=1 if self.small else 3 if self.large else r.choice((2,2,2,3))
        self.weapon=self.held() if self.hands else ''
        self.side=-1 if self.x>=8 else 1
        self.cape='M1_FLY' in fl or 'wing' in n or 'cape' in n
        self.pharaoh=bool(re.search(r'phara|farao|pyramid|osiris|nitocris',n))
    def held(self):
        n,f,g=self.n,self.f,self.gear
        for name,rx in (
            ('scythe','reap|reav|messenger of death|lich of death'),
            ('syringe','syringe|bloodtester'),
            ('lamp','torch|flashlight|lamp|lantern'),
            ('hammer','hammer|mallet'),
            ('pick','pick axe|tunnel|miner'),
            ('axe','executioner|axlich| axe'),
            ('spear','spear|trident|pitchfork|lance'),
            ('sword','sword|blade|khopesh|slash|knight|warrior|paladin|soldier'),
            ('knife','knife|dagger|qatar|razor|assassin'),
            ('gun','gun|blaster|bulletator|rifle|pistol|sniper|flintlock|pumpshot'),
            ('bow',r'\bbow\b|archer|hunter'),
            ('mace','ma[cs]e|morning star|flail|club'),
            ('shield','shield|guard'),
            ('book','book|teacher|lawyer|mage|priest|monastic'),
            ('lash','whip|lash|flagellating|shackle|fetter'),
            ('staff','caster|wand|staff|shaman|sorcer|wizard|caller'),
            ('goblet','thirst|drink|wine|vodka|rum '),
            ('lute','instrument|bard|pianist')):
            if re.search(rx,n+' '+g):return name
        if 'AT_LASH' in self.a:return 'lash'
        if f=='lich':return self.r.choice(('spell','staff','staff','book','spell','scepter'))
        if 'AT_WEAP' in self.a:
            return self.r.choice(('sword','axe','mace','spear','shield') if f!='vampire' else ('sword','knife','rapier','goblet'))
        if 'AT_MAGC' in self.a or 'AT_BEAM' in self.a:return 'spell'
        if f=='vampire' and self.royal:return 'goblet'
        if f=='wraith' and not self.r.randrange(3):return 'scythe'
        return ''
    def legs(self):
        c,x,b,d,h,r=self.c,self.x,self.b,self.d,self.h,self.r
        hip=self.sy+3
        if self.f=='mummy':
            # Far line of the bandage lies in shadow. Keep each boot distinct.
            b2=b
        else:
            b2='R'
        kick='AT_KICK' in self.a and r.randrange(3)>0
        stride=r.randrange(1,4)
        for o in (-1,1):
            xx=x+o
            X=bound(x+o*(stride+r.randrange(2)),2,13)
            Y=14-r.randrange(2)
            if kick and o==self.side:Y=hip;X=x+o*5
            knee=bound(X+(-1 if o<0 else 1)*r.randint(-1,1),2,13)
            c.path('A',xx,hip,knee,12,X,Y)
            c.path(b2,xx-1,hip,knee-1,12,X-1,Y)
            if self.f=='mummy':
                c.dot(knee-1,12,h)
                c.line(X-1,Y-1,X,Y-1,b)
            c.line(X-2,Y,X,Y,d if self.f=='mummy' else 'A')
            c.dot(X-2,Y,b if self.f=='mummy' else 'P')
    def tail(self):
        c,x,b,d,h,r=self.c,self.x,self.b,self.d,self.h,self.r
        y=self.sy+1
        side=r.choice((-1,1)) if self.lean==0 else (-1 if self.lean>0 else 1)
        curl=r.choice((0,1,2,3,4,5))
        w=self.w+r.randint(0,1)
        if self.f=='wraith':w+=1
        center=bound(x+side*r.randint(1,4),3,12)
        ext=bound(center+side*r.randrange(3,7))
        if curl>=3:
            # The long ribbons lift at different heights and do not share a hem.
            for i in range(-w,w+1):
                dest=bound(x+i+side*r.randrange(4))
                sidefold=bound(x+i+side*(1 if self.m['speed']<10 else 2))
                foot=r.choice((11,13,14)) if (i+w)%2==0 else r.choice((11,12))
                ink=h if i==-w or i==-1 and self.f=='wraith' else d if i==w or i==1 else b
                c.path(ink,x+i,y,sidefold,y+2,dest,foot)
            self.notes.append('ragged floating hem')
        else:
            for y0 in range(y,14):
                k=(y0-y)/(14-y)
                j=round(x+(center-x)*k)
                width=round(w*(1-k*k))
                c.line(j-width,y0,j+width,y0,b)
                c.dot(j-width,y0,h);c.dot(j+width,y0,d)
                if width>=2:c.dot(j+width-1,y0,d)
            yy=r.randint(8,13)
            if curl==0:c.path(d,center-side,13,center,14,ext,14,ext,yy)
            else:c.path(b,center-side,13,center,14,ext,13,ext,yy)
            c.path(h,center-side,13,center,13,ext-side,12)
            if curl==2:c.line(ext,yy,ext-side*2,yy,h)
            self.notes.append('tapered curling trail')
    def robe(self):
        c,x,b,d,h,r=self.c,self.x,self.b,self.d,self.h,self.r
        y=self.sy+2
        end=r.randrange(12,15)
        skew=bound(x-self.lean+r.randint(-2,2),4,11)
        w=self.w+r.randrange(2)
        for i in range(y,end+1):
            f=(i-y)/max(1,end-y)
            cx=round(x*(1-f)+skew*f)
            W=round(1+f*w)
            c.line(cx-W,i,cx+W,i,b)
            c.dot(cx-W,i,h)
            c.dot(cx+W,i,d)
            c.dot(cx,i,'A' if i<end else d)
            if W>=3:c.dot(cx+2,i,d)
        for o in (-1,1):
            u=bound(skew+(w+1)*o)
            c.line(u,end,bound(u+o*r.randint(-1,2)),14,h if o<0 else d)
        c.line(skew-1,end-1,skew-1,14,'O')
        self.notes.append('split vestment')
    def velvet(self):
        c,x,b,d,h,r=self.c,self.x,self.b,self.d,self.h,self.r
        y=self.sy
        open_cape=self.cape or self.royal or bool(r.randrange(2))
        for side in (-1,1):
            width=r.randint(5,8) if open_cape else r.randint(3,5)
            ext=bound(x+side*width)
            top=r.randrange(3,8) if open_cape else y
            base=r.randrange(10,15)
            col='Y' if b!='D' else 'S'
            for z in range(1,abs(ext-x)+1):
                i=x+side*z
                k=z/abs(ext-x)
                cur=round(y+(top-y)*k)+int(.5<k<.9)
                bottom=round(13+(base-13)*k)-(z%3 if open_cape else 0)
                if bottom>cur:
                    c.line(i,cur,i,bottom,d if z%3==0 else col)
                    c.dot(i,cur,h if side<0 else b);c.dot(i,bottom,b)
            c.line(x+side,y,ext,top,b)
            c.dot(ext,top,h)
        self.notes.append('outspread velvet cape' if open_cape else 'folded mantle')
    def body(self):
        c,x,b,d,h,r=self.c,self.x,self.b,self.d,self.h,self.r
        y=self.sy;w=self.w
        c.oval(x-w,y-1,w*2+1,5,b)
        for i in range(3):
            c.line(x-w+i//2,y+i,x+w-i//2,y+i,b)
            c.dot(x-w+i//2,y+i,h)
            c.dot(x+w-i//2,y+i,d)
        if self.f=='mummy':
            c.line(x-w,y+2,x+w,y,d);c.line(x-w,y+1,x+w,y-1,h)
            c.line(x-w+1,y+3,x+w-1,y+3,h)
            if self.pharaoh:
                c.path('X',x-2,y,x,y+2,x+2,y);c.dot(x,y+1,'B')
            self.notes.append('crossed linen wraps')
        elif self.f in ('lich','wraith','vampire'):
            trim='X' if self.royal or self.f=='lich' else 'O' if self.f=='vampire' else h
            c.path(trim,x-w,y-1,x,y+1,x+w,y-1)
            c.line(x,y+1,x,y+3,d)
            c.dot(x,y+1,'D' if self.f=='vampire' else self.e)
            if self.f=='vampire':
                c.box(x-1,y+2,2,2,'A')
                c.dot(x-1,y+2,'O');c.dot(x,y+3,'X')
            if self.k=='wight':c.line(x-2,y+2,x+2,y+2,'P')
        elif self.k=='soul':
            c.dot(x,y+2,self.e)
    def arm(self,side,hold):
        c,x,b,d,h,r=self.c,self.x,self.b,self.d,self.h,self.r
        y=self.sy;w=self.w
        shoulder=x+side*w
        reach=r.randrange(3,7) if not self.small else r.randrange(2,5)
        xx=bound(x+side*reach,2 if hold else 1,13 if hold else 14)
        if hold:xx=bound(x+side*r.randint(5,7),2,13)
        height=r.randint(6,10) if hold else r.choice((3,4,6,7,9,11,12))
        if self.f=='mummy' and not hold:height=r.randrange(4,10)
        if hold in ('gun','syringe','bow','spell','book','lute','goblet'):height=r.randint(7,10)
        # Arms meet a narrow wrist and are shaded underneath. Empty hands
        # are deliberately open. Wraith sleeves can drape from the elbow.
        elbow=bound(round((shoulder+xx)/2)+r.randint(-1,1))
        ey=bound((height+y)//2+r.choice((-1,0,1,2,3)),4,12)
        c.path(d,shoulder,y+1,elbow,ey+1,xx,height+1)
        c.path(b,shoulder,y,elbow,ey,xx,height)
        c.dot(shoulder,y,h)
        if self.f=='mummy':
            c.dot(elbow,ey,h);c.dot(xx-side,height,d)
        if self.f in ('wraith','lich') and not r.randrange(3):
            c.line(elbow,ey+1,elbow,ey+r.randint(2,3),d)
        if not self.hands:return
        glove='O' if self.f in ('lich','vampire') else h
        if hold:
            self.object(xx,height,side,hold)
            c.dot(xx,height,glove)
            if hold!='shield':self.notes.append(hold)
            else:self.notes.append('round shield')
        elif 'AT_TENT' in self.a or 'AT_LASH' in self.a:
            c.path(h,xx,height,bound(xx+side),bound(height-2),bound(xx-side),bound(height-3))
        else:
            c.line(xx,height,xx,height-1,glove)
            if 'AT_CLAW' in self.a or 'AT_TUCH' in self.a or 'claw' in self.n:
                c.dot(bound(xx+side),height-1,glove)
                c.dot(bound(xx+side),height+1,glove)
    def object(self,x,y,o,k):
        c,r,e,a,b=self.c,self.r,self.e,self.e2,self.h
        tip=bound(x+o*r.choice((-1,0,1)))
        lo=r.randrange(12,15);hi=r.randint(2,4)
        if k in ('scepter','spear','staff','scythe','hammer','mace','pick','axe'):
            c.line(bound(x+o*r.randint(-1,1)),lo,tip,hi,'K')
            c.line(x,y,tip,hi,'X' if self.royal else 'O')
            if k=='scythe':
                c.path('P',tip,hi,tip-o*3,hi-1,tip-o*5,hi)
                c.line(tip,hi,tip-2*o,hi,'N')
            elif k=='spear':
                c.stamp(tip-1,hi-2,'.N./NPQ/.P.')
            elif k=='pick':
                c.path('P',bound(tip+2*o),hi+1,tip,hi,tip-3*o,hi+2)
                c.line(tip,hi,tip-o,hi,'Z')
            elif k=='hammer':c.stamp(tip-1,hi-1,'ZZZ/PPP/RRR')
            elif k=='axe':
                c.line(tip,hi,tip-o,hi,'Z')
                c.line(tip+o,hi-1,tip+o,hi+1,'O')
                c.dot(tip,hi-1,'P')
            elif k=='mace':c.stamp(tip-1,hi-1,'.P./POP/.R.')
            elif k=='scepter':c.stamp(tip-1,hi-1,'X.X/.X./.X.', 'X')
            else:c.stamp(bound(tip,2,13)-1,hi-1,'.X./XZY/.Y.',e+a+'N')
        elif k=='spell':
            glyph=r.choice(('.X./XYX/.X.','..X/.XY/X../.Y.','X.X/.Y./.X.', '.X./XY./.YX/.X.','..X/.X./XXY'))
            c.stamp(x-1,y-4,glyph,e+a)
        elif k=='knife' or k=='sword' or k=='rapier':
            c.line(x-1,y-1,x+1,y-1,'X')
            z=y-3 if k=='knife' else hi
            c.line(x,y-2,tip,z,'Z')
            if k=='sword':c.line(x-o,y-2,tip-o,z+1,'P')
        elif k=='gun':
            c.line(x,y,x,y-2,'J')
            c.line(x-o,y-2,bound(x+o*3),y-2,'Q');c.dot(x,y-1,'R')
        elif k=='syringe':
            c.line(x,y-1,tip,hi,'N');c.line(x,y-2,x,y-3,'D')
            c.line(x-1,y-1,x+1,y-1,'P')
        elif k=='bow':
            c.path('K',x-o,y-4,x+o,y-1,x+o,y+1,x-o,y+3)
            c.line(x-o,y-4,x-o,y+3,'Q')
            c.line(x-o,y,x+2*o,y,'O')
        elif k=='book':
            c.stamp(x-1,y-3,'Z.X/OOO/OXO/OXO/JJJ','YJZ')
        elif k=='goblet':
            c.stamp(x-1,y-4,'HDH/XYX/.X./.X.','X')
        elif k=='shield':
            c.oval(x-2,y-2,5,6,self.d,'P')
            c.line(x,y-1,x,y+2,'X')
            c.line(x-1,y,x+1,y,'X')
        elif k=='lash':
            c.path(self.h,x,y,x+o,y-3,x,y-5,x-o*2,y-4)
        elif k=='lute':
            c.oval(x-1,y,3,4,'K','X');c.dot(x,y+1,'A')
            c.line(x,y,tip,hi,'O')
        elif k=='lamp':
            c.line(x,y,tip,hi,'K')
            c.stamp(tip-1,hi-2,'.D./DCC/CHC')
    def face(self):
        c,x,y,b,d,h,n,k,r=self.c,self.hx,self.y,self.b,self.d,self.h,self.n,self.k,self.r
        if self.nohead:
            if self.f=='mummy':c.stamp(x-2,y+3,'Z...X/XAAAQ/.ZYX.',b+d+h)
            else:
                c.path(b,x-2,y+4,x-1,y+1,x+1,y+3,x+2,y)
                c.path(h,x-2,y+5,x,y+3,x+2,y+4)
            self.notes.append('empty collar');return
        f=self.f
        if f=='wraith' and k=='wight':f='lich'
        if f=='ghost' and ('shade' in n or k=='shadow'):f='wraith'
        if f=='vampire' and 'ghost' in n:f='ghost'
        if self.pharaoh:
            c.stamp(x-3,y-1,'.XHHHHX./XEHXXHEX/X......X/XX....XX/XE....EX/XH....HX/EX....XE','X')
            self.notes.append('striped royal headcloth')
        if k=='ettin' or 'felltwin' in n:
            x=bound(x,5,10);y=max(2,y)
            c.stamp(x-5,y-1,'.ZZX./ZXXXY/AXAXA/.ZXX./.ZYX.',b+d+h)
            x+=2
            self.notes.append('twin visages')
        if 'hydra' in n:
            x=8
            for o in (-1,1):
                c.line(x+o,y+6,x+o*5,y+3,b)
                c.stamp(x+o*5-1,y,'OOO/AOA/OAO')
            self.notes.append('flanking skulls')
        shape=r.choice(FACES[f])
        glow='D' if 'red-eyed' in n else self.e
        if glow in 'ESVYR':glow='W' if glow=='E' else 'H'
        w=max(map(len,shape.split('/')))
        start=x-w//2
        if f=='lich':glow={'Z':'B','W':'E','H':'D','N':'I','R':'D'}.get(glow,glow)
        if self.noeyes:
            shape=shape.replace('*','A')
            if f=='vampire':shape=shape.replace('D','R')
            if f=='ghost':shape='.ZXXX./ZZXXXY/ZXXXXY/ZXXXXY/.XAAXY/.XXXY.'
        # Light sources on the face occupy the socket, leaving the brow dark.
        if f=='mummy' and not self.noeyes and b in 'JARD':glow='H'
        if f=='mummy' and b in 'ENZ':glow='D'
        if f=='ghost' and b in 'JERS':shape=shape.replace('A','N')
        if f=='vampire' and not self.royal:
            if 'nosferatu' in n or 'old' in n or 'aged' in n:shape='.OOOQ./OONOOQ/AROORA/ODQODQ/.YYYQ./.NONQ.'
            elif 'lord' in n or 'elder' in n or 'master' in n:shape='.OAAO./ROAARO/AOOOAR/ODQDOQ/.YYYQ./.NONQ.'
            elif 'orc' in n or 'ogre' in n or 'troll' in n:shape='.PQQP./QQXXQY/AXXXXA/HDYHDX/AXYYXY/NZ..ZN'
            elif 'sauger' in n or 'slurper' in n:shape='.ARAQ./RQOAAR/ODOODQ/.OAYO./.NONQ./..YQ../..Y...'
        c.stamp(start,y,shape.replace('*',glow),b+d+h)
        if f=='lich' and not self.noeyes:
            c.line(x-1,y+4,x,y+4,'A')
            c.dot(x,y+5,'O')
        if f=='mummy':
            c.line(x-2,y+1,x,y,'O' if b!='N' else 'P')
            c.dot(x-1,y+4,h)

        if f=='ghost':
            if re.search('moan|cry|weeping|horrible|wail|scream|shriek|sob|banshee|mourner|dread|howl',n) or self.m['sound'] in ('MS_WAIL','MS_SHRIEK'):
                c.box(x-1,y+3,2,3,'A')
                c.line(x+1,y+3,x+1,y+4,'B' if 'weep' in n or 'cry' in n else d)
                self.notes.append('open wailing mouth')
            elif re.search('funny|sweet|friend|happy|giggle|cackling',n):
                c.line(x-2,y+3,x+1,y+3,b)
                c.path('A',x-2,y+3,x-1,y+4,x,y+4,x+1,y+3)
                self.notes.append('crooked smile')
            elif self.k=='soul':
                c.path(h,x-1,y+1,x,y-1,x+2,y-1)
        if f=='vampire' or k=='elf' or re.search(r'elf|elven|orc|ogre|drow|troll|goblin|imp mummy|bat mummy|banshee',n):
            for o in (-1,1):
                c.line(x+(2 if o>0 else -3),y+3,x+(3 if o>0 else -4),y+2,'O' if f=='vampire' else b)
            if f=='vampire':self.notes.append('pale fangs')
        if f=='vampire' and ('lady' in n or 'queen' in n or 'vampiress' in n or 'fem' in n):
            c.path('A',x+2,y+1,x+3,y+4,x+3,y+6)
            c.dot(x+3,y+4,'X')
        if re.search('flay|tentacl|illithid|villithid|alhoon',n) or 'AT_TENT' in self.a and f=='lich':
            for i in (-2,0,2):
                c.path(b,x+i,y+4,x+i,y+6,x+i-1,y+7)
                c.dot(x+i,y+5,h)
            self.notes.append('jaw tendrils')
        if re.search('dwarf|beard',n):
            c.stamp(x-2,y+4,'OOQO/OQOQ/.OO./.Q..')
        if self.royal and not self.pharaoh:
            c.stamp(x-3,y-2,'H.X..H/XXXXXX/.XEXX.','X')
            self.notes.append('gold crown')
        elif 'gnome' in n:
            c.stamp(x-2,y-1,'..X../.XXY./ZXXXY',b+d+h)
        elif re.search('hel[m]|soldier|warrior|full-plated|knight|guard|draugr|barrow',n) or 'helm' in self.gear:
            c.stamp(x-3,y-1,'..ZX../.ZXXXY/QPPPPR',b+d+h)
            c.dot(x,y+2,'P')
            self.notes.append('iron brow')
        elif re.search('devil|demon|horn|sat[a]n|imp mummy',n) or 'AT_BUTT' in self.a:
            for o in (-1,1):
                c.path('X',x+o*2,y+1,x+o*3,y,x+o*3,bound(y-2))
                c.dot(x+o*3,bound(y-2),'O')
            self.notes.append('swept horns')
        elif re.search('priest|monastic|preacher|cleric|baptist',n):
            c.stamp(x-2,y-1,'..O./.OXO/OOXOO','X')
        elif f=='lich' and (self.m['level']>14 or 'master' in n):
            c.line(x-2,y,x+1,y,'X');c.dot(x-1,y,self.e)
        elif f=='ghost' and k=='soul' and not self.noeyes and y>=2:
            c.line(x-2,y-1,x+1,y-1,'H')
    def ribbon(self):
        c,b,d,h,r,x,y=self.c,self.b,self.d,self.h,self.r,self.x,self.sy
        o= -self.side
        tip=bound(x+o*r.randrange(4,8))
        top=r.randint(2,11)
        if r.randrange(2):
            c.path(b,x,y+1,tip,y-1,tip,top,bound(tip-o*2),bound(top-1))
            c.line(x,y,tip,y-2,h)
        else:
            c.path(h,x,y+1,tip-o,y+2,tip,bound(y+5))
            c.line(x,y+2,tip-o,y+3,d)
        self.notes.append('loose winding strip')
    def vehicle(self):
        c,b,d,h,r,n=self.c,self.b,self.d,self.h,self.r,self.n
        y=r.randrange(4,7)
        wheel=r.choice((3,4))
        for x in (wheel,15-wheel):
            c.oval(x-2,9,5,5,'R','A')
            c.stamp(x-1,10,'.Q./QOQ/.Q.')
        if 'bike' in n or 'motorcycle' in n:
            c.path(b,wheel,11,5,7,8,11,11,6,15-wheel,11)
            c.line(8,11,15-wheel,11,h)
            c.line(6,7,10,7,'Q')
            if 'shark' in n:
                c.stamp(2,2,'....P.......P/...ZPP....PP/.ZPPPPPPPPPP/PNAPPPPPPPPP/AAOAOOOQ..PP/..OOO......P')
                return 'A shark rides over the two spoked wheels.'
            c.stamp(6,2,'.XXX./ZXANY/.XXY./.XY../.XXX.',b+d+h)
            return 'A pale rider straddles an open motorcycle frame.'
        if 'train' in n:
            back=r.randint(8,10);chimney=r.randrange(2,6)
            c.box(1,8,14,3,b)
            c.box(1,6,9,4,b);c.line(1,6,9,6,h)
            c.box(back,y-2,14-back,10-y,b)
            c.line(back-1,y-2,14,y-2,h)
            c.box(back+1,y-1,13-back,3,'A')
            c.line(back+1,y-1,back+1,y,'Z')
            c.box(chimney,2,2,4,d)
            c.line(chimney-1,2,chimney+2,2,h)
            c.dot(1,8,'H')
            return 'A spectral locomotive with a high smokestack and a lit cab.'
        # Coachwork also changes the outline: distinguish rear fins, tall
        # roll bars, floating wheels, open cabs and the raised taxi sign.
        front=r.randint(3,7);back=r.randint(9,13);deck=r.randint(7,9)
        if 'truck' in n or 'unnimok' in n:
            front=r.randint(2,3);back=r.randint(6,8);deck=7
            c.box(back+1,5,13-back,4,d)
            c.line(back+1,5,14,5,h)
            c.line(13,3,13,5,'P')
        if 'aniston' in n or 'stinger' in n:
            front=6;back=10;y=r.randint(4,6)
            c.path(d,13,deck,14,deck-3,11,deck-3)
            c.line(11,deck-3,14,deck-3,h)
        y=min(y,deck-2)
        for z in range(y,deck+1):
            c.line(max(1,front-(z-y)),z,min(14,back+1),z,b)
        c.line(front,y,back,y,h)
        c.box(front+1,y+1,back-front-1,deck-y-1,'P')
        c.dot(front+1,y+1,'N')
        c.box(1,deck,14,11-deck,b)
        c.line(1,10,14,10,d);c.line(1,deck,14,deck,h)
        c.dot(1,deck+1,'H');c.dot(14,deck+1,'D')
        if 'cop' in n or 'medicar' in n:
            c.line(6,y-1,7,y-1,'D');c.line(8,y-1,9,y-1,'B')
        if 'taxi' in n:
            c.box(6,y-2,4,2,'H');c.dot(6,y-1,'A')
            for k in range(2,13,2):c.dot(k,9,'A')
        if 'ghost' in n:
            c.stamp(8,y-3,'.ZZ./ZAAZ/ZXXZ/.XY.',b+d+h)
        if r.randrange(3) or 'light auto' in n:
            jet=r.randint(2,6)
            c.path(h,12,deck,14,jet,r.randint(11,14),jet-1)
        if r.randrange(2):
            c.path('O' if 'ghost' in n else d,2,deck,r.randrange(1,4),deck-3,1,deck-4)
        if r.randrange(3)==0:
            c.line(4,13,2,14,h);c.line(11,13,9,14,h)
        return 'A spectral carriage with an angular roof and two thick tires.'
    def machine(self):
        c,b,d,h,r,n=self.c,self.b,self.d,self.h,self.r,self.n
        x=r.randint(6,9);y=r.randrange(5,9)
        width=r.randrange(3,6)
        for o in (-1,1):
            c.path('P',x+o,y+1,x+o*r.randint(2,4),11,x+o*r.randrange(2,6),14)
            c.path(b,x+o*2,y,bound(x+o*width),y+2,bound(x+o*7),r.randrange(3,10))
        c.oval(x-width,y-3,width*2+1,7,b,d);c.line(x-2,y-2,x+1,y-2,h)
        eyes=2 if 'duo' in n else 3 if 'tri' in n else 1
        for i in range(eyes):
            j=x+(i*2)-(eyes-1)
            c.box(j-1,y-1,2,3,'A');c.dot(j-1,y,'H')
        if 'AT_MAGC' in self.a or self.m['level']>12:
            c.path('X',x,y-3,x+1,y-5,x+2,y-5)
        return 'Articulated tomb mechanism with a riveted shell.'
    def floating_skull(self):
        c,b,d,h,r,n=self.c,self.b,self.d,self.h,self.r,self.n
        x=r.randrange(6,10);y=r.randrange(3,6)
        for o in (-1,1):
            X=bound(x+o*r.randint(4,7));Y=r.randint(1,5)
            c.path(b,x+o*2,y+3,X,y+1,X,Y)
            c.path(h,x+o*2,y+3,X-o,y+4,X,y+2)
            if 'flying' in n:c.line(X,Y,bound(X-o*2),bound(Y-2),'P')
        if 'fickle' in n:c.line(x-2,y-1,x+2,y-1,'X')
        c.stamp(x-4,y,'..ZZZZ../.ZOOOQX./OOOQOOOQ/OAAAQAAA/OA*AQAA*/.OOAAOO./.YOQQOY./..OAOA..'.replace('*',self.e),b+d+h)
        c.path(b,x,y+7,x+r.randrange(-3,4),14)
        return 'A free-floating death mask wreathed in spectral fire.'
    def weird(self):
        c,b,d,h,r,n,k=self.c,self.b,self.d,self.h,self.r,self.n,self.k
        if not n:return
        if k=='vehicle' or 'train' in n or 'truck ghost' in n or self.m['sound']=='MS_CAR':return self.vehicle()
        if k in ('modron','monodrone','automaton') or re.match('delta-',n) or 'machinery' in n:return self.machine()
        if 'shrunken head' in n:
            x=r.randint(6,9);y=r.randint(3,6)
            c.path('K',x,y,x+2,y-2,x+5,y-2)
            c.oval(x-3,y,7,7,b,d)
            c.line(x-2,y+1,x,y,h)
            c.dot(x-1,y+2,'A');c.dot(x+1,y+2,'A')
            c.line(x-1,y+4,x+1,y+4,'A')
            for t in range(-2,3,2):c.line(x+t,y+6,x+t+r.randint(-1,1),14,h)
            return 'A suspended mask tied shut with strips of linen.'
        if 'demilich' in n or 'demi lich' in n or 'semilich' in n:return self.floating_skull()
        if 'boot' in n and 'bootcamp' not in n:
            y=r.randrange(1,4);w=r.randrange(4,7)
            c.box(8,y,w,14-y,b)
            c.line(8,y,8,12,h)
            for yy in range(y+1,10,2):c.line(8,yy,10,yy,'Q')
            c.oval(1,10,12,4,b)
            c.line(1,13,13,13,d)
            if 'plateau' in n:c.line(1,14,13,14,'A')
            return 'Laced boot with a turned toe and thick sole.'
        if n in ('an i','ghost cube','lock ghost','bluescreen','non-fatal bluescreen','memory leak','segfault','rastered glitch','connection issues','64-bit lich'):
            if n=='an i':
                c.line(4,2,11,2,h);c.box(6,3,4,10,b);c.line(4,13,11,13,d)
                return 'A spectral capital I with flat serifs.'
            x=r.randrange(2,5);y=r.randrange(3,7)
            if 'cube' in n:
                c.stamp(2,1,'....XXXXXXXX/...XZZZZZZXY/..XZXXXXXXYY/.XZXX...X.XY/XXXXXXXX..XY/XZZXXXXY..XY/XZXXAAXY..XY/XXAXAXXY.XY./XXAAAXXYXY../XXXXXXXYX.../YYYYYYYY....',b+d+h)
                c.path(d,3,11,2,14,6,13,8,14,9,10)
                return 'A translucent cube with a three-quarter profile.'
            if 'lock' in n:
                c.oval(4,2,8,9,None,h);c.box(2,7,12,7,b)
                c.oval(7,8,3,3,'A');c.line(8,10,8,12,'A')
                return 'A floating padlock with an open keyhole.'
            c.box(x,y,16-2*x,12-y,b);c.box(x+1,y+1,14-2*x,10-y,'E' if 'blue' in n else 'A')
            c.line(x+2,y+2,12-x,y+2,h);c.dot(11-x,y+3,'N')
            c.line(8,12,8,13,d);c.line(4,14,11,14,b)
            return 'A spectral computer terminal with a broken display.'
        if 'potato' in n or k=='blob' or 'mochi' in n or 'pudding' in n:
            x=r.randrange(5,11);y=r.randrange(4,8)
            c.oval(x-4,y,9,r.randint(5,8),b,d);c.oval(x-3,y-1,6,4,b)
            c.line(x-2,y,x+1,y-1,h)
            c.line(x-2,y+2,x-2,y+3,'A');c.line(x+1,y+2,x+1,y+3,'A')
            if 'potato' in n:
                for t in (-1,1):
                    top=r.randint(1,3)
                    u=bound(x+t*r.randrange(1,6))
                    c.path('F',x,y,x+t*2,top+1,u,top)
                    c.line(u,top,u-t,top,'G')
                if self.f=='mummy':c.line(x-3,y+6,x+3,y+4,'O')
                if 'dissolved' in n:c.line(3,14,13,14,b)
                return 'A sprouting tuber with a sunken stare and crooked shoots.'
            c.line(x-3,y+5,x+3,y+5,h)
            for t in (-1,1):
                c.path(d,x+t*3,y+4,bound(x+t*6),y+5,bound(x+t*6),r.randint(4,13))
            return 'Lopsided haunted lump with a sunken stare.'
        if 'lobster' in n:
            c.oval(5,6,6,8,b,d)
            if n=='nonsense lobster':c.stamp(6,1,'H.H.H/.XXX./..X..','X')
            for o in (-1,1):
                c.path(d,8,7,8+o*6,8,8+o*5,4)
                c.oval(6+o*5,r.randrange(1,4),4,4,b)
                c.dot(8+o*5,3,'A')
                for y in (8,10,12):c.line(8+o*2,y,8+o*r.randint(4,6),y+1,h)
            c.dot(6,6,'N');c.dot(9,6,'N')
            return 'A pair of grasping claws ahead of a segmented shell.'
        if n=='roflcopter mummy':
            c.line(1,2,14,2,'Q');c.line(7,2,7,6,'A')
            c.oval(1,5,10,7,b,d);c.box(2,6,4,3,'Z');c.line(9,9,14,7,'P')
            c.line(14,5,14,9,h);c.line(3,12,10,12,'A')
            return 'An embalmed helicopter with an exposed rotor.'
        if k in ('ant','rat','bat','newt','lizard','spider','chicken','hound','cat','monkey','quadruped','horse','wolf','bear','raptor','worm','snake','centaur','dragon','drake','kappa') or n in ('scarab mummy','cockatrice mummy','mosquit swarm','xorn mummy'):
            return self.creature()
    def creature(self):
        c,b,d,h,r,n,k=self.c,self.b,self.d,self.h,self.r,self.n,self.k
        if n=='combinatorial explosion':
            c.stamp(1,1,'...Z......Z../...XZ....ZX../...XXZ...XX../Z..XXXZZXXX.Z/.ZXZXAAAAAXZX/..XXXAZAAAXX./..XXXAAAAAX../.ZXXXYZZYYXX./Z..XYYXXYYXXX/...XY..XYY..X/..XY...XY...Z/..X.....Y....',b+d+h)
            return 'A many-pointed blast with a dark, hollow core.'
        if k in ('ant','spider') or n in ('scarab mummy','mosquit swarm','xorn mummy'):
            y=r.randint(5,7)
            for o in (-1,1):
                for t in range(3 if k=='ant' else 4):
                    z=y+t
                    tip=bound(8+o*r.randint(4,7))
                    c.path(b,8,z,tip-o,z+(t-1)*2,tip,z+(t-1)*2+1)
            c.oval(5,y-2,7,8,b,d)
            c.line(6,y+1,10,y+1,'O');c.line(6,y+3,10,y+3,h)
            c.oval(6,y-3,5,4,b)
            c.dot(7,y-2,'A');c.dot(9,y-2,'A')
            return 'Articulated legs with bright joints around a banded shell.'
        if k in ('worm','snake'):
            y=r.randint(2,6);x=r.randint(4,10)
            c.oval(2,10,12,5,b,d);c.line(5,12,10,12,h)
            for i in range(3):c.path((d,b,h)[i],x+i,y,x+i+1,y+3,7+i,10)
            c.oval(x-2,y-1,5,4,b);c.dot(x-1,y,'A')
            c.line(x-1,y+2,x+1,y+2,h)
            if self.f=='mummy':
                c.line(x+1,y+3,x+3,y+3,'O')
                c.line(7,10,8,13,'O')
            return 'Wrapped coils with a rearing neck.'
        if k in ('bat','raptor','chicken') or 'cockatrice' in n:
            for o in (-1,1):
                tip=bound(8+o*r.randint(5,7))
                y=r.randint(2,7)
                for i in range(4):
                    c.line(8,6+i,tip,y+i,h if i==0 else b)
                c.line(tip,y,tip-o,10,d)
                c.line(tip-o*2,y+3,tip-o*2,11,b)
            c.oval(5,4,6,9,b,d)
            c.line(6,8,9,8,'O')
            if k=='bat':
                if self.f=='vampire':c.line(5,9,10,8,'D')
                c.stamp(5,2,'X....X/XX..XX/XXXXXX/XAXXAX/.H..H.',b+d+h)
                return 'A bat with raised ears and scalloped wing membranes.'
            c.stamp(5,3,'.XXXX./HCAAXY/.KXXX.',b+d+h)
            c.path('X',5,3,7,1,9,3)
            return 'Hooked beak with spread pinions.'
        y=r.randint(7,9)
        c.oval(4,y-1,9,5,b,d)
        for i in range(5,12,3):c.line(i,y-1,i+1,y+3,h)
        for i in (5,7,10,12):
            c.line(i,y+3,bound(i+r.randrange(-2,2)),r.randrange(12,15),d if i%2 else b)
        if k in ('horse','centaur'):
            c.line(5,y,4,3,b);c.line(6,y,5,3,h)
            c.stamp(1,1,'...XX/..XXY/.XAXY/XXYY./AY...',b+d+h)
            c.path(b,12,y,14,y+2,14,13)
            if k=='centaur':c.stamp(6,1,'.ZZ./XAXY/.XX./XXXX/.YX.',b+d+h)
        else:
            if k in ('cat','wolf','hound'):
                c.stamp(1,y-5,'X....X/ZX..ZX/XXXZXY/XAXXAY/XZAAZY/.ZXXY.',b+d+h)
            elif k in ('newt','lizard','dragon','drake'):
                c.stamp(1,y-3,'..XXX./.XAXXY/XXXXXY/AYYYY.',b+d+h)
            else:
                c.stamp(1,y-4,'.X..X./.XXXXY/.XAXXY/AXXZXY/.YYXY.',b+d+h)
            if k=='monkey':
                c.oval(2,y-4,5,4,'L');c.dot(3,y-3,'A');c.dot(5,y-3,'A')
                c.line(2,y+2,6,y+1,b)
            if k=='rat':
                c.dot(4,y-4,'L');c.line(1,y,3,y-1,'O')
                c.dot(1,y-1,'U')
            if k=='bear':
                c.oval(6,y-3,7,6,b)
                c.oval(3,y-4,5,5,b)
                c.dot(4,y-2,'A')
                c.line(1,y,4,y,'Q')
            if k in ('dragon','drake'):
                c.stamp(6,y-6,'....XX/..XXXY/.XXYYY/XXYY.X/XY.X..',b+d+h)
                c.dot(3,y-3,'X')
            if k in ('rat','monkey','cat'):
                c.path(h,12,y,14,y-2,14,3,r.randint(10,13),2)
            if k in ('hound','wolf','dragon','drake','lizard','newt'):
                c.path(b,11,y,14,y-3,14,r.randint(2,5))
                c.line(11,y+1,13,y-1,h)
        if self.f=='mummy':
            c.path('O' if b!='N' else 'P',6,y+2,8,y,10,y+2)
            c.dot(6,y+1,'Q')
        elif self.f=='vampire':
            c.dot(2,y-2,'D');c.dot(2,y,'N')
        elif self.f=='lich':
            c.path('X',1,y-5,2,y-4,4,y-5)
        return 'Banded animal with a low body and staggered feet.'
    def draw(self):
        c,r,x,y,f,k=self.c,self.r,self.x,self.sy,self.f,self.k
        if self.n in PORTRAITS and self.attempt<4:
            text,rows=PORTRAITS[self.n]
            c.stamp(1,1,rows)
            c.outline()
            return c.tile(),text
        special=self.weird()
        if special:
            c.outline()
            return c.tile(),special
        if f=='vampire':self.velvet()
        if f=='mummy' and self.limbs and (self.n in ('mummy','unraveler') or r.randrange(3)):self.ribbon()
        if self.float or 'M1_SLITHY' in self.fl or not self.limbs:self.tail()
        elif f=='lich':self.robe()
        else:self.legs()
        if self.limbs:
            self.arm(-self.side,'')
            self.arm(self.side,self.weapon)
        self.body()
        self.face()
        c.outline()
        if not self.notes:self.notes.append('staggered stance')
        desc=', '.join(self.notes)
        return c.tile(),desc[:1].upper()+desc[1:]+'.'

# Signature compositions. Hand-place the tightest details at actual size.
# Keep the normal pose engine available if a future atlas has a conflict.
PORTRAITS={
'vampire king':('A broad ermine mantle with a blood-red jewel and chalice.',(
'......H.......',
'...H.XHX.H....',
'...XXXXXXX....',
'...RRAAARR....',
'..OADOOADO..XX',
'I..OYYYYO..XDX',
'TI..NONN..T.X.',
'STIOOXXOOTI.X.',
'ASTIOADOITI.O.',
'.SAITAAITSIOX.',
'..STAXXXAIS...',
'..ITAR.ARIT...',
'.TS.AR.ARAIT..',
'II.AAA.AAA.II.')),
'vampire queen':('A narrow coronet, long locks and a sweep of pleated velvet.',(
'....H.H.H.....',
'....XXDXX.....',
'...RARARAR....',
'...RAOOOAR....',
'...AODODOR...I',
'..TAAYYYAAT.IT',
'.ITARNONRAITT.',
'ITI.TOXOT..S..',
'CO..TIYITOC...',
'....TISAIT....',
'...TITASTIT...',
'..TITSIAS.TIT.',
'.IITSIASI.TIII',
'TISSS.AA..III.')),
'death knight':('A notched iron helm and two drawn swords.',(
'.....VWWW.....',
'....WPQQVW....',
'.N..PEEERP..N.',
'.ZP.WAHAHA.PZ.',
'.NP.VPAAPV.PN.',
'.NP..RAAR..PN.',
'.NP.WWWWWV.PN.',
'HXHXWNPNVW.HXH',
'.QP.RWPWVR.PQ.',
'..P.VQQQQV.P..',
'....VVAVVV....',
'...WWR..RWV...',
'...QP...RQP...',
'..RRR...RRRR..')),
'reaper':('An empty cowl behind the high stroke of a crescent scythe.',(
'........PNNNZ.',
'..OQQ..NZA..PP',
'.OQRRQ.P....J.',
'QRAAARQ.....J.',
'QRDADRR....J..',
'.QAAAR.....J..',
'..QARR....J...',
'.POQRRQ..J....',
'QQOAQQRROO....',
'O.QARAQRO.....',
'..QRRAAJ......',
'..QRRQJ.......',
'.QR.RJ.R......',
'Q..RJ...R.....')),
'pharaoh':('Striped nemes, a cobra crest, gold collar and shoulder-high crook.',(
'......H.......',
'..XXXXXHXX..XX',
'.XEIEXIEIEX.XH',
'.XIOOOOQIIX..X',
'.XEOAAAOEEX..X',
'.XIOHAAOIIX..X',
'.XEOIIOOEE...X',
'.XI.HHHH.IX..X',
'..IIXHHXIIIIOX',
'.OI.IXXII....X',
'..I.OIIIS....X',
'....IIOOI....X',
'...OI.II.....X',
'..OII.OII....X')),
'ice lich':('A spreading ice crystal hangs above the cold hand.',(
'......OONN....',
'.....ONOOOQ...',
'.....OAAOAA...',
'.....OBAOBA..Z',
'..N...OAOO..ZB',
'Z.B.Z..OAO..BV',
'.BWB..ZVWV.V.B',
'Z.B.ZWOZWWV..V',
'..OONVVBVV...V',
'.....WVEVV...B',
'....WVABEVV..V',
'....WVAE.VVV.V',
'...WVA.B..VV..',
'..WV..AB...V..')),
'fire lich':('Flame crawls up the robe and gathers above a bone hand.',(
'....ONNQ......',
'...ONOOOQ...C.',
'...OAAOAA...DC',
'...OHAOHA..DCY',
'....OAOQ..DCHD',
'..D..OAO...HY.',
'..CDXXXDD..O..',
'D.DDYOYDDDOO..',
'CHD.DARY......',
'.D..DYRYD.....',
'....DYRYDC..DC',
'...DCARYYDHDD.',
'..DHY.AOY.DC..',
'.DDY..O..Y....')),
'banshee':('Trailing hair, spread arms and a long, open wail.',(
'......WWGF....',
'....GGONNQF...',
'...GFOOAOAQ...',
'..GF.OAAAAQF..',
'..F..FOAAQ.FG.',
'O..GFFOAAQ..GG',
'.O.FFNOAAQFF.O',
'..GG.WWOQG..GO',
'.....WGFFGGG..',
'.....FGFF.....',
'....GGF.G.....',
'..GGF..G......',
'.GF..GF.......',
'G..GG.........')),
'lichking':('A crown of gold and lapis over a blue mantle with a skull-topped staff.',(
'..H...H...H...',
'..XXHXEXHXX...',
'...XXXXXXX..O.',
'...QONNOQ..OAO',
'...OAOOAO..OQO',
'...ODQODQ...X.',
'.BZ.OAAO..B.X.',
'.EBZ.OAO.BE.X.',
'..ZEXXXBXBE.O.',
'.OZEBXDBEBOOX.',
'.A.BZXAEB...X.',
'..ZBAO.EBB..X.',
'..BE.A..EBB.X.',
'.EE.AO....B.X.')),
'unraveler':('Long strips peel from a claw and coil around one ankle.',(
'....LDDD......',
'...LDDDYD....D',
'.DDLHAHAD...YD',
'.D.LDDDY...D.D',
'..D.DLLD..D..D',
'D.DDLDDLDD..D.',
'D..DLYYY...D..',
'..D.DLLD..D...',
'.D.LDYYD...DDD',
'D..DDLDDD....D',
'D..DY..DL...D.',
'.D.LD..DDDDD..',
'..DY...DD.....',
'.LD....YDD....')),
}

def draw(m,attempt=0):
    return Haunt(m,attempt).draw()
