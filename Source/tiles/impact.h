/* GUI thread only. Observe the same sprites, messages and public wound
   bands as the HUD. A ray crossing a square need not have hit anything. */
enum { IMPACT_STEEL=1, IMPACT_MAGIC, IMPACT_FIRE, IMPACT_COLD, IMPACT_MS=272 };
typedef struct {
 unsigned long uid;
 int tile,hero,band,kind,dx,dy;
 unsigned born;
} Impact;
static Impact impacts[H][W];
static int impact_active,impact_ready,impact_hp,impact_form,impact_depth;
static unsigned impact_now;
static char impact_line[TEXTCAP];
static void reset_impacts(void){
 memset(impacts,0,sizeof impacts);
 impact_active=impact_ready=0;
 impact_line[0]=0;
}
static void start_impact(Impact *p,unsigned ms,int kind,int dx,int dy){
 /* A delayed HUD refresh must not replace an explicit spell or strike
    with a second, undirected flash. */
 if(kind==IMPACT_STEEL&&!dx&&!dy&&p->kind)return;
 p->kind=kind;p->born=ms;p->dx=dx;p->dy=dy;
 impact_active=1;
}
static int blast_impact(int id){
 int i;
 /* S_explode5 is the center of each nine-cell variant in bridge.h. */
 for(i=4;i<(int)(sizeof tileBlast/sizeof *tileBlast);i+=9)
  if(id==tileBlast[i])return i/9==5?IMPACT_FIRE:i/9==6?IMPACT_COLD:IMPACT_MAGIC;
 return 0;
}
/* Accept only a complete, newly printed contact. In particular "it",
   a miss, a partial name, or two identically named targets give no cue. */
static void reported_impact(const char *line,unsigned ms){
 static const char *const verbs[]={"You hit ","You smite ","You kick ","You bite ","You claw "};
 static const char *const spells[]={
  "magic missile","bolt of fire","bolt of cold","sleep ray","death ray",
  "bolt of lightning","poison ray","acid ray","solar beam","psybeam",
  "fireball","cone of cold","finger of death","blast of poison gas","stream of acid",
  "blast of missiles","blast of fire","blast of frost","blast of sleep gas",
  "blast of disintegration","blast of lightning","blast of acid"
 };
 const char *target=NULL,*end;
 const OracleMonster *match=NULL;
 int i,kind=IMPACT_STEEL,dx=0,dy=0;
 if(!strncmp(line,"The ",4)){
  line+=4;
  for(i=0;i<(int)(sizeof spells/sizeof *spells);i++){
   size_t n=strlen(spells[i]);
   if(!strncmp(line,spells[i],n)&&!strncmp(line+n," hits ",6)){
    target=line+n+6;
    kind=strstr(spells[i],"fire")?IMPACT_FIRE:
         (strstr(spells[i],"cold")||strstr(spells[i],"frost"))?IMPACT_COLD:IMPACT_MAGIC;
    break;
   }
  }
 }else{
  for(i=0;i<(int)(sizeof verbs/sizeof *verbs);i++){
   size_t n=strlen(verbs[i]);
   if(!strncmp(line,verbs[i],n)){target=line+n;break;}
  }
 }
 if(!target||!(end=strpbrk(target,".!"))||(end[1]&&end[1]!=' '&&end[1]!='\n'))return;
 if(kind!=IMPACT_STEEL&&end-target==3&&!strncmp(target,"you",3)){
  if(impacts[py][px].hero)start_impact(&impacts[py][px],ms,kind,0,0);
  return;
 }
 if(!strncmp(target,"the ",4))target+=4;
 if(end<=target||(end-target==2&&!strncmp(target,"it",2)))return;
 for(i=0;i<oracle.count;i++){
  const OracleMonster *m=oracle.monsters+i;
  if((unsigned)m->x>=W||(unsigned)m->y>=H||!m->uid||
     impacts[m->y][m->x].uid!=m->uid||strlen(m->name)!=(size_t)(end-target)||
     strncmp(target,m->name,(size_t)(end-target)))continue;
  if(match)return;
  match=m;
 }
 if(!match)return;
 if(kind==IMPACT_STEEL){
  if(!impacts[py][px].hero)return;
  dx=match->x-px;dy=match->y-py;
  if(abs(dx)>1||abs(dy)>1)return;
 }
 start_impact(&impacts[match->y][match->x],ms,kind,dx,dy);
}
static void prepare_impacts(unsigned ms){
 int actor[H][W]={{0}};
 int x,y,i;
 impact_active=0;
 if(!oracle.valid||light_setting()!=LIGHT_FULL||guide||menus||shown.open){
  if(impact_ready)reset_impacts();
  return;
 }
 if(impact_ready&&(oracle.depth!=impact_depth||oracle.polymorphed!=impact_form))reset_impacts();
 impact_now=ms;
 for(i=0;i<oracle.count;i++){
  const OracleMonster *m=oracle.monsters+i;
  x=m->x;y=m->y;
  if((unsigned)x<W&&(unsigned)y<H&&m->uid&&m->tile>0&&
     !frame[y][x].hero&&frame[y][x].id==m->tile)actor[y][x]=i+1;
 }
 for(y=0;y<H;y++)for(x=0;x<W;x++){
  const OracleMonster *m=actor[y][x]?oracle.monsters+actor[y][x]-1:NULL;
  Impact *p=&impacts[y][x];
  int id=frame[y][x].id,hero=frame[y][x].hero&&id==HERO_TILE;
  unsigned long uid=m?m->uid:0;
  if(y<shown.last){*p=(Impact){0};continue;}
  if(id!=p->tile||hero!=p->hero||uid!=p->uid){
   int kind=impact_ready&&id>0&&!hero&&!uid?blast_impact(id):0;
   *p=(Impact){uid,id,hero,0,0,0,0,0};
   if(kind)start_impact(p,ms,kind,0,0);
  }else{
   if(ms-p->born>=IMPACT_MS)p->kind=0;
   if((hero&&oracle.hp<impact_hp)||
      (m&&show_wounds(m->wounds)&&show_wounds(p->band)&&m->wounds<p->band))
    start_impact(p,ms,IMPACT_STEEL,0,0);
  }
  p->band=m?m->wounds:0;
  if(p->kind)impact_active=1;
 }
 if(strcmp(impact_line,shown.top)){
  if(impact_ready){
   /* The tty joins consecutive messages with two spaces. Do not
      replay the first one when the second is appended. */
   const char *line=shown.top;
   size_t n=strlen(impact_line);
   if(n&&!strncmp(line,impact_line,n)&&line[n]==' ')line+=n+1;
   while(*line==' ')line++;
   while(line){
    const char *next=strstr(line,"  ");
    reported_impact(line,ms);
    line=next?next+2:NULL;
   }
  }
  strcpy(impact_line,shown.top);
 }
 impact_hp=oracle.hp;impact_depth=oracle.depth;impact_form=oracle.polymorphed;
 impact_ready=1;
}
/* Coordinates in thirty-seconds of a tile keep the sparks crisp at
   every manual zoom. Keep the rim, cursor and neighboring tiles clear. */
static void spark_pixel(HDC dc,int x,int y,int n,int u,int v,int size,COLORREF ink){
 int w=max(1,(n*size+16)/32),a=n*u/32-w/2,b=n*v/32-w/2;
 if(a>0&&b>0&&a+w<n&&b+w<n)fill(dc,x+a,y+b,w,w,ink);
}
static void draw_impacts(HDC dc,int i,int j,int x,int y,int n){
 static const int ray[][2]={{12,-3},{5,-12},{-5,-10},{-12,-2},{-9,6},{-2,12},{6,8},{10,4}};
 static const int fan[][2]={{4,-12},{10,-8},{16,-3},{13,4},{6,10}};
 const Impact *p=&impacts[j][i];
 int k,t,dir,magic,cx,cy,travel;
 COLORREF hue,core;
 if(!p->kind||n<16||j<shown.last)return;
 t=(int)(impact_now-p->born);
 dir=p->dx||p->dy;magic=p->kind!=IMPACT_STEEL;
 hue=p->kind==IMPACT_COLD?RGB(107,222,255):p->kind==IMPACT_MAGIC?RGB(184,133,255):
     p->kind==IMPACT_FIRE?RGB(255,112,64):RGB(255,174,70);
 core=p->kind==IMPACT_MAGIC?RGB(166,255,253):magic?PEARL:RGB(255,251,218);
 cx=16-p->dx*8;cy=p->hero?21:15-p->dy*8;
 travel=32-(IMPACT_MS-t)*(IMPACT_MS-t)*28/(IMPACT_MS*IMPACT_MS);
 /* Keep the brightest glint near the point of contact. Use a short
    diagonal edge so a strike still reads against orange or yellow art. */
 if(dir&&t<112){
  int slant=p->dx*p->dy>0?-1:1;
  int head=min(9,t/5),tail=max(-7,t/5-13);
  for(k=tail;k<=head;k++){
   int u=cx+k,v=cy-k*slant;
   spark_pixel(dc,x,y,n,u,v+slant,2,RGB(77,173,238));
   spark_pixel(dc,x,y,n,u,v,abs(k)<5?2:1,PEARL);
  }
 }else if(t<80){
  int r=p->hero?2:t<40?4:3;
  for(k=-r;k<=r;k++){
   spark_pixel(dc,x,y,n,cx+k,cy,1,hue);
   spark_pixel(dc,x,y,n,cx,cy+k,1,hue);
  }
  spark_pixel(dc,x,y,n,cx,cy,3,core);
 }
 for(k=0;k<(dir?5:8);k++){
  int a=dir?fan[k][0]*p->dx-fan[k][1]*p->dy:ray[k][0];
  int b=dir?fan[k][1]*p->dx+fan[k][0]*p->dy:ray[k][1];
  int fall=magic?0:t*t/15000;
  int trail=t<120?7:t<185?4:0;
  if(t>IMPACT_MS-24*(k%4))continue;
  if(p->dx&&p->dy){a=a*7/10;b=b*7/10;}
  if(p->hero&&b<0){a+=a>0?5:-5;b=b*2/3;}
  if(trail)spark_pixel(dc,x,y,n,cx+a*(travel-trail)/32,cy+b*(travel-trail)/32+fall,magic?2:1,hue);
  spark_pixel(dc,x,y,n,cx+a*travel/32,cy+b*travel/32+fall,t<120&&magic?3:t<160?2:1,blend_star(core,hue,t*3/4));
 }
}
