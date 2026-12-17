#include "hack.h"
#include "bridge.h"
#include "art.h"
#ifdef NDEBUG
#error Tile QA requires active assertions
#endif
#include <assert.h>
#include <limits.h>
#ifdef SLEX_V50
#define TABLE_GAP 1
#else
#define TABLE_GAP 0
#endif
/* Unassigned rows are allowed in an edited Workshop. Stock distributions
 * require total artwork coverage, excluding the old engine's table gaps. */
static void check_id(int t){
 assert(t>=0&&t<TILE_COUNT(artwork));
#ifdef SLEX_FULL_ART
 assert(t!=0);
#endif
}
static int expected_mon(int k){
 int row=k+(TABLE_GAP&&k>=PM_MAIL_DAEMON);
#ifdef SLEX_V50
 if(k==PM_MISNAMED_STARLIT_SKY || k==PM_WRONG_NAMED_STARLIT_SKY ||
    k==PM_ERRONEOUS_STARLIT_SKY)return tileMarker[1];
#endif
 return row<NUMMONS?tileMon[row]:0;
}
int main(void){
 int g,t,hit=0,k,row,probe=DAGGER,expected,monster,j,mapped=0;
 int edges[]={S_sw_tl,S_sw_tc,S_sw_tr,S_sw_ml,S_sw_mr,S_sw_bl,S_sw_bc,S_sw_br};
 assert(TILE_COUNT(tileMon)==NUMMONS);
 assert(TILE_COUNT(tileObj)==NUM_OBJECTS);
 assert(TILE_COUNT(tileNamed)==NUM_OBJECTS);
 assert(TILE_COUNT(tileRelic)==NROFARTIFACTS+1);
 assert(TILE_COUNT(relicHue)==NROFARTIFACTS+1);
 assert(TILE_COUNT(relicType)==NROFARTIFACTS+1);
 assert(TILE_COUNT(tileBlast)==63&&TILE_COUNT(tileZap)==40);
 assert(TILE_COUNT(tileWarn)==6&&TILE_COUNT(tileMarker)==2);
 assert(TILE_COUNT(tileTerrain)==MAXPCHARS);
 assert(TILE_COUNT(roomBase)==MAXRTYPE+1&&TILE_COUNT(roomAccent)==MAXRTYPE+1);
 for(k=1;k<TILE_COUNT(artwork);k++){
  for(j=0;j<256;j++)assert(artwork[k][j]>='A'&&artwork[k][j]<='Z');
  assert(!artwork[k][256]);
 }
 for(k=1;k<=NROFARTIFACTS;k++){
  assert(relicType[k]>0&&relicType[k]<NUM_OBJECTS);
  assert(relicHue[k]==0||relicHue[k]==1);
  check_id(tileRelic[k]);
 }
 for(k=0;k<=MAXRTYPE;k++){
  assert(roomBase[k]>=0&&roomBase[k]<TILE_COUNT(artwork));
  assert(roomAccent[k]>=0&&roomAccent[k]<TILE_COUNT(artwork));
 }
 for(k=0;k<MAXPCHARS;k++)check_id(tileTerrain[k]);
 for(k=0;k<MAXEXPCHARS;k++)assert(tileBlast[k]==tileTerrain[S_explode1+k]);
 assert(tileMarker[0]>0&&tileMarker[1]>0&&tileMarker[0]!=tileMarker[1]);
 assert(HERO_TILE>0&&HERO_TILE<TILE_COUNT(artwork));
 assert(ROOM_FLOOR_ID==tileTerrain[S_room]);
 assert(!tile_choice(INT_MIN,0)&&!tile_choice(INT_MAX,1));
 assert(!tile_choice(NO_GLYPH,1)&&!tile_choice(-1,0));
 assert(tile_object_row(INT_MAX)==-1&&tile_object_row(-1)==-1);
 assert(tile_monster_row(INT_MAX)==-1&&tile_monster_row(-1)==-1);
 for(k=0;k<NUMMONS;k++){
  check_id(tileMon[k]);
  row=k+(TABLE_GAP&&k>=PM_MAIL_DAEMON);
#ifdef SLEX_V50
  if(k==PM_MISNAMED_STARLIT_SKY || k==PM_WRONG_NAMED_STARLIT_SKY ||
     k==PM_ERRONEOUS_STARLIT_SKY)row=-1;
#endif
  assert(tile_monster_row(k)==(row<NUMMONS?row:-1));
 }
 for(k=0;k<NUM_OBJECTS;k++){
  check_id(tileObj[k]);
  row=k+(TABLE_GAP&&k>=SCR_MAIL);
  assert(tile_object_row(k)==(row<NUM_OBJECTS?row:-1));
  assert(tileNamed[k]>=0&&tileNamed[k]<TILE_COUNT(artwork));
  objects[k].oc_descr_idx=k;
 }
 /* Decode each live range independently of the bridge predicates. Test
  * both states of the hero flag, including underneath transient effects. */
 for(g=0;g<MAX_GLYPH;g++){
  monster=0;
  if(g<GLYPH_PET_OFF){monster=1;expected=expected_mon(g-GLYPH_MON_OFF);}
  else if(g<GLYPH_INVIS_OFF){monster=1;expected=expected_mon(g-GLYPH_PET_OFF);}
  else if(g==GLYPH_INVIS_OFF)expected=tileMarker[0];
  else if(g<GLYPH_BODY_OFF){monster=1;expected=expected_mon(g-GLYPH_DETECT_OFF);}
  else if(g<GLYPH_RIDDEN_OFF)expected=BODY_TILE;
  else if(g<GLYPH_OBJ_OFF){monster=1;expected=expected_mon(g-GLYPH_RIDDEN_OFF);}
  else if(g<GLYPH_CMAP_OFF){
   k=g-GLYPH_OBJ_OFF;row=k+(TABLE_GAP&&k>=SCR_MAIL);
   expected=row<NUM_OBJECTS?tileObj[row]:0;
  }else if(g<GLYPH_EXPLODE_OFF)expected=tileTerrain[g-GLYPH_CMAP_OFF];
  else if(g<GLYPH_ZAP_OFF)expected=tileBlast[g-GLYPH_EXPLODE_OFF];
  else if(g<GLYPH_SWALLOW_OFF)expected=tileZap[g-GLYPH_ZAP_OFF];
  else if(g<GLYPH_WARNING_OFF)expected=tileTerrain[edges[(g-GLYPH_SWALLOW_OFF)%8]];
  else expected=tileWarn[g-GLYPH_WARNING_OFF];
  t=tile_choice(g,0);
  assert(t==expected&&t>=0&&t<TILE_COUNT(artwork));
  assert(tile_choice(g,1)==(monster?HERO_TILE:expected));
  if(t)hit++;
  if(g>=GLYPH_EXPLODE_OFF&&t)mapped++;
 }
#ifdef SLEX_FULL_ART
 assert(hit==MAX_GLYPH-5*TABLE_GAP);
 assert(mapped==MAX_GLYPH-GLYPH_EXPLODE_OFF);
#endif
 assert(tile_choice(GLYPH_CMAP_OFF+S_upstair,0)==tileTerrain[S_upstair]);
 assert(tile_choice(GLYPH_CMAP_OFF+S_dnstair,0)==tileTerrain[S_dnstair]);
 for(k=0;k<NUM_OBJECTS;k++){
  objects[probe].oc_descr_idx=k;
  row=tile_object_row(k);
  assert(tile_choice(GLYPH_OBJ_OFF+probe,0)==(row<0?0:tileObj[row]));
 }
 objects[probe].oc_descr_idx=-1;
 assert(!tile_choice(GLYPH_OBJ_OFF+probe,0));
 objects[probe].oc_descr_idx=NUM_OBJECTS;
 assert(!tile_choice(GLYPH_OBJ_OFF+probe,0));
 printf("PASS: %d glyph IDs plus boundary values. %d mapped including variants and generic corpses. Tested %d appearance redirects and %d monster rows, table gap %d. %d runtime effect glyphs mapped.\n",MAX_GLYPH,hit,NUM_OBJECTS,NUMMONS,TABLE_GAP,mapped);
 return 0;
}
