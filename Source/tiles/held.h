/* Input: the same 16x16 palette indices used by the map. Coordinates use
   pixel centers. Rotate about an item's grip, never its bounding-box center. */
#include <math.h>
enum {GRIP_EMPTY, GRIP_BLADE, GRIP_KNIFE, GRIP_AXE, GRIP_POLE, GRIP_CLUB, GRIP_BOW, GRIP_SHIELD, GRIP_BUCKLER, GRIP_TOOL, GRIP_HAMMER, GRIP_FORK, GRIP_SHORT, GRIP_STAFF, GRIP_PICK, GRIP_CROSSBOW, GRIP_LIGHT, GRIP_FLAIL};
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
static int held(char *out,const char *p,int kind){
 int i,j;
 if(!kind||!p)return 0;
 /* Face the flail head outward and the bowstring inward. Mirror the held
    copy before measuring bounds, so the string lines up with the hand. */
 char facing[256];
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
 case GRIP_SHIELD:case GRIP_BUCKLER:x=24;y=21;u=v=.5;angle=0;len=kind==GRIP_BUCKLER?11:14;break;
 }
 double ax=b.x0+u*w,ay=b.y0+v*h,rad=angle*0.01745329251994;
 double c=cos(rad),s=sin(rad),extent=0,fit=100;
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
  if(!shield && i>=12 && j<14)continue;
  out[32*j+i]=q;n++;
 }
 return n;
}
static void compose(char *out,const char *hero,const char *weapon,int wk,const char *shield,int sk){
 int i,j;
 for(j=0;j<32;j++)for(i=0;i<32;i++){
  int x=i/2,y=j/2;
  char a=hero[y*16+x];
  /* Remove the stock hero's offset black shadow before fitting. */
  if(a=='A'&&(x>=12||(x>=10&&y>=11)))a='M';
  out[32*j+i]=a;
 }
 if(held(out,weapon,wk)){
  int x,y;
  for(y=19;y<=21;y++)for(x=7;x<=9;x++)
   if((y!=19||x!=7)&&(y!=21||x!=9))out[32*y+x]=(y==21?'J':'L');
 }
 held(out,shield,sk);
}
