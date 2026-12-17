"""Fallen mythic forms and dungeon lurkers in the phase 6.3 queue.
Direct raster art on a 16-pixel grid. The silhouette is jointed at shoulders,
hips and wing roots. Shading is from above left. Palette M is empty space.
"""
from .paws import Canvas, colors, rng, ANSI

# Highlights in the terminal faces of the computer daemons. The names in
# this group refer to their different jobs, even across rank changes.
SCREENS={
    'unixmail':'XXXXX/X...X/.X.X./..X..',
    'ping': '...X./.X..X/..X.X/.X..X/...X.',
    'signal':'....X/..X.X/X.X.X/X.X.X',
    'yith':'..X../X..X./X.X.X/.X..X/..X..',
    'oblivion':'.XXX./X...X/X...X/.XXX.',
    'BSOD':'.XXX./....X/XXXXX/...X.',
    'nntp':'XXXXX/X.XXX/X.X.X/.XXXX',
    'ftp':'..X../..X../X.X.X/.XXX./..X..',
    'bind':'XX.../X.XX./..X.X/...XX',
    'fetch':'..X../.XXX./X.X.X/..X../..X..',
    'del':'X...X/.X.X./..X../.X.X./X...X',
    'formatting':'XXXX./X..XX/X..XX/XXXXX/X...X',
    'diskwipe':'.XXX./X..XX/X.X.X/XX..X/.XXX.',
    'bricking':'XX.XX/...../.XXX./...../XX.XX',
    'crypto':'.XXX./.X.X./XXXXX/XX.XX/XXXXX',
    'cron':'.XXX./X.X.X/X.XXX/X...X/.XXX.',
    'puig': 'XXXX./X...X/XXXX./X..../X....',
    'yendorian': 'X...X/X...X/.X.X./..X../..X..',
}
SPECTRA=(
    ('AD_FIRE AD_LAVA AD_BURN','DC','H'),
    ('AD_COLD AD_FRZE AD_ICE','BZ','W'),
    ('AD_DRST AD_ACID AD_POIS AD_SICK AD_SLIM','FG','G'),
    ('AD_ELEC AD_ENRG','BH','N'),
    ('AD_DETH AD_DRLI AD_VAMP AD_BLOD','YD','D'),
    ('AD_NTHR AD_MAGM AD_SPEL AD_DARK AD_PLAS','ST','I'),
    ('AD_HEAL AD_HOLY AD_BLND','XN','Z'),
    ('AD_RUST AD_CORR AD_STON','JK','X'),
)
def lim(v,lo=1,hi=14):return max(lo,min(hi,v))

class Picture:
    def __init__(self,m,attempt):
        self.c=Canvas()
        self.r=rng(m,attempt)
        self.roll=self.r.randint
        self.pick=self.r.choice
        self.flags=set(m['flags'])
        self.weapons=m['gear']
        self.at={a[0][3:] for a in m['attacks']}
        self.name=m['name'].lower()
        self.shape=m['form']['shape']
        self.family=m['family']
        self.b,self.s,self.h,self.a=colors(m)
        self.ansi=ANSI[m['color']]
        self.nohead='M1_NOHEAD' in self.flags
        self.blind='M1_NOEYES' in self.flags
        self.limbs='M1_NOLIMBS' not in self.flags
        self.hand=self.limbs and 'M1_NOHANDS' not in self.flags
        self.wing='M1_FLY' in self.flags
        self.dead='M2_UNDEAD' in self.flags
        self.demon='M2_DEMON' in self.flags
        self.mass=0 if m['size']<=1 else 2 if m['size']>=4 else 1
        self.speed=m['speed']
        self.armored='M1_THICK_HIDE' in self.flags
        self.rapid=m['speed']>16
        self.legs=self.limbs and 'M1_SLITHY' not in self.flags
        self.ghost='M1_UNSOLID' in self.flags
        self.bone='O' if self.dead else 'Y'
        self.tooth='N' if self.dead else 'O'
        self.eye='W' if self.dead else 'H'
        self.spark='BZ' if self.dead else 'DC'
        for _,effect,*_ in m['attacks']:
            for codes,pair,eye in SPECTRA:
                if effect in codes.split():
                    self.spark,self.eye=pair,eye
                    break
            else:continue
            break
        if self.b=='A':
            self.s,self.h,self.a='R','Q','P'
        elif self.b=='J':
            self.s,self.h,self.a='A','X','K'
        elif self.b=='F':
            self.s,self.h,self.a='V','G','W'
        elif self.b=='R':
            self.s,self.h,self.a='A','O','Q'
        if self.b==self.eye:self.eye='W' if self.dead else 'N'
        # Distinct wrist and ankle marks survive the dark outline.
        self.named='M5_JONADAB' not in self.flags
        self.mind='M3_IS_MIND_FLAYER' in self.flags or 'M3_MIND_FLAYER' in self.flags
        self.notes=[]
        self.art=self.b+self.s+self.h
    def eyeat(self,x,y,dx=-1):
        if self.blind:return
        c=self.c
        c.line(x,y,x-dx,y,'A')
        c.dot(x,y,self.eye)
        if 'GAZE' in self.at:c.dot(x-dx,y-1,'N')
    def flame(self,x,y,dx,scale=3):
        # Stem and fork for a short elemental breath or a raised spell.
        c=self.c
        d,h=self.spark
        c.path(d,x,y,x+dx,y-1,x+scale*dx,y-2)
        c.path(h,x,y,x+2*dx,y,x+scale*dx,y+1)
        c.dot(x+dx,y,'N' if h!='Z' else 'W')
    def horn(self,x,y,dx):
        c=self.c
        n=self.roll(1,3)
        z=self.roll(1,2)
        c.line(x,y,lim(x+dx*n),y-1,self.bone)
        c.line(lim(x+dx*n),y-1,lim(x+dx*(n-1)),lim(y-1-z),self.tooth)
    def wingat(self,x,y,dx,kind):
        """Hinged wing with tapered feathers, struts or membranes."""
        c,b,s,h=self.c,self.b,self.s,self.h
        lung=self.roll(3,6)
        ex=lim(x+dx*lung)
        ey=lim(y-self.roll(3,7))
        mx=lim(x+dx*(lung//2))
        my=lim(ey+self.roll(-2,3))
        if kind=='fan':my=lim(ey+1)
        elif kind=='bones':s='Q'
        c.path(h,x,y,mx,my,ex,ey)
        for i in range(3):
            xx=lim(ex-i*dx)
            yy=lim(ey+i*self.pick([1,2])+self.roll(1,3))
            ink=(h,b,s)[i]
            if kind=='fan':
                c.line(x,y+i,xx,yy,ink)
                c.line(x,y+i,xx-dx,yy+1,b)
            elif kind=='bones':
                c.line(mx,my,xx,yy,'O')
                c.dot(xx,yy,'N')
            else:
                for j in range(yy,ey,-1):
                    c.line(mx,my,xx,j,s)
                c.line(mx,my,xx,yy,b)
        c.path(self.tooth if kind=='bones' else h,x,y,mx,my,ex,ey)
        if kind!='fan':c.dot(mx,lim(my-1),self.tooth)
    def eye_pair(self,x,y):
        if self.blind:return
        c=self.c
        c.line(x-2,y,x+2,y,'A')
        c.dot(x-1,y,self.eye);c.dot(x+1,y,self.eye)
        if 'GAZE' in self.at:c.dot(x-2,y-1,'N');c.dot(x+2,y-1,'N')
    def jaws(self,x,y,w,height=2):
        c=self.c
        c.box(x,y,w,height,'A')
        c.line(x+1,y+height-1,x+w-2,y+height-1,'Y')
        for xx in range(x,x+w,2):
            c.dot(xx,y,self.tooth)
        if height>1:
            for xx in range(x+1,x+w,2):
                c.dot(xx,y+height-1,'O')
    def rod(self,x,y,dx,mode='blade'):
        c=self.c
        xx=lim(x+dx*self.roll(-1,2))
        yy=lim(y-self.roll(3,7))
        if mode=='blade':
            c.line(x,y,xx,yy,'P')
            c.line(x+1,y-1,xx+1,yy+1,'Z')
            c.line(x-1,y-1,x+1,y-1,'X')
        else:
            c.line(x,y,xx,yy,'K')
            c.dot(x,y-1,'X')
            if mode=='bar':
                c.line(xx-1,yy,xx+1,yy,'P')
                c.line(xx-1,yy-1,xx+1,yy-1,'Z')
            elif mode=='spear':c.stamp(xx-1,yy-1,'.N./PZP')
            else:
                c.oval(xx-1,yy-1,3,3,self.spark[0])
                c.dot(xx,yy,self.spark[1])
                c.dot(xx,yy-1,'N')
    def tendrils(self,x,y):
        if not (self.mind or ('TENT' in self.at and not self.ghost)):return
        c=self.c
        for dx in (-1,1):
            ex=lim(x+dx*self.roll(1,3))
            ey=lim(y+self.roll(1,3))
            c.path(self.h,x+dx,y,ex,ey,lim(ex+dx),ey-1)
            c.dot(ex,ey,self.b)
        self.notes.append('facial tendrils')
    def plated(self,x,y,w,h):
        # Smooth cap with a plane of core colour over a darker rim.
        c=self.c
        c.oval(x,y,w,h,self.s)
        c.oval(x,y,w-1,h-1,self.b)
        c.line(x+1,y,x+w//2,y,self.h)
        c.dot(x,y+1,self.h)
        if self.armored:c.line(x+w//2,y+1,x+w-2,y+1,self.a)
    def legs2(self,x,y,lean=0):
        c,b,s,h=self.c,self.b,self.s,self.h
        if not self.legs:
            self.wisp(x,y,-1)
            return
        for dx in (-1,1):
            kx=x+dx*self.roll(1,3)
            ky=lim(y+self.roll(1,2))
            fx=lim(kx+lean+dx*self.roll(-1,2),2,13)
            fy=self.roll(13,14)
            if dx==-1 and ('KICK' in self.at or self.rapid):
                fy=self.roll(9,12);fx=self.roll(1,3);ky=fy-1
            c.path(s,x+dx,y,kx,ky,fx,fy)
            c.path(b,x+dx-1,y,kx-1,ky,fx-1,fy)
            c.line(fx-1,fy,fx+dx,fy,self.bone if self.dead else s)
            if dx==-1 and 'KICK' in self.at and self.hand and self.named and self.weapons:
                c.line(fx-1,fy-1,fx+1,fy-1,'Q')
                c.line(fx-1,fy,fx+1,fy,'N')
                c.dot(fx+1,fy+1,'R')
                self.notes.append('a forward boot')
            c.dot(fx+dx,fy,h)
    def wisp(self,x,y,dx):
        c,b,s,h=self.c,self.b,self.s,self.h
        ex=lim(x+dx*self.roll(3,8),2,13)
        ey=self.roll(11,14)
        jx=lim(x-dx*self.roll(1,4))
        c.path(s,x,y,jx,y+2,jx,ey,ex,ey,ex-dx,ey-2)
        c.path(b,x-1,y,jx-1,y+2,jx-1,ey-1,ex,ey-1)
        c.dot(ex-dx,ey-2,h)
    def tail(self,x,y,plume=False):
        c,b,s,h=self.c,self.b,self.s,self.h
        tx=self.roll(12,14)
        ty=self.pick((2,3,4,5,6,10,12,13))
        bow=self.roll(1,4)
        c.path(s,x,y,tx,y-bow,tx,ty,tx-2,ty+1)
        c.path(b,x,y-1,tx-1,y-bow,tx-1,ty+1)
        if plume:
            c.path(b,x,y,tx-2,y-bow+1,tx-2,ty+1)
            c.line(tx-2,y-bow,tx-2,ty+1,h)
        if 'STNG' in self.at or self.demon:
            c.line(tx-1,ty,tx-2,ty+2,self.eye)
            c.dot(tx-3,ty,self.bone)
        else:c.dot(tx-2,ty+1,self.tooth)
    def mythic(self):
        """Angels, nymphs, small folk, dog-headed flinds and special people."""
        c,b,s,h=self.c,self.b,self.s,self.h
        f=self.family
        g=f=='gremlin'
        dog=self.shape=='hound'
        pix=f=='leprechaun'
        angel=f=='angel'
        nymph=not (angel or g or pix)
        x=self.roll(6,9)
        y=self.roll(5,7) if pix or g else self.roll(4,6)
        lean=self.pick([-1,0,1])
        hem=self.roll(10,12)
        if angel or self.wing:
            self.wingat(x-1,y+2,-1,'fan')
            self.wingat(x+1,y+2,1,'fan')
            self.notes.append('swept feathers')
        if nymph:
            # lock, sash, train
            ex=self.roll(11,14);ey=self.roll(4,9)
            c.path(s,x,y,ex-2,y-2,ex,ey,ex-2,ey+2)
            c.path(h,x,y-1,ex-2,y-3,ex-1,ey)
            self.notes.append('streaming hair and a gathered mantle')
        if g or pix or 'KICK' in self.at:
            self.legs2(x+lean,hem-1)
        else:
            ex=self.roll(2,13)
            ey=self.roll(12,14)
            for i in range(5):
                c.line(x+lean-2+i,hem-1,lim(ex-2+i),ey-(i%2),[h,b,s,b,s][i])
            if self.ghost or not self.legs:self.wisp(x+lean,hem-1,1)
        if self.limbs:
            for dx in (-1,1):
                bx=lim(x+dx*3)
                by=self.roll(7,10)
                fx=lim(x+dx*self.roll(4,7))
                fy=self.roll(5,11)
                c.path(s,x,y+2,bx,by,fx,fy)
                c.path(b,x,y+1,bx,by-1,fx,fy-1)
                if self.hand:
                    if dx<0 and ('WEAP' in self.at or 'MAGC' in self.at):
                        mode='bar' if 'FLINDBAR' in self.weapons else 'blade' if 'WEAP' in self.at else 'staff'
                        self.rod(fx,fy,dx,mode)
                        self.notes.append('raised '+mode)
                    elif pix and dx>0:
                        c.oval(fx-1,fy,3,3,'K');c.dot(fx,fy+1,'X')
                    elif 'CLAW' in self.at:c.dot(fx+dx,fy-1,self.tooth)
                    c.dot(fx,fy,self.bone if self.dead else 'L')
        for i in range(y+1,hem+1):
            xx=x+(lean if i>=hem-1 else 0)
            w=2 if i==y+2 or i==hem else 1
            if (nymph or angel) and i>=hem-1:w=self.roll(2,3)
            c.line(xx-w,i,xx+w,i,b)
            c.dot(xx+w,i,s);c.dot(xx-w,i,h)
        c.line(x+lean-2,hem-1,x+lean+2,hem-1,'J' if pix else s)
        c.dot(x+lean,hem-1,'X')
        if not g and not pix:
            # Two-direction lining across a contrasting mantle.
            c.line(x-2,y+2,x,y+4,'P' if self.name=='silvershirt lady' else self.bone if self.dead else self.h)
            c.line(x+2,y+2,x,y+4,'Z' if self.name=='silvershirt lady' else self.s)
            c.dot(x,y+3,self.eye)
        if self.nohead:
            c.line(x-2,y+1,x+2,y+1,self.bone)
            return
        if g:
            for dx in (-1,1):
                tip=lim(x+dx*self.roll(3,5))
                c.line(x,y,tip,y-2,b)
                c.line(x+dx,y+1,tip,y-1,s)
                c.dot(tip,y-2,h)
            self.notes.append('pricked ears')
        elif self.demon:
            for dx in (-1,1):self.horn(x+dx,y-1,dx)
        face='O' if self.dead else b if g else 'L'
        c.oval(x-2,y-2,5,5,b)
        c.box(x-1,y-1,3,3,face)
        self.eye_pair(x,y)
        self.tendrils(x,y+1)
        if dog:
            c.stamp(x-3,y+1,'AXY/.ZY',self.art)
            self.notes.append('an angular muzzle')
            if 'lord' in self.name:
                c.stamp(x-2,y-3,'X.X.X/XXXXX','X')
                self.notes.append('gold coronet')
            if self.name.startswith('bash'):
                c.line(x+1,y+3,x+2,y+6,'R')
                c.dot(x+1,y+4,'P')
        elif self.dead:
            c.dot(x,y+1,'R');c.line(x-1,y+2,x+1,y+2,'O')
        elif g:c.dot(x-1,y+1,'O')
        if pix:
            high=self.roll(2,4)
            brim=self.roll(2,4)
            c.box(x-2,y-high,5,high-1,b)
            c.line(x-2,y-high,x,y-high,h)
            c.line(x-2,y-2,x+2,y-2,s)
            c.dot(x,y-2,'H')
            c.line(x-brim,y-1,x+brim,y-1,b)
            self.notes.append('broad buckled hat')
        elif angel:
            c.line(x-1,y-3,x+1,y-3,'X')
            c.dot(x-2,y-2,'H');c.dot(x+2,y-2,'H')
            self.notes.append('broken halo')
            if self.named:
                if self.name=='bewitched maia':
                    c.stamp(x-1,y-4,'.X./XZX/.X.',self.spark[1]+'PN')
                    self.notes.append('a radiant star')
                elif self.name=='fallen maia':
                    c.line(x-2,y-3,x+2,y-4,'O')
                    c.line(x-2,y+2,x+1,y+4,'Y')
                    self.notes.append('a torn sash')
                elif self.name=='betrayed maia':
                    c.dot(x-1,y,'D');c.dot(x-1,y+1,'Y')
                    self.notes.append('scarlet tear')
                elif self.name=='demonic angel':
                    c.dot(x,y-3,'D')
                    c.stamp(x-1,y+2,'Y.Y/.D.')
                    self.notes.append('an ember clasp')
        elif nymph:
            c.stamp(x-2,y-2,'.ZXX./XY..Y',self.art)
            c.dot(x+1,y-2,self.eye)
            if self.name=='radio operator':
                c.line(x+3,y-4,x+3,y,'P')
                c.box(x+2,y-1,2,3,'R')
                c.dot(x+3,y-4,'D')
                self.notes.append('receiver and whip aerial')
            elif self.name in ('intoner','singtoner','hellish polka singer'):
                c.stamp(1,y-2,'..NN/..N./.NN./.NN.')
                self.notes.append('a single sung note')
            elif self.name=='mud nymph':
                c.line(x-2,hem,x+1,hem,'J')
                c.dot(x-2,hem-1,'K')
                self.notes.append('muddy hem')
            elif self.name=='silvershirt lady':
                c.stamp(x-1,y+3,'ZPZ/PZP')
                self.notes.append('silver scale shirt')
    def runner(self):
        """The equine families share the same articulated fore and hind knees."""
        c,b,s,h=self.c,self.b,self.s,self.h
        cent=self.family=='centaur'
        x=self.roll(5,7)
        yy=self.roll(8,10)
        hip=self.roll(10,12)
        rear=self.roll(8,10)
        if self.wing:
            self.wingat(9,rear-1,1,'bones' if self.dead else 'fan')
            self.notes.append('high wing')
        self.tail(hip-1,rear,True)
        if self.legs:
            for j,(root,ry) in enumerate([(x,yy),(hip-1,rear)]):
                for dx in (1,-1):
                    kx=lim(root+dx*self.roll(1,3))
                    ky=ry+self.roll(1,3)
                    ex=lim(kx+self.roll(-2,2),1,13)
                    ey=self.roll(13,14)
                    if dx==-1 and 'KICK' in self.at:
                        ex=lim(root+(j*2-1)*self.roll(3,5))
                        ey=self.roll(9,12);ky=ey+1
                    c.path(b if dx<0 else s,root,ry,kx,ky,ex,ey)
                    if dx<0:
                        c.line(root-1,ry,kx-1,ky,h if self.dead else b)
                    c.dot(ex,ey,self.bone if self.dead else 'R')
                    c.dot(lim(ex-1),ey,h)
            self.notes.append('split hooves')
        else:self.wisp(x+2,yy,1)
        for px in range(x-1,hip+1):
            cy=round(yy+(rear-yy)*(px-x)/(hip-x))
            c.line(px,cy-1,px,cy+1,b)
            c.dot(px,cy+1,s if px%2 else b)
            c.dot(px,cy-1,h)
            if self.dead and (px-x)%2==0:c.line(px,cy-1,px,cy,'O')
        if cent:
            hx=lim(x+self.roll(-2,0))
            hy=self.roll(3,5)
            c.line(x,yy,hx,hy,b);c.line(x+1,yy,hx+1,hy,s)
            c.line(x-1,yy,hx-1,hy,h)
            c.dot(x,yy-1,'X')
            if self.hand:
                ex=self.roll(1,3);ey=self.roll(6,9)
                c.line(hx,hy+2,ex,ey,b)
                self.rod(ex,ey,-1,'spear' if 'WEAP' in self.at else 'staff')
                c.path(h,hx+1,hy+2,hx+3,hy+2,hx+4,hy)
                self.notes.append('shoulder-high weapon')
            if not self.nohead:
                c.stamp(hx-1,hy-1,'ZZY/XXX/YYY',self.art)
                self.eyeat(hx-1,hy)
                if self.demon:self.horn(hx+1,hy-1,1)
            return
        hx=self.roll(3,5);hy=self.roll(4,6)
        for i in range(hy+1,yy+1):
            xx=round(hx+(x-hx)*(i-hy)/(yy-hy))
            c.line(xx-1,i,xx+1,i,b)
            c.dot(xx-1,i,h)
            c.line(xx+1,i,lim(xx+self.roll(1,3)),i-1,s)
            if self.shape=='nightmare' or 'mightnare' in self.name:
                c.line(xx+1,i,xx+2,i-1,'C');c.dot(xx+2,i-2,'H')
        if self.nohead:return
        if self.shape=='unicorn':
            tx=self.roll(1,3)
            c.line(hx,hy-1,tx,1,'O')
            c.dot(tx,1,'N')
            c.dot(hx,hy-1,'X')
            self.notes.append('spiral horn')
        elif self.demon:self.horn(hx,hy,1)
        c.stamp(hx-2,hy-2,'...Z/..XX/.ZXX/XXX./AYY.',self.art)
        self.eyeat(hx-1,hy)
        if self.dead:
            c.dot(hx-2,hy+1,'O')
            c.line(hx+1,hy+1,x+1,yy-1,'Q')
        if self.name=='disguised undead unicorn':
            c.stamp(x,yy-1,'QQFQ/Q.FQ/..FX')
            self.notes.append('a worn saddle blanket')
        elif self.name in ('fire nightmare','grunt nightmare','k2 nightmare','mightnare'):
            c.stamp(hip-1,rear-3,'..H/.CH/.DC')
            c.dot(hx-1,hy,'H')
            if self.name=='fire nightmare':self.flame(hip+1,rear,1,2)
            self.notes.append('flaming mane and tail')
        elif self.name=='white horse':
            c.line(hx,hy+1,x,yy-1,'X')
            self.notes.append('golden bridle')
        self.tendrils(hx-1,hy+1)

    def serpent(self):
        """A high neck, hood flare and a second return coil behind the first."""
        c,b,s,h=self.c,self.b,self.s,self.h
        x=self.roll(4,9)
        y=self.roll(7,9) if 'hatchling' in self.name else self.roll(4,7)
        front=self.roll(2,6)
        rise=self.roll(9,12)
        edge=self.roll(10,14)
        ex=self.roll(10,14);ey=self.roll(2,10)
        for dx,col in ((0,s),(-1,b)):
            c.path(col,ex-2,ey+1,ex,ey,edge+dx,rise,edge+dx-3,rise+1,front,rise-1)
        c.line(ex,ey,ex-1,ey-1,self.tooth if self.dead else h)
        width=self.roll(6,10)
        c.oval(front,rise,width,4,b)
        c.oval(front+2,rise+1,width-4,2,'A')
        c.line(front+1,rise+2,front+width-3,rise+3,s)
        c.line(front+1,rise,front+width-3,rise,h)
        c.line(front+1,rise-1,front+2,rise-2,b)
        bend=self.roll(-3,2)
        for j in range(y-1,rise+3):
            u=x+round((front+1-x)*(j-y)/(rise+2-y))
            if y+1<j<rise:u=lim(u+bend,3,12)
            if j>y-1:
                for d,col in [(-1,h),(0,b),(1,s)]:c.line(prev+d,j-1,u+d,j,col)
            if j%2==0:c.dot(u,j,self.bone if self.dead else h)
            prev=u
        if self.wing:self.wingat(x+2,y+2,1,'bones' if self.dead else 'fan')
        if not self.nohead:
            w=self.roll(2,4)
            c.oval(x-w,y-2,w*2+1,5,s)
            c.oval(x-w+1,y-2,w*2-1,4,b)
            c.stamp(x-3,y-1,'.ZZX/XXXX/AYY.',self.art)
            self.eyeat(x-1,y)
            if self.demon:self.horn(x+1,y-1,1)
            if self.dead:
                c.line(x+1,y-2,x+1,y+1,'Q')
                c.dot(x-1,y-1,'O')
                if 'hatchling' not in self.name:
                    c.dot(x+2,y-1,'N')
            self.tendrils(x,y+1)
            if 'BITE' in self.at:c.dot(x-2,y+2,'N')
            if self.at&{'SPIT','BREA'} and x>=6:self.flame(x-4,y+1,-1,2)
        self.notes.append('crossed coils with a raised hood' if not self.nohead else 'double loop with a tapered bend')

    def wyvern(self):
        """Crouching dragons, long-necked jabberwocks and rooster-snakes."""
        c,b,s,h=self.c,self.b,self.s,self.h
        bird=self.family=='cockatrice'
        lank=self.family=='jabberwock'
        x=self.roll(6,9)
        y=self.roll(7,10)
        gap=1+self.mass
        rear=lim(x+gap,8,11)
        self.tail(rear,y+1)
        if self.legs:
            for dx in (-1,1):
                xx=x+dx*2
                knee=xx+self.roll(-2,2)
                ex=lim(knee+self.roll(-2,2),2,13)
                ey=self.roll(12,14)
                if dx<0 and ('KICK' in self.at or self.rapid):
                    ex=self.roll(2,4);ey=self.roll(9,12)
                c.path(s,xx,y,knee,y+2,ex,ey)
                c.line(xx-1,y,knee-1,y+2,b)
                c.line(ex,ey,ex-1,ey,self.tooth if self.dead or 'CLAW' in self.at else h)
                if bird:c.dot(ex+1,ey,'K')
        else:self.wisp(x,y+1,-1)
        if self.wing or (lank and self.demon):
            self.wingat(x,y-1,1,'fan' if bird else 'bones' if self.dead else 'web')
            self.notes.append('folding wing')
        elif not bird:
            for j in range(3):
                tx=x-1+j*2
                c.line(tx,y-1,lim(tx+1),lim(y-self.roll(3,5)),self.bone if self.dead else h)
        self.plated(x-gap-1,y-2,4+gap*2,5+self.mass//2)
        if self.dead:
            for j in range(2+self.mass//2):
                c.line(x-1+j*2,y-1,x-2+j*2,y+1,self.bone)
            self.notes.append('exposed ribs')
        if bird:
            c.stamp(x,y-1,'ZZXX/.XYY/..Y.',self.art)
            self.notes.append('folded plumage and coiling tail')
        if self.nohead:return
        hx=self.roll(3,5)
        hy=self.roll(3,6)
        kx=self.roll(3,7) if lank else hx
        ky=(hy+y)//2
        for d,col in ((1,s),(0,b),(-1,h)):
            c.path(col,x-1+d,y,kx+d,ky,hx+d,hy)
        if bird:
            c.stamp(hx-2,hy-2,'..D.D/.ZXXX/.XXXY/XKXX./.JY..',self.art)
            c.dot(hx-2,hy+1,'X')
            if 'mutated' in self.name:
                c.path('D',hx,hy-1,hx+2,hy-3,hx+4,hy-3)
        else:
            self.horn(hx+1,hy,1)
            if lank:
                c.path(h,hx,hy-1,lim(hx-2),1,hx-2,3)
                self.notes.append('sinuous neck and recurved feeler')
            c.stamp(hx-3,hy-1,'..ZZX./.XXXXY/XXYXY./.O.O..',self.art)
            if 'BITE' in self.at or lank:
                c.line(hx-2,hy+3,hx+1,hy+2,s)
                c.dot(hx-2,hy+2,self.tooth)
            if self.dead and self.shape in ('dragon','drake'):
                c.line(hx-2,hy-1,hx+1,hy-1,'O')
                c.dot(hx-3,hy+1,'Q')
            if 'draycolich' in self.name:
                c.stamp(hx-1,hy-3,'X.X/XHX','X')
                c.dot(hx,hy-2,'T')
                self.notes.append('a violet crown jewel')
                if 'elder' in self.name:self.flame(x+3,y-2,1,2)
            if 'BREA' in self.at and hx==5:self.flame(hx-3,hy+2,-1,2)
            if 'telephone' in self.name or 'TELEPHONE' in self.weapons or 'modem' in self.name:
                c.stamp(x+1,y-2,'.AAAA./ARQQRA/QQ..QQ',self.art)
                self.notes.append('telephone receiver')
            if 'HEAVY_IRON_BALL' in self.weapons:
                c.oval(9,9,5,5,'R','Q');c.dot(10,10,'Z')
                self.notes.append('iron sphere')
            if 'SILVER_DRAGON_SCALES' in self.weapons:
                c.stamp(x-1,y-1,'ZPZP/PZPZ')
                self.notes.append('silver scales')
        self.eyeat(hx-1,hy)
        self.tendrils(hx,hy+2)

    def bounds(self):
        """Kangaroo or pouch-bearing cousin with extended ankles and counterweight."""
        c,b,s,h=self.c,self.b,self.s,self.h
        x=self.roll(6,9)
        y=self.roll(6,9)
        hx=x-self.roll(1,4);hy=y-self.roll(2,4)
        ex=self.roll(11,14);ey=self.roll(6,14)
        c.path(s,x,y+2,ex-2,12,ex,ey)
        c.path(b,x,y+1,ex-2,11,ex,ey)
        if self.limbs:
            for i in (1,-1):
                kx=x-1+i;ky=y+2
                foot=lim(x-4+self.roll(-1,2)+i,1,10)
                fy=self.roll(9,12) if i==1 and 'KICK' in self.at else self.roll(13,14)
                c.path(b,x+1,y,kx,ky,x+i,fy,foot,fy)
                c.line(x+i,fy,foot,fy,self.bone if self.dead else h)
            self.notes.append('long hind feet')
        self.plated(x-2,y-1,5+self.mass,5)
        c.oval(x-2,y+1,3,2,h)
        if not self.nohead:
            c.line(hx,hy,x,y,b)
            c.line(hx+1,hy,x+1,y,s)
            for dx in (-1,1):
                c.line(hx+dx,hy-1,lim(hx+2*dx),lim(hy-self.roll(2,4)),h if dx<0 else b)
            c.stamp(hx-2,hy-1,'.ZXY/.XXY/AXY.',self.art)
            self.eyeat(hx-1,hy)
            if self.dead:
                c.dot(hx-1,hy+1,'O')
                c.dot(hx,hy-1,'Q')
            if self.demon:self.horn(hx+1,hy,1)
        if self.limbs:
            c.path(b,x-1,y-1,x-3,y-1,x-4,y+1)
            if 'CLAW' in self.at:c.dot(x-4,y+1,self.tooth)
        self.notes.append('pouch and balance tail')

    def daemon(self):
        """Terminal front, rank-specific stand and a living power lead."""
        c,b,s,h=self.c,self.b,self.s,self.h
        name=self.name
        grade=0 if 'neophyte' in name else 1 if 'lesser' in name else 2
        x=self.roll(6,9);y=self.roll(5,9-grade)
        w=self.roll(3,4) if grade<2 else self.roll(4,5)
        edge=self.pick([-1,1])
        hx=lim(x+edge*(w+2));ey=self.roll(3,13)
        px=self.roll(2,13)
        c.path(b,x,y+1,hx,y+2,hx,ey,px,ey)
        c.line(px,ey,px,ey-1,'P')
        c.dot(px+1,ey-1,'Z')
        if grade>0:
            for dx in (-1,1):
                self.horn(x+dx*(w-2),y-2,dx)
        if grade==2:
            self.legs2(x,y+3)
        else:
            c.box(x-1,y+2,3,3,s)
            foot=self.roll(2,4)
            c.line(x-foot,y+5,x+foot,y+5,h)
        c.box(x-w,y-3,w*2+1,7,b)
        c.line(x-w,y-3,x+w,y-3,h)
        c.line(x+w,y-2,x+w,y+3,s)
        c.box(x-2,y-2,5,5,'E' if 'bsod' in name else 'A')
        design=next((v for k,v in SCREENS.items() if k.lower() in name),'X.X.X/.X.X./..X..')
        c.stamp(x-2,y-2,design,'N' if 'bsod' in name else self.eye)
        c.dot(x+w-1,y+3,'G')
        if grade==1:c.line(x-3,y+2,x-3,y+3,'X')
        elif grade==2:c.line(x-3,y+3,x-2,y+3,'X')
        if 'BREA' in self.at and x>7:self.flame(x-w,y,-1)
        self.notes.append('an animated terminal with a looped lead and a task emblem')

    def hulk(self):
        """Upright furred, plated and three-legged creatures."""
        c,b,s,h=self.c,self.b,self.s,self.h
        fur=self.family=='yeti'
        rock=self.family=='xorn'
        x=self.roll(6,9)
        y=self.roll(6,9)
        w=self.roll(2+self.mass//2,3+self.mass)
        if self.wing:self.wingat(x,y-1,1,'bones' if self.dead else 'web')
        if rock and self.legs:
            c.line(x,y+1,x,self.roll(12,14),h)
            self.notes.append('third supporting foot')
        self.legs2(x,y+2)
        if self.limbs:
            for dx in (-1,1):
                elbow=lim(x+dx*(w+self.roll(1,3)))
                ey=y+self.roll(-2,2)
                ex=lim(elbow+dx*self.roll(-2,2))
                fy=self.roll(3,13)
                c.path(s,x+dx,y-1,elbow,ey,ex,fy)
                c.path(b,x+dx,y-2,lim(elbow-1),ey,lim(ex-1),fy)
                if fur or self.mass:
                    c.line(elbow,ey,ex,fy,b)
                    c.line(elbow-1,ey,ex-1,fy,h)
                if 'WEAP' in self.at and self.hand and fy>=7:self.rod(ex,fy,dx)
                elif 'CLAW' in self.at or fur:
                    c.dot(ex,fy+1,self.tooth);c.dot(ex-1,fy+1,self.tooth)
        elif self.at&{'TENT','LASH'}:
            self.tail(x+1,y)
        self.plated(x-w,y-2,w*2+1,5+self.mass)
        if rock:
            self.jaws(x-w+1,y-2,2*w-1)
            self.eye_pair(x,y+1)
            for dx in (-1,1):c.line(x+dx*w,y+1,x+dx*(w+1),y-2,h)
            self.notes.append('a rock mantle split by a top jaw')
            if self.demon:self.horn(x+w,y-1,1)
            if 'base xorn' in self.name:
                for z in range(1+('second' in self.name)+2*('third' in self.name)):
                    c.dot(x-2+z*2,y+2,'X')
                self.notes.append('gold pips')
        else:
            if fur:
                for xx in range(x-w,x+w,2):
                    c.line(xx,y+1,xx-1,y+self.roll(2,4),h if xx<=x else s)
                self.notes.append('long hanging tufts beneath a hunched back')
            else:
                for dx in (-1,1):
                    c.oval(x+dx*w-1,y-3,3,4,b,s);c.dot(x+dx*w,y-3,h)
                    c.dot(x+dx*w,y-4,self.tooth if self.dead else h)
                self.notes.append('raised shoulder plates')
            if self.nohead:return
            hx=x+self.roll(-1,1);hy=y-self.roll(1,3)
            if self.demon:
                for dx in (-1,1):self.horn(hx+dx,hy-1,dx)
            c.oval(hx-2,hy-2,5,5,b)
            c.line(hx-1,hy-2,hx+1,hy-2,h)
            self.eye_pair(hx,hy)
            c.line(hx-1,hy+1,hx+1,hy+1,s)
            c.dot(hx-1,hy+2,self.tooth)
            c.dot(hx+1,hy+2,self.tooth)
            self.tendrils(hx,hy+1)
    def mimic(self):
        c,b,s,h=self.c,self.b,self.s,self.h
        if self.name.startswith('stairway'):
            up='heaven' in self.name
            for i in range(4):
                x=self.roll(1,2)+i*3
                y=12-3*i if up else 3+3*i
                c.box(x,y,4,3,b)
                c.line(x,y,x+3,y,h)
                c.line(x,y+2,x+3,y+2,s)
                c.dot(x+1,y+1,'N' if up else 'D')
            if up:
                c.path('X',10,2,11,1,13,1,14,2)
            else:self.flame(10,11,-1)
            self.notes.append('ascending luminous steps' if up else 'descending ember steps')
            return
        swarm='swarm' in self.name
        locked='perma' in self.name
        x=self.roll(2,5)
        y=self.roll(7,10)
        w=self.roll(6,9) if swarm else self.roll(7,10)+self.mass
        w=min(w,15-x)
        lh=self.roll(2,4);bh=self.roll(3,5)
        opened=self.roll(1,3)
        # Lowered hinge at the right, tilted lid to the left.
        for i in range(w):
            d=round(opened*i/(w-1))
            c.line(x+i,y-lh+d-opened,x+i,y-1+d-opened,b)
            c.dot(x+i,y-lh+d-opened,h)
            c.dot(x+i,y-1+d-opened,'O' if i%2==0 else s)
            c.line(x+i,y+d-opened,x+i,y+1,'A')
        c.box(x,y+1,w,bh,b)
        for dx in (0,w-1):
            c.line(x+dx,y+1,x+dx,y+bh,s)
            c.dot(x+dx,y+1,h)
        for i in range(0,w,2):c.dot(x+i,y,self.tooth)
        c.line(x,y+bh,x+w-1,y+bh,s)
        if locked:
            c.stamp(x+w//2-1,y+1,'.X./XAX/XXX','X')
            self.notes.append('padlock')
        elif not self.blind:self.eye_pair(x+w//2,y+2)
        if swarm:
            for xx,yy in [(1,11),(10,2)]:
                c.stamp(xx,yy,'ZZZX/AXAX/XYYY',self.art)
            self.notes.append('a brood of smaller chests')
        elif self.demon:
            self.horn(x+1,y-lh-opened,-1)
            self.horn(x+w-2,y-lh,1)
        if self.limbs:
            for dx in (-1,1):
                xx=x+1 if dx<0 else x+w-2
                ex=lim(xx+dx*self.roll(1,4))
                fy=self.roll(9,14)
                c.path(b,xx,y+bh-1,ex,y+2,ex,fy)
                c.dot(lim(ex+dx),fy,self.tooth)
        elif not swarm:
            c.path('Y',x+2,y-1,lim(x-1),y-1,lim(x-2),self.roll(9,13))
        self.notes.append('a hinged lid with two rows of fangs')

    def lurker(self):
        c,b,s,h=self.c,self.b,self.s,self.h
        x=self.roll(6,9)
        y=self.roll(5,9)
        w=self.roll(2,4)+self.mass//2
        if self.family=='piercer':
            ht=self.roll(7,11)
            y=self.roll(2,4)
            tip=self.roll(3,12)
            for j in range(ht):
                k=round(w*(ht-j)/ht)
                xx=round(x+(tip-x)*j/ht)
                c.line(xx-k,y+j,xx+k,y+j,s)
                c.line(xx-k,y+j,xx,y+j,b)
                c.dot(xx-k,y+j,h if j%4 or j<4 else self.tooth)
            for dx in (-1,1):
                ex=lim(x+dx*(w+self.roll(0,2)))
                c.line(x+dx,y+2,ex,y,self.bone if self.dead else b)
                c.line(ex,y,ex-dx,self.roll(5,9),s)
                c.dot(ex,y,h)
            if self.demon:self.horn(x,y+1,1)
            self.eye_pair(x,y+2)
            c.dot(tip,y+ht,self.tooth)
            self.notes.append('a chipped rock cap tapering to a long barb')
        elif self.family=='wallmonst':
            height=self.roll(3,4)
            left=self.roll(2,5)
            top=14-height*3
            if self.demon or 'RATH' in self.at:
                self.horn(left+1,top,-1);self.horn(left+2*w,top,1)
            for j in range(height):
                start=lim(left+self.roll(-2,1))
                high=top+3*j
                end=lim(x+w+self.roll(-1,3))
                mid=self.roll(start+1,max(start+1,end-2))
                c.box(start,high,end-start+1,3,b)
                c.line(start,high,end,high,h)
                c.line(start,high+2,end,high+2,s)
                c.line(mid,high,mid,high+2,s)
                c.dot(mid+1,high+1,h)
                if j==0:
                    c.box(start,high-2,self.roll(1,4),2,b)
                    c.box(end-1,high-self.roll(1,3),2,2,b)
            if not self.blind:self.eye_pair(x,top+4)
            if self.mass==2 or self.armored:
                # Pale cornerstones with alternating bevels on larger walls.
                for j in range(height):
                    t=top+3*j
                    i=next((xx for xx in range(1,15) if c.get(xx,t+1)!='M'),None)
                    if i and i<x-2:c.dot(i,t+1,'O' if self.dead else 'P')
            if 'BEAM' in self.at:self.flame(left,top+5,-1)
            if self.dead:self.jaws(x-2,top+6,5)
            self.notes.append('broken merlons over staggered masonry')
        else:
            # Twisted flying hide, four curled points and a gaping throat.
            for dx in (-1,1):
                for dy in (-1,1):
                    ex=lim(x+dx*self.roll(3,8))
                    ey=lim(y+dy*self.roll(2,7))
                    for extra in range(-1,2):
                        c.line(x+2*dx,y+extra,ex,ey,b)
                        c.line(x+extra,y+dy*2,ex,ey,s)
                    c.path(s,x,y,ex,ey,ex,lim(ey-dy*2))
                    c.line(x,y+dy*2,ex,ey,b)
                    c.line(x+dx*2,y,ex,ey,h)
            self.plated(x-w,y-2,w*2+1,5)
            self.jaws(x-w+1,y,2*w-1)
            self.eye_pair(x,y-1)
            if self.demon:self.horn(x,y-2,1)
            self.notes.append('a hinged maw within four curling corners')

    def turret(self):
        c,b,s,h=self.c,self.b,self.s,self.h
        x=self.roll(7,11)
        y=self.roll(5,9)
        w=self.roll(2,3)+self.mass//2
        base=self.roll(4,8)
        heel=self.roll(11,13)
        if self.wing or self.ghost:
            self.wisp(base,heel,1)
        else:
            width=self.roll(3,5)
            c.box(lim(base-width),heel,width*2,2,b)
            c.line(base-width,heel,base+width,heel,h)
            c.line(base-width,heel+2,base+width,heel+2,s)
        for i in range(-1,2):c.line(base+i,heel,x+i,y+1,(h,b,s)[i+1])
        if 'TENT' in self.at or 'LASH' in self.at or 'tentacle' in self.name:
            self.tail(x,y)
        else:
            ex=lim(x+self.roll(1,4))
            ey=lim(y-self.roll(3,6))
            c.line(x,y,ex,ey,b)
            c.dot(ex,ey,self.eye)
        left=self.roll(1,3)
        top=self.roll(2,10)
        for i in range(self.roll(2,3)):c.line(left,top+i,x,y+i,(h,b,s)[i])
        c.line(left,top-1,left,top+2,s)
        c.dot(left,top,self.eye)
        if self.at&{'BEAM','BREA'}:self.flame(left,top,-1,2)
        self.plated(x-w,y-2,2*w+1,5)
        c.oval(x-1,y-1,3,3,'R')
        c.dot(x,y,self.eye)
        if self.demon:self.horn(x+1,y-1,1)
        if self.dead:c.stamp(x-1,y+1,'O.O/.O.')
        self.notes.append('swivel cannon with a lit pivot and a flared muzzle')

    def elastic(self):
        c,b,s,h=self.c,self.b,self.s,self.h
        x=self.roll(4,8)
        y=self.roll(5,9)
        w=3+self.mass
        far=self.roll(11,14)
        top=self.roll(1,min(6,y-2))
        foot=self.roll(max(y+2,10),14)
        ex=self.roll(2,7)
        kx=self.roll(x+1,far-1)
        ky=(top+foot)//2
        reach=self.roll(0,2)
        # Raise a loop, then bend the spring into a crook at its free end.
        c.path(s,x,y+1,kx,top,far-1,top+1,far,ky,far-reach,foot-1,far-reach-2,foot,ex,foot,ex-1,foot-2)
        c.path(b,x,y,kx,top,far-2,top+1,far-1,ky,far-reach-1,foot-1,ex,foot-1,ex,foot-2)
        c.line(kx,top,far-2,top+1,h)
        c.line(ex-1,foot-2,ex+1,foot-3,h)
        c.dot(kx,top,'N')
        if self.mass:
            c.line(far-2,top+2,far-2,ky,h)
            c.line(far-2,ky,far-reach-2,foot-2,b)
        if self.demon:self.horn(x,y-1,-1)
        self.plated(x-w//2,y-2,w+2,5)
        self.eye_pair(x+1,y)
        if self.at&{'LASH','TENT'}:
            c.path(h,x,y,2,y+1,2,top,4,top)
        if self.dead:c.line(x,y+1,x+2,y+1,'O')
        self.notes.append('a shiny elastic loop with a returning curl')

    def shell(self):
        c,b,s,h=self.c,self.b,self.s,self.h
        x=self.roll(6,9)
        y=self.roll(6,10)
        if self.family=='grue':
            if self.limbs:
                for dx in (-1,1):
                    for j in (0,1):
                        ex=lim(x+dx*self.roll(4,7))
                        ey=lim(y+(1 if j else -1)*self.roll(3,6))
                        c.path(s,x,y,x+dx*4,y,ex,ey)
                        c.path(h,x,y,x+dx*3,y,lim(ex-dx),ey)
                        c.line(ex,ey,lim(ex-dx),ey,self.tooth)
                        c.dot(lim(ex-dx),lim(ey-1),self.bone)
            else:self.wisp(x,y+1,1)
            w=self.roll(3,5)
            if self.demon:self.horn(x,y-2,1)
            c.oval(x-w,y-3,w*2+1,7,b,s)
            c.line(x-w+2,y-3,x+1,y-3,h)
            self.jaws(x-w+1,y,2*w-1,3)
            self.eye_pair(x,y-2)
            self.notes.append('a black throat framed by pale teeth')
        else:
            if self.limbs:
                for dx in (-1,1):
                    ex=lim(x+dx*self.roll(2,5))
                    ey=self.roll(11,14)
                    c.path(s,x,y,ex,ey-2,ex,ey)
                    c.path(b,x,y+1,ex-2*dx,ey,ex-dx,ey+1)
            self.tail(x+2,y)
            w=self.roll(2,4)
            self.plated(x-w,y-2,2*w+1,5+self.mass)
            for i in range(x-w+2,x+w,2):
                c.line(i,y-1,i-1,y+1,self.bone if self.dead else s)
            xx=lim(x-w,3,6)
            for dx in (-1,1):
                ex=self.roll(1,3);ey=lim(y+dx*self.roll(3,8))
                c.path(h,xx,y,ex,y-1,ex,ey,ex+1,ey)
                c.dot(ex+1,ey,self.eye)
            if not self.nohead:
                c.oval(xx-1,y-1,3,3,b)
                self.eyeat(xx,y)
            self.notes.append('forked feelers, ridged plates and a hooked tail')

    def special(self):
        c,b,s,h=self.c,self.b,self.s,self.h
        n=self.name
        if self.shape=='vehicle' or n in ('huge battle tank','t-a-n-k','death squad mobile'):
            x=self.roll(1,3);y=self.roll(8,10)
            tank='tank' in n or n=='t-a-n-k'
            width=self.roll(9,12)
            c.box(x,y,width,3,b)
            c.line(x,y,x+width-1,y,h)
            c.line(x,y+2,x+width-1,y+2,s)
            if tank:
                c.oval(x+3,y-4,6,5,b)
                c.line(1,y-self.roll(3,5),x+5,y-2,h)
                c.line(x,y+3,x+width,y+3,'R')
                c.line(x,y+4,x+width,y+4,'P')
            else:
                c.stamp(x+2,y-3,'.ZZZZZ./XBBXBBX/XVZXVZX',self.art)
                c.dot(x,y+1,'H')
                if self.wing:self.wingat(x+7,y,1,'web')
            for u in [x+1,x+width-3]:
                c.oval(u,y+2,3,3,'R')
                c.dot(u+1,y+3,'Q')
            return 'a treaded tank with a long gun' if tank else 'a compact car with two bright windows'
        if n=='banana fishbones':
            x=self.roll(1,3);y=self.roll(5,9)
            c.stamp(x,y-2,'..XX./.XZZX/XAXXY/.XYY./..Y..',self.art)
            c.line(x+4,y,12,y,'O')
            for xx in (x+5,x+7,x+9):
                c.line(xx,y,xx+1,y-2,'O')
                c.line(xx,y,xx+1,y+2,'O')
            c.path('H',x,y+1,x+3,y+4,x+6,y+4,x+9,y+3)
            c.stamp(12,y-2,'..Z/.ZX/XXY/.XY/..Y',self.art)
            return 'a fishbone spine over an arched yellow belly'
        if n=='baal tentacle':
            x=self.roll(1,4);y=self.roll(1,3)
            c.stamp(x,y,'.....ZZZ../....ZXXXY./....XX..Y./....XY..../.....XXY../......XXY./.......XXY/.......ZXY/.....ZZXXY/..ZZXXXXY./.ZXXXYYY../XXYYY.....',self.art)
            c.line(x,y+11,x+6,y+11,s)
            c.dot(x+5,y+4,'L');c.dot(x+6,y+5,'L');c.dot(x+7,y+6,'L')
            return 'a recurved tentacle lined with suckers'
        if n=='apostrophe m':
            x=self.roll(1,3);y=self.roll(3,6)
            c.stamp(x,y,'ZZ......../XZ......../.X......../Y........./...XX..XX./..XZZXXZX./..X..X..X./..X..X..X./..Y..Y..Y.',self.art)
            self.horn(x+8,y+4,1)
            return 'a broken type letter with a separate hanging mark'
        if self.shape=='bomb':
            x=self.roll(5,10);y=self.roll(7,10)
            self.plated(x-4,y-3,9,8)
            c.path('R',x,y-2,x,y-5,x+2,y-6)
            self.flame(x+2,y-6,1)
            if 'bouncing' in n:c.path(h,x,y+4,x-2,14,x+3,14)
            else:c.stamp(1,y-1,'..Y./XZZZ/..Y.',self.art)
            return 'a live fuse over a rounded metal shell'
        if self.shape=='potato':
            self.plated(4,5,8,7)
            self.eye_pair(8,7)
            self.jaws(6,9,4)
            c.path('F',8,5,8,3,self.roll(9,13),self.roll(1,4))
            return 'a sprouting tuber with fangs'
        if 'cutting ' in n:
            x=self.roll(7,10);y=self.roll(6,10)
            self.plated(x-3,y-2,7,5)
            self.wingat(x,y,1,'web')
            c.line(x,y,1,self.roll(1,12),'D')
            c.dot(x,y,'N')
            return 'a hovering lens projecting a cutting beam'

    def paint(self):
        f=self.family
        special=self.special()
        if special:self.notes.append(special)
        elif f=='umber' and self.name.endswith(' daemon') and 'M5_JONADAB' not in self.flags:self.daemon()
        elif 'femmy' in self.name or f in ('angel','gremlin','nymph','leprechaun') or self.name in ('radio operator','hellish polka singer','technical difficulty','silvershirt lady','jynnie'):
            self.mythic()
        elif f in ('centaur','unicorn') or self.shape=='horse':self.runner()
        elif f=='naga' or self.shape=='snake':self.serpent()
        elif f in ('dragon','jabberwock','cockatrice'):self.wyvern()
        elif f in ('umber','xorn','yeti'):self.hulk()
        elif f=='zouthern':self.bounds()
        elif f=='mimic':self.mimic()
        elif f in ('wallmonst','piercer','trapper'):self.lurker()
        elif f=='turret':self.turret()
        elif f=='rubmonst':self.elastic()
        elif f in ('grue','rustmonst'):self.shell()
        else:raise ValueError(f)
        if not self.notes:self.notes.append('an angular upright pose' if self.limbs else 'a floating torso')
        # Single dark outline. Keep the contour of black creatures visible.
        if self.b=='J':
            # Burnish a few edges of mahogany silhouettes to keep tips
            # visible when their dark undersides meet the black outline.
            old=self.c.p[:]
            for i,v in enumerate(old):
                if v!='J':continue
                if i>=16 and old[i-16]=='M' and i%16 and old[i-1]=='M':
                    self.c.p[i]='X'
                elif i>=16 and old[i-16]=='M':
                    self.c.p[i]='K'
        if self.b=='A':
            # Separate a black subject from the eventual black keyline.
            # Only relight exposed top and left planes.
            old=self.c.p[:]
            for i,v in enumerate(old):
                if v!='A':continue
                if i>=16 and old[i-16]=='M':
                    self.c.p[i]='P' if self.dead else 'Q'
                elif i%16 and old[i-1]=='M':
                    self.c.p[i]='R'
        self.c.outline('A')
        p=self.c.tile()
        note=', '.join(dict.fromkeys(self.notes))
        return p,note[0].upper()+note[1:]+'.'

def draw(m,attempt=0):
    return Picture(m,attempt).paint()
