/* All coordinates below use the renderer's logical client area.
   Only the GUI thread touches this file's state. */
#define MOON RGB(243,214,148)
#define PEARL RGB(233,238,254)
#define HAZE RGB(171,184,217)
#define AMETHYST RGB(191,166,252)
#define JADE RGB(118,236,217)
#define AURORA RGB(48,62,89)
#define DUSK RGB(15,19,38)
#define NIGHT RGB(9,12,26)
#define ROSE RGB(255,131,142)
static int best_count,best_start,best_rows,best_x,best_y,best_row,best_ids[ORACLE_MAX];
static int best_right,best_bottom,best_width,best_hover=-1;
static int lens_x,lens_y,lens_n,lens_sx,lens_sy,lens_mw,lens_mh;
static int card_x,card_y,card_w,card_h,card_skip,card_max;
static int hud_y,hud_w,hud_h,hero_open,quiet_motion;
static unsigned long selected_uid;
static unsigned skytime;
static unsigned moon_time(void){
#ifdef _WIN32
 return GetTickCount();
#else
 return 0;
#endif
}
static void reset_orbit(void){
 selected_uid=0;best_hover=-1;best_start=hero_open=card_skip=card_max=0;
}
static void astral_font(HDC d,int x,int y,int w,int h,int size,int style,COLORREF c,const char *s,int align){
#ifdef _WIN32
 static HFONT fonts[3][36];
 WCHAR text[512]; RECT r={x,y,x+w,y+h};
 HFONT f,prev;
 int i;
 if(w<1||h<1||!s||!*s)return;
 size=clamp(size,10,35);
 f=fonts[style][size];
 if(!f)fonts[style][size]=f=CreateFontW(-size,0,0,0,style?600:400,0,0,0,DEFAULT_CHARSET,
    0,0,CLEARTYPE_QUALITY,DEFAULT_PITCH,style==2?L"Georgia":L"Segoe UI");
 if(!f)return;
 for(i=0;i<511 && s[i];i++)text[i]=display_char[(unsigned char)s[i]];
 text[i]=0;
 prev=SelectObject(d,f);SetTextColor(d,c);
 DrawTextW(d,text,i,&r,DT_SINGLELINE|DT_VCENTER|DT_NOPREFIX|DT_END_ELLIPSIS|
      (align==1?DT_CENTER:align==2?DT_RIGHT:DT_LEFT));
 SelectObject(d,prev);
#else
 (void)d;(void)x;(void)y;(void)w;(void)h;(void)size;(void)style;(void)c;(void)s;(void)align;
#endif
}
static COLORREF blend_star(COLORREF a,COLORREF b,int t){
 int f=clamp(t,0,256),g=256-f;
 return RGB(((a&255)*g+(b&255)*f)>>8,(((a>>8)&255)*g+((b>>8)&255)*f)>>8,(((a>>16)&255)*g+((b>>16)&255)*f)>>8);
}
static void veil(HDC d,int x,int y,int w,int h,COLORREF c,COLORREF b){
 int i; if(w<1||h<1)return;
 for(i=0;i<h;i++)fill(d,x,y+i,w,1,blend_star(c,b,256*i/h));
}
static void linebox(HDC d,int x,int y,int w,int h,COLORREF c){
 if(w<2||h<2)return;
 fill(d,x,y,w,1,c);fill(d,x,y+h-1,w,1,c);
 fill(d,x,y,1,h,c);fill(d,x+w-1,y,1,h,c);
}
static void gem(HDC d,int x,int y,int n,COLORREF c){
 int i;
 for(i=-n;i<=n;i++){int k=n-abs(i);fill(d,x-k,y+i,k*2+1,1,c);}
}
static void glint(HDC d,int x,int y,int n,COLORREF c){
 fill(d,x-n,y,n*2+1,1,c);fill(d,x,y-n,1,n*2+1,c);gem(d,x,y,n/3,c);
}
static void wing(HDC d,int x,int y,int len,COLORREF c){
 int i,j;
 for(i=-1;i<=1;i+=2){
  for(j=0;j<12;j++){
   int step=12+j*len/12;
   fill(d,x+(i<0?-step-len/12:step),y,len/12+1,1,blend_star(c,DUSK,j*20));
  }
  gem(d,x+i*10,y,2,c);
 }
 glint(d,x,y,6,c);
}
static void corners(HDC d,int x,int y,int w,int h,int a,COLORREF c){
 int i,j;
 for(i=0;i<2;i++)for(j=0;j<2;j++){
  int u=i?x+w-1:x,v=j?y+h-1:y;
  fill(d,i?u-a+1:u,v,a,1,c);fill(d,u,j?v-a+1:v,1,a,c);
  fill(d,u+(i?-3:2),v+(j?-3:2),2,2,c);
 }
}
static void night_sky(HDC d,int w,int h){
 int i,n=(w/8+h/7);
 /* Deterministic constellations. No consumption of the game's RNG. */
 unsigned r=137;
 veil(d,0,0,w,min(210,h),RGB(23,24,51),INK);
 veil(d,0,h-min(h/3,180),w,min(h/3,180),INK,RGB(15,31,46));
 for(i=0;i<n;i++){
  int x,y,t;COLORREF c;
  r=1664525u*r+1013904223u;x=(int)((r>>8)%(w-12))+6;
  r=1664525u*r+1013904223u;y=(int)((r>>8)%(h-12))+6;
  t=abs((int)(((skytime/20)+r)&255)-128);
  if(i%5==0)y=6+(int)((y+skytime/140u)%(h-12));
  c=blend_star(INK,(i%3)?AMETHYST:JADE,30+t);
  if(i%11==0)glint(d,x,y,2+t/62,c);else fill(d,x,y,1,1,c);
 }
}
static void crown(HDC d,int w){
 int x=w/2,i;
 veil(d,0,0,w,39,RGB(33,32,62),RGB(15,19,38));
 fill(d,0,38,w,1,RGB(78,71,107));
 for(i=-12;i<=12;i++){
  int a=(int)sqrt(144-i*i);
  fill(d,x-a,19+i,1+2*a,1,MOON);
 }
 for(i=-10;i<=10;i++){
  int a=(int)sqrt(100-i*i);
  fill(d,x+5-a,16+i,1+2*a,1,RGB(25,26,50));
 }
 glint(d,x+6,16,3+(int)((skytime/640)%2),JADE);
 for(i=-1;i<=1;i+=2){
  int m=min(210,(w-650)/2),j;
  for(j=0;j<m;j+=2)fill(d,x+i*(j+22),19,2,1,blend_star(MOON,DUSK,256*j/m));
  for(j=0;j<4;j++)gem(d,x+i*(28+j*8),19,3-j,MOON);
  for(j=1;j<=3 && j*17<m;j++)glint(d,x+i*(21+(j*17)),j%2?9:29,2,AMETHYST);
 }
}
static void arc_icon(HDC d,int x,int y,int mana){
 static const unsigned short heart[]={0,0x1c38,0x3e7c,0x7ffe,0x7ffe,0x7ffe,0x7ffe,0x3ffc,0x1ff8,0xff0,0x7e0,0x3c0,0x180};
 int i,j;
 if(mana){
  for(i=-8;i<=8;i++){
   int n=(8-abs(i))*3/4;
   fill(d,x-n,y+i,n+1,1,i<0?RGB(165,235,255):RGB(80,178,248));
   fill(d,x+1,y+i,n,1,i<0?RGB(89,154,255):RGB(94,89,246));
  }
 }else{
  for(i=0;i<13;i++)for(j=0;j<16;j++)if(heart[i]&(1u<<j))
   fill(d,x-8+j,y-6+i,1,1,blend_star(ROSE,RGB(184,30,68),i*16));
  fill(d,x-5,y-3,3,2,PEARL);
 }
}
static int fraction(int span,int hp,int maximum){
 if(maximum<=0||hp<=0||span<=0)return 0;
 if(hp>=maximum)return span;
 return max(1,(int)((long long)span*hp/maximum));
}
static void aether(HDC d,int x,int y,int w,int h,int value,int maximum,int mana){
 int j,len=fraction(w-6,value,maximum);
 COLORREF hot=mana?RGB(112,216,255):RGB(255,130,133);
 COLORREF low=mana?RGB(62,60,191):RGB(159,26,67);
 COLORREF gilt=mana?RGB(90,124,192):RGB(184,93,107);
 if(!mana&&maximum>0&&value<=maximum/4&&((skytime/480)&1))gilt=MOON;
 fill(d,x,y,w,h,NIGHT);linebox(d,x,y,w,h,gilt);
 veil(d,x+3,y+3,w-6,h-6,RGB(29,30,54),RGB(43,46,70));
 if(len){
  veil(d,x+3,y+3,len,h-6,hot,low);
  for(j=0;j<6;j++){
   int t=(int)(((skytime/32)+j*71u)%(w+24))-12;
   if(t>0&&t+2<len)fill(d,x+3+t,y+4+(j*5)%(h-8),2,1,PEARL);
  }
  fill(d,x+2+len,y+3,1,h-6,hot);
 }
 for(j=1;j<10&&w>195;j++)fill(d,x+3+j*(w-6)/10,y+3,1,h-6,RGB(33,31,58));
 gem(d,x,y+h/2,3,MOON);gem(d,x+w-1,y+h/2,3,MOON);
}
static void vital(HDC d,int x,int y,int w,int value,int maximum,int mana){
 char b[56];int small=w<190;
 arc_icon(d,x+8,y+10,mana);
 astral_font(d,x+22,y,w-22,21,small?13:15,1,mana?RGB(139,214,255):ROSE,small?(mana?"MP":"HP"):(mana?"MANA":"HEALTH"),0);
 snprintf(b,sizeof b,"%d / %d",value,maximum);
 astral_font(d,x+(small?46:76),y,w-(small?46:76),21,small?14:17,1,PEARL,b,2);
 aether(d,x,y+27,w,small?14:17,value,maximum,mana);
}
static void portrait(HDC d,int x,int y,int n,int id,int player){
 int num=(int)(sizeof pix/sizeof pix[0]);
 if(id<1||id>=num)return;
#ifdef _WIN32
 if(player&&(frame_gear.weapon||frame_gear.shield)){
  StretchDIBits(d,x,y,n,n,0,0,32,32,equipped(),&gear_bitmap,DIB_RGB_COLORS,SRCCOPY);
 }else StretchDIBits(d,x,y,n,n,0,0,16,16,pix[id],&bmi,DIB_RGB_COLORS,SRCCOPY);
#endif
}
static void sigil_stat(HDC d,int x,int y,int w,const char *s,long value){
 char buf[64];snprintf(buf,sizeof buf,"%ld",value);
 astral_font(d,x,y,w,17,12,1,HAZE,s,1);
 astral_font(d,x,y+17,w,27,w<60?17:21,1,MOON,buf,1);
}
/* Preserve engine-supplied status effects, including unfamiliar variants. */
static void oracle_effects(char *text,size_t cap){
 int i,j,k=0;
 char raw[4*CW+6],*p;
 for(j=1;j<4;j++){
  int stop=nc;
  while(stop>0&&status[j][stop-1].Char.UnicodeChar<=32)stop--;
  for(i=0;i<stop;i++){
   int c=status[j][i].Char.UnicodeChar;raw[k++]=(c>32&&c<127)?(char)c:' ';
  }
  raw[k++]=' ';
 }
 raw[k]=0;
 p=strstr(raw," Exp");if(!p)p=strstr(raw," Xp");
 if(p){p++;while(*p&&*p!=' ')p++;}else p=raw;
 while(*p==' ')p++;
 if(*p=='T'&&p[1]>='0'&&p[1]<='9'){while(*p&&*p!=' ')p++;while(*p==' ')p++;}
 snprintf(text,cap,"%s",p);
}
/* NetHack uses 19..118 for exceptional strength, then offsets by 100. */
static void strength_text(char *out,size_t cap,int value){
 if(value==118)snprintf(out,cap,"18/**");
 else if(value>18&&value<118)snprintf(out,cap,"18/%02d",value-18);
 else snprintf(out,cap,"%d",value>118?value-100:value);
}
static void vitals(HDC d,int w,int y,int h){
 int tight=w<1050,face=tight?38:48,base=tight?155:clamp(w/5,210,325);
 int side=tight?154:clamp(w/4,260,460),slot=(w-side-base)/2,yy=y+(h-26-44)/2;
 char buf[1024];int i;
 veil(d,0,y,w,h,RGB(30,32,59),RGB(12,17,33));
 fill(d,0,y,w,1,RGB(108,96,126));wing(d,w/2,y,72,MOON);
 linebox(d,15,yy+(44-face)/2,face,face,AURORA);
 portrait(d,17,yy+(44-face)/2+2,face-4,HERO_TILE,1);
 corners(d,15,yy+(44-face)/2,face,face,7,MOON);
 astral_font(d,face+27,yy,base-face-30,22,tight?16:21,2,MOON,oracle.name,0);
 snprintf(buf,sizeof buf,"Level %d%s",oracle.level,oracle.polymorphed?"  *":"");
 astral_font(d,face+27,yy+23,base-face-30,20,14,1,JADE,buf,0);
 vital(d,base+10,yy,slot-24,oracle.hp,oracle.maxhp,0);
 vital(d,base+slot+10,yy,slot-24,oracle.mp,oracle.maxmp,1);
 for(i=0;i<3;i++){
  int x=w-side+i*side/3;
  fill(d,x,yy+4,1,35,AURORA);
  sigil_stat(d,x+1,yy,side/3-2,i==0?"AC":i==1?"GOLD":"TURN",i==0?oracle.ac:i==1?oracle.gold:oracle.turn);
 }
 fill(d,12,y+h-26,w-24,1,AURORA);
 oracle_effects(buf,sizeof buf);
 if(buf[0])astral_font(d,18,y+h-25,w-36,24,14,1,MOON,buf,1);
 else {
  int stats[]={oracle.str,oracle.dex,oracle.con,oracle.intel,oracle.wis,oracle.cha};
  const char *name[]={"STR","DEX","CON","INT","WIS","CHA"};
  int span=min(156,w/6);
  for(i=0;i<6;i++){
   int tx=w/2+(i-3)*span;
   if(!i)strength_text(buf,sizeof buf,stats[0]);
   else snprintf(buf,sizeof buf,"%d",stats[i]);
   astral_font(d,tx,y+h-25,span/2-4,23,12,1,HAZE,name[i],2);
   astral_font(d,tx+span/2+4,y+h-25,span/2-4,23,14,1,PEARL,buf,0);
  }
 }
}
static int compare_creatures(const void *a,const void *b){
 const OracleMonster *p=oracle.monsters+*(const int*)a,*q=oracle.monsters+*(const int*)b;
 int da=max(abs(p->x-px),abs(p->y-py)),db=max(abs(q->x-px),abs(q->y-py));
 if(da!=db)return da-db;
 return p->uid<q->uid?-1:p->uid!=q->uid;
}
static int match_view(int sx,int sy,int mw,int mh){
 int i,found=-1;
 best_count=0;
 for(i=0;i<oracle.count;i++){
  OracleMonster *m=oracle.monsters+i;
  if(!m->uid||m->x<sx||m->y<sy||m->x>=sx+mw||m->y>=sy+mh||
      m->tile<=0||m->tile!=frame[m->y][m->x].id||frame[m->y][m->x].hero)continue;
  best_ids[best_count++]=i;
  if(m->uid==selected_uid)found=i;
 }
 qsort(best_ids,best_count,sizeof(int),compare_creatures);
 if(found<0)selected_uid=0;
 return found;
}
static int hero_target(int x,int y){
 int dx=px-lens_sx,dy=py-lens_sy;
 if(!hud_w)return 0;
 if(y>=hud_y&&y<hud_y+hud_h&&x>=0&&x<hud_w)return 1;
 if(!best_width||dx<0||dy<0||dx>=lens_mw||dy>=lens_mh||!frame[py][px].hero)return 0;
 x-=lens_x+dx*lens_n;y-=lens_y+dy*lens_n;
 return x>=0&&x<lens_n&&y>=0&&y<lens_n;
}
static int row_target(int x,int y){
 int i;
 if(!best_width)return -1;
 if(x>=best_x&&x<best_right&&y>=best_y&&y<best_y+best_rows*best_row){
  i=best_start+(y-best_y)/best_row;
  return i<best_count?best_ids[i]:-1;
 }
 for(i=0;i<best_count;i++){
  OracleMonster *m=oracle.monsters+best_ids[i];
  int u=lens_x+(m->x-lens_sx)*lens_n,v=lens_y+(m->y-lens_sy)*lens_n;
  if(x>=u&&x<u+lens_n&&y>=v&&y<v+lens_n)return best_ids[i];
 }
 return -1;
}
static int on_card(int x,int y){
 return (selected_uid||hero_open)&&x>=card_x&&y>=card_y&&x<card_x+card_w&&y<card_y+card_h;
}
static int astral_wheel(int x,int y,int steps){
 if(guide)return 0;
 if(on_card(x,y)){
  card_skip=clamp(card_skip-steps*3,0,card_max);return 1;
 }
 if(best_width&&x>=best_x&&x<best_right&&y>=best_y-42&&y<best_bottom){
  best_start=clamp(best_start-steps*3,0,max(0,best_count-best_rows));
  best_hover=row_target(x,y);return 1;
 }
 return 0;
}
static int astral_click(int x,int y){
 int idx,i;
 if(guide)return 0;
 if(on_card(x,y)){
  if(y<card_y+44&&x>=card_x+card_w-54)selected_uid=hero_open=0;
  else if(y>=card_y+card_h-35)astral_wheel(x,y,x<card_x+card_w/2?1:-1);
  return 1;
 }
 if(hero_target(x,y)){
  hero_open=!hero_open;selected_uid=0;card_skip=0;return 1;
 }
 if(best_width&&x>=best_x&&x<best_right&&y>=best_bottom-30&&y<best_bottom){
  astral_wheel(x,y,x<best_x+best_width/2?1:-1);return 1;
 }
 idx=row_target(x,y);
 if(idx>=0){
  unsigned long uid=oracle.monsters[idx].uid;
  selected_uid=selected_uid==uid?0:uid;hero_open=card_skip=0;
  for(i=0;i<best_count;i++)if(best_ids[i]==idx){
   if(i<best_start||i>=best_start+best_rows)best_start=clamp(i,0,max(0,best_count-best_rows));
   break;
  }
  return 1;
 }
 selected_uid=hero_open=0;
 return 0;
}
static const char *disposition(OracleMonster *m){
 return m->attitude==2?"Companion":m->attitude==1?"Peaceful":"Hostile";
}
static COLORREF mood(OracleMonster *m){
 return m->attitude==2?JADE:m->attitude==1?AMETHYST:ROSE;
}
/* Each block corresponds to one wound description, not an HP fraction. */
static int show_wounds(int band){return band>=1 && band<=6;}
static void wound_bar(HDC d,int x,int y,int w,int h,int band,COLORREF color){
 int i,gap=h>6?4:2,span=w-5*gap;
 if(!show_wounds(band)||span<6||h<1)return;
 for(i=0;i<6;i++){
  int left=span*i/6,wide=span*(i+1)/6-left,tx=x+left+i*gap;
  COLORREF ink=i<band?color:RGB(65,70,99);
  fill(d,tx,y,wide,h,ink);
  if(h>6){
   fill(d,tx,y+1,wide,1,blend_star(ink,PEARL,i<band?104:36));
   fill(d,tx,y+h-2,wide,2,blend_star(ink,NIGHT,80));
  }
 }
}
static void compendium(HDC d,int w,int top,int end,int index){
 int x=best_x,bw=best_width,i,small=bw<218,yy=top+42;
 char buf[96];
 best_y=yy;best_bottom=end;best_right=x+bw;
 best_row=(end-top<490)?44:(end-top<700?54:62);
 best_rows=max(1,(end-yy-30)/best_row);
 best_start=clamp(best_start,0,max(0,best_count-best_rows));
 veil(d,x,top,bw,46,RGB(37,37,70),DUSK);
 fill(d,x,top+46,bw,end-top-46,DUSK);
 linebox(d,x,top,bw,end-top,RGB(82,79,115));corners(d,x,top,bw,end-top,10,MOON);
 glint(d,x+17,top+20,6,MOON);
 astral_font(d,x+27,top+1,bw-68,38,small?16:21,2,MOON,"Creatures",0);
 snprintf(buf,sizeof buf,"%d",best_count);
 astral_font(d,x+bw-45,top,35,40,small?13:16,1,JADE,buf,2);
 fill(d,x+10,top+39,bw-20,1,AURORA);
 if(!best_count){
  int mid=(yy+end-28)/2;
  wing(d,x+bw/2,mid-25,bw/4,AMETHYST);
  astral_font(d,x+4,mid-9,bw-8,24,small?13:15,0,HAZE,"None in sight",1);
 }
 for(i=0;i<best_rows&&i+best_start<best_count;i++){
  int id=best_ids[i+best_start],y=yy+best_row*i;
  int n=best_row>=54?32:26,tx=x+n+22,space=bw-n-35;
  OracleMonster *m=oracle.monsters+id;
  int selected=index==id,hover=id==best_hover,offset=show_wounds(m->wounds)?0:best_row/12;
  COLORREF color=mood(m);
  if(selected||hover)fill(d,x+2,y,bw-4,best_row-1,selected?RGB(49,43,78):RGB(28,41,64));
  else if(i%2)fill(d,x+2,y,bw-4,best_row-1,RGB(19,24,45));
  if(selected||hover)fill(d,x+2,y+4,2,best_row-9,selected?MOON:JADE);
  linebox(d,x+9,y+(best_row-n)/2-2,n+4,n+4,selected?MOON:AURORA);
  portrait(d,x+11,y+(best_row-n)/2,n,m->tile,0);
  astral_font(d,tx,y+2+offset,space,best_row*2/5,small?14:16,1,selected?MOON:PEARL,m->name,0);
  if(small)snprintf(buf,sizeof buf,"%s",disposition(m));
  else snprintf(buf,sizeof buf,"%s    Lv %d",disposition(m),m->level);
  astral_font(d,tx,y+offset+best_row*2/5,space,best_row/3,small||space<170?11:13,0,color,buf,0);
  wound_bar(d,tx,y+best_row-10,space,5,m->wounds,color);
  if(hover||selected){
   int lx=lens_x+(m->x-lens_sx)*lens_n,ly=lens_y+(m->y-lens_sy)*lens_n;
   linebox(d,lx,ly,lens_n,lens_n,MOON);
   corners(d,lx,ly,lens_n,lens_n,min(8,lens_n/2),PEARL);
  }
 }
 if(best_count>best_rows){
  int len=(best_rows*best_row)*best_rows/best_count;
  fill(d,best_right-5,yy+best_start*(best_rows*best_row-max(6,len))/(best_count-best_rows),3,max(6,len),AMETHYST);
  snprintf(buf,sizeof buf,"<    %d - %d  /  %d    >",best_start+1,best_start+best_rows,best_count);
 }else snprintf(buf,sizeof buf,"%s",best_count?"Click to inspect":"");
 astral_font(d,x+5,end-29,bw-10,24,13,1,HAZE,buf,1);
}
typedef struct {char s[120];COLORREF ink;int title;} RuneLine;
static void detail_lines(RuneLine *rows,int *count,const char *s,int size,COLORREF ink,int title){
 Span seg[48];int i,k=wrap(s,size,seg,48);
 for(i=0;i<k&&*count<120;i++){
  RuneLine *r=rows+(*count)++;
  snprintf(r->s,sizeof r->s,"%.*s",seg[i].len,s+seg[i].pos);
  r->ink=ink;r->title=title;
 }
}
static void creature_card(HDC d,int top,int end,int index,int map_width){
 int i,x,y,w=min(424,map_width-22),lines=0;
 int wrapcols=(w-42)/9,first;
 char buf[260];RuneLine rows[120];
 OracleMonster *m=index>=0?oracle.monsters+index:NULL;
 int body_y=m&&!show_wounds(m->wounds)?84:106;
 int maxlines=max(1,(end-top-body_y-40)/22);
 if(!m&&!hero_open)return;
#define ENTRY(t,c,b) detail_lines(rows,&lines,t,wrapcols,c,b)
 if(m){
  if(strlen(m->name)>23)ENTRY(m->name,PEARL,1);
  if(strcmp(m->name,m->species))ENTRY(m->species,AMETHYST,0);
  snprintf(buf,sizeof buf,"Level %d     Base AC %d     Base speed %d",m->level,m->ac,m->speed);
  ENTRY(buf,PEARL,0);
  snprintf(buf,sizeof buf,"Magic resistance %d    %s",m->mr,m->alignment==-128?"Unaligned":m->alignment>0?"Lawful":m->alignment<0?"Chaotic":"Neutral");
  ENTRY(buf,PEARL,0);
  ENTRY("ATTACKS",MOON,1);
  if(!m->attack_count)ENTRY("No listed attacks",HAZE,0);
  for(i=0;i<m->attack_count&&i<8;i++)ENTRY(m->attacks[i],PEARL,0);
  ENTRY("INNATE RESISTANCES",MOON,1);
  ENTRY(m->defenses[0]?m->defenses:"None listed",JADE,0);
  ENTRY("TRAITS & CONDITIONS",MOON,1);
  ENTRY(m->traits[0]?m->traits:"None listed",AMETHYST,0);
 }else{
  snprintf(buf,sizeof buf,"Mana   %d / %d      Armor class   %d",oracle.mp,oracle.maxmp,oracle.ac);ENTRY(buf,JADE,0);
  snprintf(buf,sizeof buf,"Depth   %d      Gold   %ld      Turn   %d",oracle.depth,oracle.gold,oracle.turn);ENTRY(buf,PEARL,0);
  ENTRY("ATTRIBUTES",MOON,1);
  {
   char strength[24];
   strength_text(strength,sizeof strength,oracle.str);
   snprintf(buf,sizeof buf,"STR %s   DEX %d   CON %d",strength,oracle.dex,oracle.con);ENTRY(buf,PEARL,0);
  }
  snprintf(buf,sizeof buf,"INT %d   WIS %d   CHA %d",oracle.intel,oracle.wis,oracle.cha);ENTRY(buf,PEARL,0);
  ENTRY("GAME STATUS",MOON,1);
  for(i=0;i<4;i++){
   int j;
   for(j=0;j<nc;j++){int ch=status[i][j].Char.UnicodeChar;buf[j]=(ch>=32&&ch<127)?ch:' ';}
   while(j>0&&buf[j-1]==' ')j--;
   buf[j]=0;ENTRY(buf,JADE,0);
  }
 }
#undef ENTRY
 card_w=w;card_h=min(end-top,body_y+40+22*lines);
 card_x=x=map_width-w-10;card_y=y=top+(end-top-card_h)/2;
 if(m&&lens_x+(m->x-lens_sx)*lens_n>=x-lens_n&&map_width>2*w+24)card_x=x=10;
 veil(d,x,y,w,card_h,RGB(34,32,62),NIGHT);
 linebox(d,x,y,w,card_h,AMETHYST);
 linebox(d,x+4,y+4,w-8,card_h-8,AURORA);corners(d,x,y,w,card_h,14,MOON);
 astral_font(d,x+w-44,y+8,34,32,20,1,MOON,"x",1);
 portrait(d,x+18,y+18,52,m?m->tile:HERO_TILE,!m);
 astral_font(d,x+82,y+13,w-123,30,22,2,PEARL,m?m->name:oracle.name,0);
 if(m){
  astral_font(d,x+83,y+45,w-100,21,15,1,mood(m),disposition(m),0);
  wound_bar(d,x+20,y+82,w-40,12,m->wounds,mood(m));
 }else{
  snprintf(buf,sizeof buf,"Adventurer    %d / %d HP",oracle.hp,oracle.maxhp);
  astral_font(d,x+83,y+45,w-100,21,15,1,JADE,buf,0);
  aether(d,x+20,y+81,w-40,14,oracle.hp,oracle.maxhp,0);
 }
 card_max=max(0,lines-maxlines);first=card_skip=clamp(card_skip,0,card_max);
 for(i=0;i<maxlines&&i+first<lines;i++){
  RuneLine *r=rows+i+first;
  if(r->title){
   fill(d,x+18,y+body_y+1+i*22,w-36,20,RGB(42,39,65));
   gem(d,x+28,y+body_y+11+i*22,3,MOON);
  }
  astral_font(d,x+(r->title?40:22),y+body_y+i*22,w-(r->title?52:44),22,r->title?13:15,r->title,r->ink,r->s,0);
 }
 if(card_max)snprintf(buf,sizeof buf,"<  Scroll    %d / %d  >         Esc to close",first+maxlines,lines);
 else strcpy(buf,"Esc to close");
 astral_font(d,x+12,y+card_h-32,w-24,23,13,1,HAZE,buf,1);
}
