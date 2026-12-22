/* Map lighting lives entirely on the paint thread. All units below are
   native sprite pixels, even at 6x zoom. Colors are top-down DIB 0xRRGGBB. */
enum { LIGHT_FULL, LIGHT_STILL, LIGHT_OFF };
enum { FX_BACKDROP=FX_COUNT, FX_ITEM };
static int light_mode,light_active;
static int light_setting(void){
 return quiet_motion && light_mode==LIGHT_FULL ? LIGHT_STILL : light_mode;
}
static void cycle_light(void){
 light_mode=(light_setting()+1)%3;
}
typedef struct {int r,g,b;} Radiance;
typedef struct {unsigned char pixel,alpha;DWORD ink;} Mote;
typedef struct {
 Radiance node[3][3];
 int kind,lit,count,fleck;
 Mote dots[80];
} LightPatch;
static LightPatch field[H][W];
static int light_tick;
/* Store only brightness at map coordinates. A change of sprite takes
   effect immediately, including when a creature leaves a square. */
enum { SIGHT_MS=200 };
typedef struct {unsigned last; int amount,direction;} SightFade;
static SightFade sight[H][W];
static int sight_fading;
static void reset_sight(void){
 memset(sight,0,sizeof sight);
 sight_fading=0;
}
static void update_sight(int x,int y,unsigned ms,int animated){
 SightFade *f=&sight[y][x];
 int tag=oracle.terrain_sight[y][x],id=frame[y][x].id;
 int kind=field[y][x].kind;
 int target=tag<0?SIGHT_MS:0;
 if(frame[y][x].hero||kind==FX_ITEM||kind==FX_BACKDROP){
  /* A visible foreground is always clear. Its replacement floor may fade. */
  *f=(SightFade){ms,0,-1};
 }else if(id<=0||(tag!=id&&tag!=-id)){
  *f=(SightFade){0,0,0};
 }else{
  /* Advance the previous transition first, so a quick return reverses
     smoothly. Unsigned subtraction handles a wrapping Windows clock. */
  unsigned elapsed=ms-f->last;
  if(!animated||!f->direction)f->amount=target;
  else if(elapsed>=SIGHT_MS)f->amount=f->direction>0?SIGHT_MS:0;
  else f->amount=clamp(f->amount+f->direction*(int)elapsed,0,SIGHT_MS);
  f->last=ms;f->direction=target?1:-1;
  if(f->amount!=target)sight_fading=1;
 }
}
static int wave(int phase){
 static const int table[]={
  0,6,12,19,24,30,36,41,45,49,53,56,59,61,63,64,
  64,64,63,61,59,56,53,49,45,41,36,30,24,19,12,6
 };
 return (phase&32)?-table[phase&31]:table[phase&31];
}
static int light_seed(int x,int y){
 /* Stable across panning, redraws and changes of tile size. */
 return (x*43+y*79+x*y*7+(x^y)*11)&127;
}
static int transmits(int x,int y){
 int kind=field[y][x].kind;
 return kind==FX_FLOOR||kind==FX_ICE||kind==FX_LAVA||kind==FX_BACKDROP||kind==FX_ITEM;
}
/* Grid traversal between cell centers. Check both edges at a diagonal
   crossing, so a closed corner cannot pass a beam. A wall can receive
   illumination on its face but never transmit it. Endpoints are in bounds. */
static int clear_ray(int x,int y,int tx,int ty){
 int dx=abs(tx-x),dy=abs(ty-y),ix=0,iy=0;
 int sx=tx>x?1:-1,sy=ty>y?1:-1;
 while(ix<dx||iy<dy){
  int a=(2*ix+1)*dy,b=(2*iy+1)*dx;
  if(a==b&&(!transmits(x+sx,y)||!transmits(x,y+sy))){
   /* Soften the lit face of a continuous wall. No ray goes beyond it. */
   if(x+sx==tx&&y+sy==ty&&field[ty][tx].kind==FX_WALL&&
      (transmits(x+sx,y)||transmits(x,y+sy)))return 1;
   return 0;
  }
  if(a<=b){x+=sx;ix++;}
  if(b<=a){y+=sy;iy++;}
  if((x!=tx||y!=ty)&&!transmits(x,y))return 0;
 }
 return 1;
}
/* Nine samples per tile. Take the strongest contribution per channel
   so a lake of lava cannot turn the entire room white. */
static void illuminate(int x,int y,int radius,DWORD rgb,int power){
 int range=(radius+7)/16,r2=radius*radius;
 int red=((rgb>>16)&255)*power/256,green=((rgb>>8)&255)*power/256,blue=(rgb&255)*power/256;
 int i,j,k,l;
 for(j=max(0,y-range);j<=min(H-1,y+range);j++)
 for(i=max(0,x-range);i<=min(W-1,x+range);i++){
  LightPatch *p=&field[j][i];
  int u=(i-x)*16-8,v=(j-y)*16-8;
  /* The two liquid surfaces have their own shading. */
  if(!p->kind||p->kind==FX_LAVA||p->kind==FX_WATER||!clear_ray(x,y,i,j))continue;
  for(l=0;l<3;l++)for(k=0;k<3;k++){
   int a=u+8*k,b=v+8*l,f=r2-a*a-b*b;
   Radiance *s=&p->node[l][k];
   if(f<=0)continue;
   f=256*f/r2;f=f*f/256;
   s->r=max(s->r,red*f/256);
   s->g=max(s->g,green*f/256);
   s->b=max(s->b,blue*f/256);
   p->lit=1;
  }
 }
}
/* Local particles are rebuilt from time every frame. A spark can drift
   onto a visible adjacent floor. Never paint over a sprite or a wall. */
static void mote(int x,int y,int dx,int dy,DWORD ink,int strength){
 int a=x*16+dx,b=y*16+dy,i,j;
 LightPatch *p;Mote *d;
 if(strength<=0||(unsigned)a>=W*16||(unsigned)b>=H*16)return;
 i=a/16;j=b/16;p=&field[j][i];
 if(!p->kind||p->count>=(int)(sizeof p->dots/sizeof *p->dots))return;
 if((x!=i||y!=j)&&(p->kind!=FX_FLOOR||!clear_ray(x,y,i,j)))return;
 d=&p->dots[p->count++];d->pixel=(b%16)*16+a%16;d->ink=ink;d->alpha=min(255,strength);
}
static void spark(int x,int y,int a,int b,DWORD core,DWORD rim,int t){
 mote(x,y,a,b,core,t);
 if(t>72){
  int s=(t-72)*3/4;
  mote(x,y,a-1,b,rim,s);mote(x,y,a+1,b,rim,s);
  mote(x,y,a,b-1,rim,s);mote(x,y,a,b+1,rim,s);
 }
}
static void particles(int x,int y,int kind,int time,int seed){
 int i,a,b,t,s;
 switch(kind){
 case FX_LAVA:case FX_FLAME:
  if(kind==FX_FLAME){
   /* A bright core with three independently leaning tongues. */
   for(i=0;i<3;i++){
    int j,height=4+(64+wave(3*time+seed+21*i))/23;
    for(j=0;j<height;j++){
     a=4+4*i+wave(3*time+seed+20*i+j*3)*j/200;
     b=6-j;
     mote(x,y,a,b, j<4?0xffe867:0xff6e13,240-15*j);
     mote(x,y,a+1,b,0xff9f1c,178-16*j);
    }
   }
  }
  for(i=0;i<(kind==FX_FLAME?5:3);i++){
   t=(time+seed+i*11)&31;
   a=2+(seed+i*7)%12+wave(t*2+seed+i*23)/19;
   b=(kind==FX_FLAME?7:13)-t*(16+(seed+i*3)%13)/32;
   s=min(245,min(t*63,(32-t)*15));
   mote(x,y,a,b+1,0xff5822,s*2/3);
   spark(x,y,a,b,t<13?0xfff6a1:0xffac43,0xff6c24,s);
  }
  if(kind==FX_LAVA){
   t=(time+seed)&31;a=4+seed%8;b=4+(seed/5)%8;
   if(t<12){
    int r=1+t/5;
    mote(x,y,a-r,b,0xffba3c,220-t*12);mote(x,y,a+r,b,0xffba3c,220-t*12);
    mote(x,y,a,b-1,0xffeb87,255-t*19);mote(x,y,a,b+1,0xff7611,240-t*13);
   }
  }
  break;
 case FX_FOUNTAIN:
  for(i=0;i<6;i++){
   t=(time+seed+5*i)&15;
   a=(i&1)?8+t*7/16:7-t*7/16;
   b=3+(t*t*40-480*t)/256;
   mote(x,y,a,b-1,0x7dfaff,115);
   mote(x,y,a,b,0xe1ffff,235);
   if(t>=12)mote(x,y,(i&1)?13:2,11,0xc0fffe,200);
  }
  spark(x,y,3+(seed/3)%10,10,0xffffff,0x6affff,150+wave(time*3));
  break;
 case FX_PORTAL:
  /* A second, tilted orbit around the portal. */
  for(i=0;i<12;i++){
   t=time+seed+i*64/12;
   a=8+wave(t)*13/64;
   b=7+wave(t+16)*10/64+wave(t)/19;
   s=120+wave(t+time*2);
   mote(x,y,a,b,0xf3a9ff,s);
   if(i%4==0){
    mote(x,y,a+1,b,0xe494ff,s);
    mote(x,y,a,b-1,0xfcceff,s);
   }
  }
  /* Opposing stars chase one another on the rim. */
  for(i=0;i<2;i++){
   int j;
   for(j=3;j>=0;j--){
    t=2*time+seed+32*i-j*2;
    a=8+wave(t)*9/64;b=7+wave(t+16)*8/64;
    if(j)mote(x,y,a,b,0xda78ff,221-j*50);
    else spark(x,y,a,b,0xfffaff,0xeb9cff,255);
   }
  }
  for(i=0;i<4;i++){
   t=(time+seed+16*i)&63;
   a=8+wave(t+seed+i*9)*(t+32)/470;
   b=11-t*23/64;
   spark(x,y,a,b,0xf3caff,0xd275ff,4*min(2*t,126-2*t));
  }
  break;
 case FX_ALTAR:
  for(i=0;i<4;i++){
   t=(time+seed+16*i)&63;
   a=2+(i*11+seed)%12+wave(time+i*18)/34;b=9-t/3;
   spark(x,y,a,b,0xfffac2,0xffc953,4*min(2*t,126-2*t));
  }
  break;
 case FX_WATER:case FX_ICE:
  t=(time+seed)&63;
  if(t<24){
   a=3+seed%8+(kind==FX_WATER?t/6:0);b=2+(seed*7)%12;
   if(kind==FX_WATER)mote(x,y,a-2,b,0xafffff,14*min(t,24-t));
   spark(x,y,a,b,0xffffff,0xa2f7ff,20*min(t,24-t));
  }
  break;
 case FX_MIST:
  for(i=0;i<3;i++){
   t=(time+seed+i*19)&63;
   mote(x,y,t/4,4+4*i+wave(t+i*9)/32,0xdec5ff,6*min(t,64-t));
  }
  break;
 }
}
/* Rebuild from the current view and SLEX's own map memory. No effects
   survive a cleared map or a change of glyph. */
static void prepare_light(int n,unsigned ms){
 int x,y,t,seed,kind,i,terrain=0,mode=light_setting(),animated=mode==LIGHT_FULL;
 light_active=sight_fading=0;
 if(mode==LIGHT_OFF||!oracle.valid){reset_sight();return;}
 memset(field,0,sizeof field);
 light_tick=animated?(int)((ms/50u)&127):0;
 for(y=0;y<H;y++)for(x=0;x<W;x++){
  OracleLight a=oracle.light[y][x];
  if(a.kind>FX_NONE&&a.kind<FX_COUNT&&a.tile>0&&a.tile==frame[y][x].id&&!frame[y][x].hero){
   field[y][x].kind=a.kind;terrain++;
  }
  else if(oracle.backdrop[y][x]>0&&oracle.backdrop[y][x]==frame[y][x].id)
   field[y][x].kind=FX_ITEM;
 }
 for(i=0;i<oracle.count;i++){
  const OracleMonster *m=oracle.monsters+i;
  if((unsigned)m->x<W&&(unsigned)m->y<H&&m->uid&&m->tile>0&&
     frame[m->y][m->x].id==m->tile)field[m->y][m->x].kind=FX_BACKDROP;
 }
 if(frame[py][px].hero&&frame[py][px].id==HERO_TILE)field[py][px].kind=FX_BACKDROP;
 for(y=0;y<H;y++)for(x=0;x<W;x++)update_sight(x,y,ms,animated);
 if(!terrain)return;
 for(y=0;y<H;y++)for(x=0;x<W;x++){
  kind=field[y][x].kind;
  /* A black corridor tint (1 + CLR_BLACK) emits no light. */
  if(kind==FX_FLOOR&&n>=16&&(frame[y][x].flags>>16)!=1){
   int tile=frame[y][x].id;
   /* Lit passages use P for the background and O for the flecks. */
   if(tile==tileTerrain[TILED_S_corr])field[y][x].fleck='P';
   else if(tile==tileTerrain[TILED_S_litcorr])field[y][x].fleck='O';
   else if(tile==ROOM_FLOOR_ID)field[y][x].fleck='P';
   else if(tile==tileTerrain[TILED_S_darkroom])field[y][x].fleck='M';
   if(field[y][x].fleck)light_active=1;
  }
  if(kind<FX_LAVA||kind>=FX_COUNT)continue;
  seed=light_seed(x,y);
  t=light_tick+seed;
  switch(kind){
  case FX_LAVA:case FX_FLAME:
   illuminate(x,y,kind==FX_LAVA?51:46,0xff6012,219+wave(3*t)/3+wave(7*t)/5);break;
  case FX_PORTAL:illuminate(x,y,58,0xb34dff,211+wave(t)*2/3);break;
  case FX_FOUNTAIN:illuminate(x,y,46,0x25dcff,178+wave(2*t)/3);break;
  case FX_ALTAR:illuminate(x,y,45,0xffbd53,169+wave(t)/2);break;
  case FX_MIST:illuminate(x,y,29,0x864eff,106+wave(t)/3);break;
  case FX_WATER:illuminate(x,y,26,0x009fff,112+wave(2*t)/4);break;
  }
  if(animated&&n>=16)particles(x,y,kind,light_tick,seed);
  light_active=1;
 }
 /* Only a carried light that SLEX marks as lit casts light from the hero. */
 if(oracle.lit_tool&&frame[py][px].hero&&frame[py][px].id==HERO_TILE){
  illuminate(px,py,66,0xff893b,181+wave(light_tick*3)/4+wave(light_tick*7)/6);
  light_active=1;
 }
 /* Sparse drifting dust inside the brightest pools of light. */
 if(light_active&&animated&&n>=16)
  for(y=0;y<H;y++)for(x=0;x<W;x++){
   const LightPatch *p=&field[y][x];
   const Radiance *a=&p->node[1][1];
   if(p->kind!=FX_FLOOR||!p->lit||max(a->r,max(a->g,a->b))<68)continue;
   seed=light_seed(x,y);
   if(seed%3)continue;
   t=(light_tick+seed)&63;
   mote(x,y,8+wave(t+seed)/11,15-t/4,a->b>a->r?0xb2faff:0xffedb2,min(t,64-t)*5);
  }
}
static DWORD ink_mix(DWORD a,DWORD b,int t){
 int f=256-t;
 return ((((a&0xff00ff)*f+(b&0xff00ff)*t)>>8)&0xff00ff)|
        ((((a&0x00ff00)*f+(b&0x00ff00)*t)>>8)&0x00ff00);
}
/* Screen blend keeps even a deep blue halo from darkening the floor. */
static DWORD fleck_light(DWORD base,DWORD color,int power){
 int r=(base>>16)&255,g=(base>>8)&255,b=base&255;
 r+=(255-r)*((color>>16)&255)*power/65536;
 g+=(255-g)*((color>>8)&255)*power/65536;
 b+=(255-b)*(color&255)*power/65536;
 return (r<<16)|(g<<8)|b;
}
/* Soft local emission, clipped so a fleck never paints a neighboring
   object or spills across the edge of the explored map. */
static void bloom(DWORD *out,int u,int v,int radius,DWORD hue,int power){
 int a,b,r2=radius*radius;
 for(b=max(0,v-radius+1);b<=min(15,v+radius-1);b++)
 for(a=max(0,u-radius+1);a<=min(15,u+radius-1);a++){
  int f=r2-(a-u)*(a-u)-(b-v)*(b-v),j=b*16+a;
  if(f>0)out[j]=fleck_light(out[j],hue,power*f*f/(r2*r2));
 }
}
static void floor_glow(DWORD *out,const DWORD *src,int tile,int fleck,int x0,int y0){
 int room=tile==ROOM_FLOOR_ID||tile==tileTerrain[TILED_S_darkroom];
 int i,k=0,moving=light_setting()==LIGHT_FULL;
 /* Scramble adjacent phases so long floors do not flash in stripes. */
 unsigned h=(unsigned)(y0*W+x0)*2654435761u;
 int seed=(int)((h^(h>>16))&127);
 int first=room?8*16+7:0,end=room?first+1:256;
 for(i=first;i<end;i++)if(artwork[tile][i]==fleck){
  int u=i%16,v=i/16,phase,pulse,power;
  DWORD hue,core;
  /* The three adjacent room pixels form one light. Corridor flecks
     are separate and take their hue from SLEX's shaded tile. */
  phase=(light_tick+seed+19*k++)&127;
  pulse=moving?64+wave(phase)/2+wave(phase*3+seed)/4+wave(phase*7)/6:64;
  hue=room?0x51caff:src[i];
  power=22+pulse*pulse/96;
  if(fleck=='M')power/=2;
  core=ink_mix(hue,0xffffff,42+pulse);
  bloom(out,u,v,room?6:4,hue,power);
  out[i]=ink_mix(out[i],core,room?96+pulse:216);
  /* A mote eases away from the floor, brightens, then fades. Split
     its light between two rows for subpixel travel at normal zoom. */
  if(moving&&v>=6&&(room||((u+v+seed)&1)==0)&&phase<32){
   int h=phase*5/2,alpha=15*min(phase,32-phase);
   int x=u+wave(phase+seed)*phase/900,y=v-1-h/16;
   int rise=alpha*(h%16)/16;
   bloom(out,x,y,3,core,alpha/3);
   if((unsigned)x<16){
    out[y*16+x]=fleck_light(out[y*16+x],core,alpha-rise);
    out[(y-1)*16+x]=fleck_light(out[(y-1)*16+x],core,rise);
   }
  }
 }
}
/* Bilinear interpolation on each 8x8 quadrant, sampled at pixel centers. */
static DWORD reflected(const LightPatch *p,int x,int y,DWORD base){
 const Radiance *a=&p->node[y/8][x/8],*b=&p->node[y/8+1][x/8];
 int u=(x%8)*2+1,v=(y%8)*2+1,s=16-u,t=16-v;
 int peak,r,g,blue,factor;
#define LIGHT_SAMPLE(c) (((a[0].c*s+a[1].c*u)*t+(b[0].c*s+b[1].c*u)*v)/256)
 r=LIGHT_SAMPLE(r);g=LIGHT_SAMPLE(g);blue=LIGHT_SAMPLE(b);
#undef LIGHT_SAMPLE
 peak=max(r,max(g,blue));
 if(!peak||!base)return base;
 /* Preserve outlines and highlights. Strongly tinted light replaces
    some ambient color instead of adding a white wash. */
 factor=256-peak*3/4;
 r=((base>>16)&255)*factor/256+r;
 g=((base>>8)&255)*factor/256+g;
 blue=(base&255)*factor/256+blue;
 return (min(255,r)<<16)|(min(255,g)<<8)|min(255,blue);
}
/* M is the matte used by the catalog. Never relight the actual figure,
   a weapon, or a shield. Equipment is composited at twice native size. */
static const DWORD *lit_equipment(int x,int y,const DWORD *src){
 static DWORD out[1024];
 const LightPatch *p=&field[y][x];
 int i;
 if(!light_active||!p->lit||p->kind!=FX_BACKDROP)return src;
 for(i=0;i<1024;i++)
  out[i]=src[i]==pal['M'-'A']?reflected(p,(i%32)/2,i/64,src[i]):src[i];
 return out;
}
static const DWORD *light_surface(int x,int y,const DWORD *src){
 static DWORD out[256];
 const LightPatch *p=&field[y][x];
 int i,seed=light_seed(x,y),t=light_tick,kind=p->kind;
 if(!light_active||!kind||(!p->lit&&!p->count&&!p->fleck&&(kind<=FX_WALL||kind>=FX_COUNT)))return src;
 for(i=0;i<256;i++){
  DWORD base=src[i],c=base;
  int u=i%16,v=i/16;
  if(kind==FX_BACKDROP&&base!=pal['M'-'A']){out[i]=base;continue;}
  if(p->lit)c=reflected(p,u,v,base);
  if(kind==FX_ITEM&&base!=pal['M'-'A'])c=ink_mix(base,c,112);
  switch(kind){
  case FX_LAVA:{
   int heat=wave(t*2+seed+u*4+v*3)+wave(t*3+v*7-u*2);
   if(base==0x941b34)c=ink_mix(0x831939,0xff5c0c,122+heat*3/4);
   else c=ink_mix(base,0xfff6a1,99+heat*3/4);
   break;
  }
  case FX_ALTAR:
   if(base!=pal['M'-'A'])c=base;
   break;
  case FX_FLAME:
   if(base!=pal['M'-'A'])c=base;
   if(base==0xff0000||base==0xff6c00||base==0xffff00)
    c=ink_mix(base,0xfff785,110+wave(t*4+seed+u*3+v*4));
   break;
  case FX_WATER:{
   int ripples=wave(2*t+u*3+v*7+seed)+wave(t*3+v*13-u*2);
   c=ink_mix(base,0x083565,95-ripples/2);
   if(ripples>42)c=ink_mix(c,0x98fff8,(ripples-42)*2);
   break;
  }
  case FX_ICE:
   if(wave(t+u+v+seed)>52)c=ink_mix(c,0xf5ffff,80);
   break;
  case FX_PORTAL:
   if(base!=pal['M'-'A'])c=base;
   if(base==0x9850ee||base==0xfc79ae||base==0x542078)
    c=ink_mix(base,0xffc1ff,112+wave(seed+2*t+4*v-2*u));
   break;
  case FX_FOUNTAIN:
   if(base!=pal['M'-'A'])c=base;
   if(base==0x35ebca||base==0x00b6ff||base==0xbaf5ff)
    c=ink_mix(base,0xcfffff,109+wave(4*t+seed-6*v));
   break;
  case FX_MIST:
   c=ink_mix(c,0xb87bff,68+wave(t+v*5-u*4+seed));break;
  }
  out[i]=c;
 }
 if(p->fleck)floor_glow(out,src,frame[y][x].id,p->fleck,x,y);
 for(i=0;i<p->count;i++){
  Mote d=p->dots[i];
  out[d.pixel]=ink_mix(out[d.pixel],d.ink,d.alpha);
 }
 return out;
}
/* Grade the completed terrain, including its reflections and particles.
   Keep 70% of luminance with a small shift towards neutral gray. */
static const DWORD *lit_tile(int x,int y,const DWORD *src){
 static DWORD out[256];
 const DWORD *lit=light_surface(x,y,src);
 int amount=sight[y][x].amount,i,weight;
 if(!amount)return lit;
 weight=amount*256/SIGHT_MS;
 for(i=0;i<256;i++){
  DWORD c=lit[i];
  int r=(c>>16)&255,g=(c>>8)&255,b=c&255;
  int gray=(54*r+183*g+19*b+128)>>8;
  int neutral=13*gray+50;
  r=(57*r+neutral)/100;g=(57*g+neutral)/100;b=(57*b+neutral)/100;
  out[i]=ink_mix(c,(r<<16)|(g<<8)|b,weight);
 }
 return out;
}
