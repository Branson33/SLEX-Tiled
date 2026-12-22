/* Pixel coordinates are anchored in the dungeon. Neighboring tiles share
   the same current even while panning. Only published surfaces shape a rim. */
enum { BANK_W=1,BANK_E=2,BANK_N=4,BANK_S=8 };
static int banks(int x,int y,int kind){
 return ((x==0||field[y][x-1].kind!=kind)?BANK_W:0)|
        ((x==W-1||field[y][x+1].kind!=kind)?BANK_E:0)|
        ((y==0||field[y-1][x].kind!=kind)?BANK_N:0)|
        ((y==H-1||field[y+1][x].kind!=kind)?BANK_S:0);
}
static int at_bank(int u,int v,int sides){
 return (!u&&(sides&BANK_W))||(u==15&&(sides&BANK_E))||
        (!v&&(sides&BANK_N))||(v==15&&(sides&BANK_S));
}
static DWORD current_pixel(DWORD base,DWORD material,int x,int y,int t,int edge){
 /* The pool has a green bed, the open water a blue one. Retain the
    embedded crystals and the crests drawn on the original sprite. */
 int pool=material==pal['V'-'A'];
 int crystal=material==pal['B'-'A'];
 int swell=wave(2*x+3*y-t)+wave(x-4*y+2*t);
 int drift=wave(x-2*t+y*2)/12+wave(y*4+t)/16;
 int crest=wave(11*y+2*x+drift+2*t)+wave(4*x-7*y-t);
 int shine=wave(5*x+3*y+t+drift);
 DWORD c;
 if(crystal&&base!=material)
  return ink_mix(base,0xeeffff,max(0,shine-30)*4);
 c=ink_mix(pool?0x073e55:0x0c265e,crystal?0x17bbe2:pool?0x14b7b1:0x1468ce,
           125+swell/2+crest/4);
 if(base!=material)c=ink_mix(c,pool?0x67f3e5:0x70caff,clamp(65+shine,12,114));
 if(crest>56)c=ink_mix(c,pool?0x49edd9:0x4dbfee,2*(crest-56));
 if(crest>98&&shine>0)c=ink_mix(c,0xe4ffff,clamp((crest-98)*5+shine,0,200));
 if(edge)c=ink_mix(c,0x09263b,70);
 return c;
}
static DWORD magma_pixel(DWORD base,int x,int y,int t,int edge){
 /* Slow-moving islands of cooled crust, with narrow amber fissures. */
 int bend=wave(3*y+x-2*t)/9+wave(x*4+y+t)/11;
 int hot=wave(4*x+2*y+bend-t)+wave(5*y-2*x+2*t-bend);
 int vein=wave(x*7+y*4+2*t+bend);
 int heat=clamp(104+hot*3/4+vein/2+(base==pal['Y'-'A']?0:49)-(edge?42:0),0,255);
 DWORD c;
 if(heat<75)c=ink_mix(0x43172c,0xac2432,heat*3);
 else if(heat<163)c=ink_mix(0xac2432,0xff6413,(heat-75)*256/88);
 else c=ink_mix(0xff6413,0xffde57,(heat-163)*256/92);
 if(base==pal['H'-'A'])c=ink_mix(c,0xffeb91,96+vein);
 if(edge)c=ink_mix(c,0x31132b,82);
 return c;
}
static DWORD frost_pixel(DWORD base,DWORD lit,int x,int y,int t,int edge){
 int gleam=wave(2*x+3*y-2*t+wave(3*y+x+t)/13);
 int under=wave(3*x-2*y+t);
 DWORD c=ink_mix(lit,0x42779e,clamp(46-under/2,0,112));
 if(base==pal['P'-'A'])c=ink_mix(c,0x81d2ef,76+under);
 else c=ink_mix(c,0xc8fbff,122);
 if(gleam>42)c=ink_mix(c,0xffffff,(gleam-42)*(base==pal['P'-'A']?4:8));
 if(edge)c=ink_mix(c,0xdffaff,76);
 return c;
}
static DWORD fountain_pixel(DWORD base,DWORD lit,int u,int v,int phase){
 if(base==pal['B'-'A']||base==pal['W'-'A']||base==pal['Z'-'A']||base==pal['E'-'A']){
  /* Run down the two curved spouts, then ripple out from the bowl. */
  int offset=abs(2*u-15);
  int stream=v<10?6*v+offset*2:4*offset+10*(v-10);
  int sheen=wave(4*phase-stream);
  DWORD c=ink_mix(base,0x009bc5,80-sheen);
  return ink_mix(c,0xe7ffff,84+sheen+max(0,sheen-40)*3);
 }
 return base==pal['M'-'A']?lit:base;
}
/* A directional bevel follows the actual masonry in the sprite. Read
   the light gradient across this tile and leave mortar and ink intact. */
static int radiance_peak(const Radiance *a){
 return max(a->r,max(a->g,a->b));
}
static void wall_light(const LightPatch *p,const DWORD *src,DWORD *out){
 int dx=radiance_peak(&p->node[1][2])-radiance_peak(&p->node[1][0]);
 int dy=radiance_peak(&p->node[2][1])-radiance_peak(&p->node[0][1]);
 int i;
 for(i=0;i<256;i++){
  int u=i%16,v=i/16,face=0,shade=0;
  DWORD base=src[i],lit=out[i];
  if(!base||base==lit)continue;
  if(u>0&&!src[i-1]){face=max(face,-dx);shade=max(shade,dx);}
  if(u<15&&!src[i+1]){face=max(face,dx);shade=max(shade,-dx);}
  if(v>0&&!src[i-16]){face=max(face,-dy);shade=max(shade,dy);}
  if(v<15&&!src[i+16]){face=max(face,dy);shade=max(shade,-dy);}
  if(face>0){
   /* A narrow hot lip on the side nearest the emitter. */
   out[i]=fleck_light(ink_mix(base,lit,min(256,160+face)),lit,min(190,face*2));
  }else{
   int factor=base==pal['R'-'A']?88:142;
   out[i]=ink_mix(base,lit,max(36,factor-shade));
  }
 }
}
