/* Stand-ins for player and map inputs, using the actual gate and generated tables. */
#include <stdio.h>
#include <assert.h>
#include <string.h>
#include "classic.h"
#include "art.h"
#include "inlay.h"
#define MAXNROFROOMS 40
#define MAXRTYPE TILED_ROOM_MAX
#define ROOMOFFSET 3
#define S_vwall TILED_S_vwall
#define S_trwall TILED_S_trwall
#define S_corr TILED_S_corr
#define S_litcorr TILED_S_litcorr
#define S_upstair TILED_S_upstair
#define S_dnstair TILED_S_dnstair
#define NO_COLOR 8
#define CLR_BRIGHT_MAGENTA 13
#define GLYPH_CMAP_OFF 1000 /* synthetic offset, independent of monster and object counts */
static struct {int rtype;} rooms[82];
static struct {int roomno;} levl[80][21];
static struct {int data;} youmonst={1};
static struct {char urooms[5];int uswallow;struct{int dnum,dlevel;}uz;}u;
static int Blind,Hallucination,FunnyHallu,MessagesSuppressed,PlayerUninformation,ThereIsNoLite,viz_array=1;
#define cansee(x,y) ((y)==4&&(x)<=6)
unsigned long tile_message_serial=1;
static int out[79*21];
void tile_ground(const int *src){memcpy(out,src,sizeof out);}
#include "zone.h"
int main(void){
 int r,x,y,n=0,hidden=0,style,i;
 int *obscured[]={&Blind,&Hallucination,&FunnyHallu,&MessagesSuppressed,&PlayerUninformation,&ThereIsNoLite,&u.uswallow};
 assert(sizeof roomBase/sizeof *roomBase==MAXRTYPE+1);
 assert(sizeof roomAccent/sizeof *roomAccent==MAXRTYPE+1);
 zone_enter(-1,2,0);zone_enter(2*(MAXNROFROOMS+1),2,0);
 zone_enter(0,-1,0);zone_enter(0,MAXRTYPE+1,0);
 assert(!active_number&&!zone_published);
 for(i=0;i<TILED_DUNGEON_COUNT;i++)assert(tileTerrain[i]>=0&&tileTerrain[i]<sizeof(artwork)/sizeof(*artwork));
 for(r=2;r<=MAXRTYPE;r++){
  assert(!!roomBase[r]==!!roomAccent[r]);
  zone_leave(1);zone_sync();rooms[0].rtype=r;u.urooms[0]=3;
  for(y=0;y<21;y++)for(x=0;x<80;x++)levl[x][y].roomno=x==2?4:3;
  zone_enter(0,r,1);zone_sync();assert(!active_number);
  rooms[0].rtype=0;zone_enter(0,r,0);assert(!active_number);
  rooms[0].rtype=r;memset(u.urooms,7,sizeof u.urooms);
  zone_enter(0,r,0);assert(!active_number);memset(u.urooms,0,sizeof u.urooms);
  u.urooms[0]=3;
  for(i=0;i<7;i++){*obscured[i]=1;zone_enter(0,r,0);assert(!active_number);*obscured[i]=0;}
  zone_enter(0,r,0);zone_sync();
  if(!roomBase[r]){hidden++;assert(!active_number);continue;}
  n++;assert(active_number==3&&active_type==r);
  for(y=0;y<21;y++)for(x=1;x<80;x++){
   style=out[y*79+x-1];
   if(y==4&&x<=6&&x!=2)assert(style==((x+2*y)%5?roomBase:roomAccent)[r]);
   else assert(!style);
  }
  for(i=0;i<=sizeof(artwork)/sizeof(*artwork);i++)
   assert(apply_inlay(i,roomAccent[r])==(i==ROOM_FLOOR_ID?roomAccent[r]:i));
  for(i=0;i<7;i++){*obscured[i]=1;zone_sync();assert(!out[4*79]);*obscured[i]=0;}
  zone_sync();assert(out[4*79]);
  zone_blank();assert(!out[4*79]);zone_sync();assert(out[4*79]);
  viz_array=0;zone_sync();assert(!out[4*79]);viz_array=1;
  youmonst.data=0;zone_sync();assert(!out[4*79]);youmonst.data=1;
  zone_sync();assert(out[4*79]);
  u.urooms[0]=0;zone_leave(0);assert(!out[4*79]);zone_sync();assert(!out[4*79]);
  u.urooms[0]=3;zone_enter(0,r,0);zone_sync();u.uz.dnum++;zone_sync();assert(!out[4*79]);
  zone_enter(0,r,0);zone_sync();rooms[0].rtype=0;zone_sync();assert(!out[4*79]);rooms[0].rtype=r;
  u.urooms[0]=3;zone_enter(0,r,0);zone_sync();u.uz.dlevel++;zone_sync();assert(!out[4*79]);
 }
 assert(n==TILED_ROOM_COUNT&&n+hidden==MAXRTYPE-1);
 assert(tile_tone(-1,12,9)==9);
 assert(tile_tone(GLYPH_CMAP_OFF+S_vwall,-1,9)==9);
 assert(tile_tone(GLYPH_CMAP_OFF+S_corr,16,9)==9);
 for(i=0;i<16;i++)for(x=0;x<TILED_DUNGEON_COUNT;x++){
  int shade=tile_tone(GLYPH_CMAP_OFF+x,i,9);
  assert((shade&65535)==9);
  assert((shade>>16)==((i!=8&&((x>=S_vwall&&x<=S_trwall)||x==S_corr||x==S_litcorr||((x==S_upstair||x==S_dnstair)&&i==13)))?i+1:0));
 }
 printf("PASS %d map symbols, %d gated rooms, %d neutral or reserved codes, seven obscured states, floor-only substitution and %d color cases.\n",TILED_DUNGEON_COUNT,n,hidden,16*TILED_DUNGEON_COUNT);
}
