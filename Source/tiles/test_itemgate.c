/* Adversarial, deterministic test of the production item visibility gates.
 * gcc -std=c11 -Wall -Wextra test_itemgate.c -o test_itemgate && ./test_itemgate
 * Small artificial tables make it easy to spot cross-object information leaks.
 */
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <limits.h>
#define COLNO 5
#define ROWNO 3
#define OBJ_FLOOR 1
#define MAXWIN 2
#define GLYPH_OBJ_OFF 100
#define GLYPH_EXPLODE_OFF 300
#define MAXEXPCHARS 9
#define S_explode1 60
#define S_explode5 64
#define glyph_is_explosion(g) ((g)>=GLYPH_EXPLODE_OFF&&(g)<GLYPH_EXPLODE_OFF+7*MAXEXPCHARS)
#define NUM_OBJECTS 3
#define NROFARTIFACTS 1
#define ONAME(o) ((o)->name)
#define glyph_is_normal_object(g) ((g)>=100&&(g)<103)
#define isok(x,y) ((x)>0&&(x)<COLNO&&(y)>=0&&(y)<ROWNO)
#define cansee(x,y) (light[y][x])
struct obj {
 int where,ox,oy,otyp,dknown,known,oartifact,fakeartifact,oinvis,oinvisreal;
 unsigned long o_id;
 const char *name;
};
static struct {struct obj *objects[COLNO][ROWNO];} level;
static struct {int oc_descr_idx,oc_name_known,oc_unique;} objects[NUM_OBJECTS];
static struct {int ux,uy;} u={2,1};
static struct {int data;} youmonst={1};
static struct {int gameover;} program_state;
static struct {int cury;} window,*wins[MAXWIN]={0,&window};
static int UninformationXtra,PlayerUninformation,viz_array=1,obscured,undiscovered;
static int light[ROWNO][COLNO],glyphs[ROWNO][COLNO];
static int tileNamed[]={0,11,22},tileRelic[]={0,33},relicType[]={0,1},relicHue[]={0,0};
static int published,refreshes,pages,icons;
static int zone_obscured(void){return obscured||PlayerUninformation;}
static int obj_is_pname(struct obj *o){return o->name!=NULL;}
static int undiscovered_artifact(int i){assert(i==1);return undiscovered;}
static const char *artiname(int i){assert(i==1);return "Test";}
static int tile_object_row(int k){return k>=0&&k<NUM_OBJECTS?k:-1;}
static int tile_choice(int g,int hero){
 int k;
 (void)hero;
 if(glyph_is_explosion(g))return 90;
 if(!glyph_is_normal_object(g))return 0;
 k=tile_object_row(objects[g-100].oc_descr_idx);
 return k>0?k:0;
}
static int glyph_at(int x,int y){assert(isok(x,y));return glyphs[y][x];}
static void tile_cell(int x,int y,int ch,int tile,int hero,unsigned flags0){
 assert(x==1&&y==1&&(ch=='?'||ch==' ')&&hero==0&&flags0==13);
 refreshes++;published=tile;
}
static void tile_page(char **p,int n,const char *s){(void)p;(void)n;(void)s;pages++;}
void tile_page_icons(int *ids,int n){assert(n==1&&ids[0]==11);icons++;}
#include "itemgate.h"
int main(void){
 struct obj o={OBJ_FLOOR,2,1,1,1,1,0,0,0,0,9,"Test"};
 int *denied[]={&o.oinvis,&o.oinvisreal,&obscured,&program_state.gameover};
 int *required[]={&o.dknown,&objects[1].oc_name_known,&viz_array,&light[1][2]};
 unsigned i;
 level.objects[2][1]=&o;
 objects[1].oc_descr_idx=1;
 objects[1].oc_name_known=1;
 light[1][2]=1;
 glyphs[1][2]=101;
 tile_origin(INT_MIN,INT_MIN,1);tile_origin(INT_MAX,INT_MAX,1);
 assert(tile_visible(101,0,2,1)==1);
 assert(tile_visible(101,0,INT_MAX,INT_MIN)==1);
 tile_origin(2,1,9);
 assert(tile_visible(101,0,2,1)==11);
 for(i=0;i<sizeof denied/sizeof *denied;i++){
  *denied[i]=1;assert(tile_visible(101,0,2,1)==1);*denied[i]=0;
 }
 for(i=0;i<sizeof required/sizeof *required;i++){
  *required[i]=0;assert(tile_visible(101,0,2,1)==1);*required[i]=1;
 }
 PlayerUninformation=1;assert(!tile_visible(101,0,2,1));PlayerUninformation=0;
 UninformationXtra=1;assert(!tile_visible(101,0,2,1));UninformationXtra=0;
 o.o_id=10;assert(tile_visible(101,0,2,1)==1);o.o_id=9;
 o.ox=3;assert(tile_visible(101,0,2,1)==1);o.ox=2;
 o.where=0;assert(tile_visible(101,0,2,1)==1);o.where=OBJ_FLOOR;
 o.otyp=2;assert(tile_visible(101,0,2,1)==1);o.otyp=1;
 objects[1].oc_unique=1;o.known=0;assert(tile_visible(101,0,2,1)==1);
 o.known=1;objects[1].oc_unique=0;
 objects[1].oc_descr_idx=2;assert(tile_visible(101,0,2,1)==2);
 o.oartifact=1;assert(tile_visible(101,0,2,1)==2);
 relicHue[1]=1;assert(tile_visible(101,0,2,1)==33);relicHue[1]=0;
 objects[1].oc_descr_idx=1;assert(tile_visible(101,0,2,1)==33);
 objects[1].oc_name_known=0;
 o.fakeartifact=1;assert(tile_visible(101,0,2,1)==1);o.fakeartifact=0;
 undiscovered=1;assert(tile_visible(101,0,2,1)==1);undiscovered=0;
 o.name="Fake";assert(tile_visible(101,0,2,1)==1);o.name="Test";
 o.oartifact=INT_MAX;assert(tile_visible(101,0,2,1)==1);o.oartifact=0;
 tile_publish(2,1,101,'?',0,13);assert(published==1&&refreshes==1);
 tile_refresh_objects();assert(refreshes==1);
 objects[1].oc_name_known=1;
 tile_refresh_objects();assert(published==11&&refreshes==2);
 tile_origin(2,1,0);
 tile_refresh_objects();assert(published==1&&refreshes==3);
 tile_forget_objects();tile_origin(2,1,9);tile_refresh_objects();assert(refreshes==3);
 tile_publish(INT_MIN,1,101,'?',0,13);tile_publish(2,INT_MAX,101,'?',0,13);
 tile_publish(COLNO,1,101,'?',0,13);tile_publish(0,1,101,'?',0,13);
 assert(refreshes==3);
 tile_publish(2,1,101,' ',0,13);tile_refresh_objects();
 assert(!published&&refreshes==4);
 for(i=0;i<7*MAXEXPCHARS;i++){
  tile_publish(2,1,GLYPH_EXPLODE_OFF+(int)i,' ',0,13);
  assert(published==(i%MAXEXPCHARS==4?90:0));
  assert(!tile_frames[1][2].glyph);
 }
 tile_pile_begin();window.cury=TILE_PILE_LIMIT-1;
 tile_pile_note(-1,&o);tile_pile_note(MAXWIN,&o);tile_pile_note(0,&o);
 tile_pile_note(1,&o);assert(pile_art[window.cury]==11);
 pile_publish(NULL,window.cury,2,"more");assert(icons==1&&pages==1);
 o.oinvis=1;tile_pile_note(1,&o);assert(!pile_art[window.cury]);o.oinvis=0;
 tile_pile_note(1,&o);tile_pile_begin();assert(!pile_art[window.cury]);
 window.cury=-1;tile_pile_note(1,&o);window.cury=TILE_PILE_LIMIT;tile_pile_note(1,&o);
 pile_publish(NULL,TILE_PILE_LIMIT,1,"more");assert(icons==1);
 puts("PASS item privacy, identity, descriptor and artifact gates, cached refresh, pile bounds and resets.");
 return 0;
}
