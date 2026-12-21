/* Input: the same 16x16 palette indices used by the map. Coordinates use
   pixel centers. Rotate about an item's grip, never its bounding-box center. */
#include <math.h>
#include <string.h>
enum {GRIP_EMPTY, GRIP_BLADE, GRIP_KNIFE, GRIP_AXE, GRIP_POLE, GRIP_CLUB, GRIP_BOW, GRIP_SHIELD, GRIP_BUCKLER, GRIP_TOOL, GRIP_HAMMER, GRIP_FORK, GRIP_SHORT, GRIP_STAFF, GRIP_PICK, GRIP_CROSSBOW, GRIP_LIGHT, GRIP_FLAIL, GRIP_TWO=32};
typedef struct {int x0,y0,x1,y1;} Extent;
static Extent bounds(const char *p){
 int i;
 Extent b={16,16,-1,-1};
 for(i=0;i<256;i++)if(p[i]!='M'){
  int x=i%16,y=i/16;
  if(x<b.x0)b.x0=x;
  if(x>b.x1)b.x1=x;
  if(y<b.y0)b.y0=y;
  if(y>b.y1)b.y1=y;
 }
 return b;
}
/* Exclude detached artifact emblems from equipped copies. A component is
   removable only if small, isolated and in a corner. Keep links, thrown
   items, individual prongs, and small hand props intact. */
static void clean_grip(char *out,const char *p){
 unsigned char seen[256]={0};
 int start;
 memcpy(out,p,256);
 for(start=0;start<256;start++){
  int pending[256],count=1,pos,near_corner=1;
  if(p[start]=='M'||seen[start])continue;
  pending[0]=start;seen[start]=1;
  for(pos=0;pos<count;pos++){
   int k=pending[pos],x=k%16,y=k/16,u,v;
   if((x>=6&&x<10)||(y>=6&&y<10))near_corner=0;
   for(v=y-1;v<=y+1;v++)for(u=x-1;u<=x+1;u++){
    int j=v*16+u;
    if(u<0||u>=16||v<0||v>=16||seen[j]||p[j]=='M')continue;
    pending[count++]=j;seen[j]=1;
   }
  }
  if(near_corner&&count<=24)for(pos=0;pos<count;pos++)out[pending[pos]]='M';
 }
}
static int two_hand_pose(int kind){
 int shape=kind&~GRIP_TWO;
 return (kind&GRIP_TWO) && shape && shape!=GRIP_BOW && shape!=GRIP_CROSSBOW &&
         shape!=GRIP_SHIELD && shape!=GRIP_BUCKLER && shape!=GRIP_TOOL;
}
static int held(char *out,const char *p,int kind){
 int both=two_hand_pose(kind);
 kind&=~GRIP_TWO;
 int i,j;
 if(!kind||!p)return 0;
 /* Face the flail head outward and the bowstring inward. Mirror the held
    copy before measuring bounds, so the string lines up with the hand. */
 char facing[256],cleaned[256];
 if(kind!=GRIP_TOOL&&kind!=GRIP_FLAIL&&kind!=GRIP_LIGHT){
  clean_grip(cleaned,p);
  if(bounds(cleaned).x1>=0)p=cleaned;
 }
 if(kind==GRIP_FLAIL||kind==GRIP_BOW||kind==GRIP_CROSSBOW){
  for(i=0;i<256;i++)facing[i]=p[i^15];
  p=facing;
 }
 Extent b=bounds(p);
 if(b.x1<0)return 0;
 double w=b.x1-b.x0+1,h=b.y1-b.y0+1;
 double x=8.25,y=20.25,u=.20,v=.80,angle=-58,len=20;
 int shield=kind==GRIP_SHIELD||kind==GRIP_BUCKLER;
 switch(kind){
 case GRIP_SHORT:len=16;break;
 case GRIP_KNIFE:len=14;angle=-58;break;
 case GRIP_AXE:u=.21;v=.88;angle=-34;len=16;break;
 case GRIP_HAMMER:u=.18;v=.88;angle=-46;len=16;break;
 case GRIP_PICK:angle=-42;len=16;break;
 case GRIP_CLUB:angle=-53;len=17;break;
 case GRIP_POLE:len=26;u=.34;v=.66;angle=-57;break;
 case GRIP_FORK:len=24;u=.31;v=.69;angle=-50;break;
 case GRIP_STAFF:len=23;u=.33;v=.67;angle=-59;break;
 case GRIP_FLAIL:u=.8;v=.80;angle=26;len=17;break;
 case GRIP_BOW:angle=0;u=.90;v=.5;x=8.5;y=19;len=13;break;
 case GRIP_CROSSBOW:angle=0;u=.65;v=.54;len=11;break;
 case GRIP_LIGHT:u=.50;v=.78;angle=-16;len=12;break;
 case GRIP_TOOL:angle=0;u=.5;v=.5;len=9;break;
 case GRIP_SHIELD:case GRIP_BUCKLER:x=23.5;y=22.5;u=v=.5;angle=0;len=kind==GRIP_BUCKLER?11:13;break;
 }
 /* Keep the hand on a painted part of the handle. Emblem and
    pommel extents are not reliable anchors on an artifact. */
 if(both){
  x=10.5;y=19.5;
  angle=kind==GRIP_FLAIL?16:kind==GRIP_AXE?-61:-72;
  len=kind==GRIP_FLAIL?19:25;
 }
 double ax=b.x0+u*w,ay=b.y0+v*h,rad=angle*0.01745329251994;
 double c=cos(rad),s=sin(rad),extent=0,fit=100;
 if(!shield && kind!=GRIP_BOW && kind!=GRIP_CROSSBOW){
  double distance=1e9;
  double target_x=ax,target_y=ay;
  for(i=0;i<256;i++)if(p[i]!='M'){
   double dx=i%16+.5-target_x,dy=i/16+.5-target_y;
   double score=dx*dx+dy*dy+(p[i]=='A'?2:0);
   if(score<distance){distance=score;ax=i%16+.5;ay=i/16+.5;}
  }
 }
 for(i=0;i<256;i++)if(p[i]!='M'){
  double dx=i%16+.5-ax,dy=i/16+.5-ay;
  double rx=c*dx-s*dy,ry=s*dx+c*dy;
  double fx=rx<0?(x-1)/(-rx+.51):(31-x)/(rx+.51);
  double fy=ry<0?(y-1)/(-ry+.51):(31-y)/(ry+.51);
  fit=fmin(fit,fmin(fx,fy));
  extent=fmax(extent,hypot(dx,dy)+.5);
 }
 double scale=fmin(fit,len/(shield||angle==0?fmax(w,h):extent/(v>.55?v:.75)));
 int n=0;
 for(j=1;j<31;j++)for(i=1;i<31;i++){
  double dx=(i+.5-x)/scale,dy=(j+.5-y)/scale;
  int xx=(int)floor(ax+c*dx+s*dy),yy=(int)floor(ay-s*dx+c*dy);
  if(xx<0||xx>15||yy<0||yy>15)continue;
  char q=p[16*yy+xx];if(q=='M')continue;
  if(j<16 && i>=10 && i<=23)continue;
  out[32*j+i]=q;n++;
 }
 return n;
}
static void gauntlet(char *out,int x,int y){
 int i,j;
 for(j=-1;j<=1;j++)for(i=-1;i<=1;i++)
  if(i*j!=1)out[(y+j)*32+x+i]=(j==1?'J':i==1?'K':'L');
}
static void compose(char *out,const char *hero,const char *weapon,int wk,const char *shield,int sk){
 int i,j;
 if(!weapon)wk=0;
 if((wk&~GRIP_TWO)==GRIP_SHIELD||(wk&~GRIP_TWO)==GRIP_BUCKLER)wk=GRIP_TOOL;
 if(shield)wk&=~GRIP_TWO;
 int both=two_hand_pose(wk);
 for(j=0;j<32;j++)for(i=0;i<32;i++){
  out[32*j+i]=hero[(j/2)*16+i/2];
 }
 if(both){
  /* Bend the far forearm across the breastplate to the pommel.
     Cover the unarmed hand only while a second hand is in use. */
  for(j=16;j<24;j++)for(i=22;i<30;i++)out[32*j+i]='M';
  for(j=18;j<23;j++)for(i=4;i<10;i++)out[j*32+i]=(i<6?'M':i==6?'A':j<21?'P':'V');
  out[16*32+22]='A';out[16*32+23]='A';
  static const char sleeve[][14]={"       AAXPA","      APXWVA","     AAPVVA","   AAZWVVA","  APWVVA"," AVVRA"," AAAA"};
  for(j=0;j<7;j++)for(i=0;sleeve[j][i];i++)
   if(sleeve[j][i]!=' ')out[32*(17+j)+13+i]=sleeve[j][i];
 }
 int count=held(out,weapon,wk);
 if(count){
  if(both){
   /* Continue the leather grip under the second gauntlet. */
   for(j=0;j<8;j++){
    int x=10+(j*2+1)/3,y=19+j;
    out[y*32+x-1]='A';out[y*32+x]=j==7?'X':'J';out[y*32+x+1]='A';
   }
   gauntlet(out,10,19);
   gauntlet(out,13,23);
  }else gauntlet(out,8,20);
 }
 held(out,shield,sk);
}
