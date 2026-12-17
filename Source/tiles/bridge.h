#include "classic.h"
/* Reject incompatible generated tables at compile time in either binary.
 * Keep the 79x21 map and renderer in lockstep until both support BIGSLEX. */
#define TILE_COUNT(a) ((int)(sizeof(a)/sizeof((a)[0])))
typedef char tile_require_live_tables[
 (TILE_COUNT(tileObj)==NUM_OBJECTS && TILE_COUNT(tileNamed)==NUM_OBJECTS &&
  TILE_COUNT(tileTerrain)==MAXPCHARS && TILE_COUNT(tileMon)==NUMMONS &&
  TILE_COUNT(tileBlast)==MAXEXPCHARS*EXPL_MAX && MAXEXPCHARS==9 &&
  EXPL_DARK==0 && EXPL_NOXIOUS==1 && EXPL_MUDDY==2 && EXPL_WET==3 &&
  EXPL_MAGICAL==4 && EXPL_FIERY==5 && EXPL_FROSTY==6 &&
  S_explode1==MAXPCHARS-MAXEXPCHARS && S_explode9==MAXPCHARS-1 &&
  S_explode2==S_explode1+1 && S_explode3==S_explode1+2 &&
  S_explode4==S_explode1+3 && S_explode5==S_explode1+4 &&
  S_explode6==S_explode1+5 && S_explode7==S_explode1+6 &&
  S_explode8==S_explode1+7 && S_hbeam==S_vbeam+1 &&
  S_lslant==S_vbeam+2 && S_rslant==S_vbeam+3 &&
  S_sw_tc==S_sw_tl+1 && S_sw_tr==S_sw_tl+2 && S_sw_ml==S_sw_tl+3 &&
  S_sw_mr==S_sw_tl+4 && S_sw_bl==S_sw_tl+5 && S_sw_bc==S_sw_tl+6 &&
  S_sw_br==S_sw_tl+7 && S_sw_br<S_explode1 &&
  TILE_COUNT(tileZap)==NUM_ZAP*4 && TILE_COUNT(tileWarn)==WARNCOUNT &&
  TILE_COUNT(tileMarker)==2 &&
  TILE_COUNT(tileRelic)==NROFARTIFACTS+1 && TILE_COUNT(relicType)==TILE_COUNT(tileRelic) &&
  TILE_COUNT(relicHue)==TILE_COUNT(tileRelic) && COLNO==80 && ROWNO==21) ? 1 : -1];
extern void tile_cell(int,int,int,int,int,unsigned);
extern void tile_reset(void);
extern void tile_menu(int);
extern void tile_start(int,int);
/* The 5.0 compatibility binary preserves the original game tables. Translate
 * their indices for presentation only, after the engine chooses the visible
 * descriptor. Never change an object or a glyph stored in an old game. */
static int tile_object_row(int k){
 if(k<0 || k>=NUM_OBJECTS)return -1;
#ifdef SLEX_V50
 if(k>=SCR_MAIL)++k;
#endif
 return k<NUM_OBJECTS?k:-1;
}
#ifdef SLEX_V50
static int tile_unknown_sky(int k){
 /* The old engine writes these three randomized sky names and traits
  * by unshifted PM constants. Their physical rows contain other species.
  * Use the same anonymous marker for all three. */
 return k==PM_MISNAMED_STARLIT_SKY || k==PM_WRONG_NAMED_STARLIT_SKY || k==PM_ERRONEOUS_STARLIT_SKY;
}
#endif
static int tile_monster_row(int k){
 if(k<0 || k>=NUMMONS)return -1;
#ifdef SLEX_V50
 if(tile_unknown_sky(k))return -1;
 if(k>=PM_MAIL_DAEMON)++k;
#endif
 return k<NUMMONS?k:-1;
}
static int tile_choice(int g,int hero){
 int k;
 if(g<0||g>=MAX_GLYPH)return 0;
 /* The first explosion overlaps the final nine cmap slots. Never index
  * terrain beyond them or use the swallowed monster's high bits. */
 if(glyph_is_warning(g))return tileWarn[g-GLYPH_WARNING_OFF];
 if(glyph_is_swallow(g))return tileTerrain[S_sw_tl+glyph_to_swallow(g)];
 if(glyph_is_zap_beam(g))return tileZap[g-GLYPH_ZAP_OFF];
 if(glyph_is_explosion(g))return tileBlast[g-GLYPH_EXPLODE_OFF];
 if(glyph_is_invisible(g))return tileMarker[0];
 if(g>=GLYPH_CMAP_OFF && g<GLYPH_EXPLODE_OFF)return tileTerrain[g-GLYPH_CMAP_OFF];
 if(glyph_is_monster(g)){
  if(hero)return HERO_TILE;
  k=tile_monster_row(glyph_to_mon(g));
  if(k>=0&&k<NUMMONS)return tileMon[k];
#ifdef SLEX_V50
  if(tile_unknown_sky(glyph_to_mon(g)))return tileMarker[1];
#endif
 }
 if(glyph_is_body(g))return BODY_TILE;
 if(glyph_is_normal_object(g)){
  if(tile_object_row(g-GLYPH_OBJ_OFF)<0)return 0;
  k=tile_object_row(objects[g-GLYPH_OBJ_OFF].oc_descr_idx);
  return k>=0&&k<NUM_OBJECTS?tileObj[k]:0;
 }
 return 0;
}
extern void tile_letter(int,int,int);
extern void tile_page(char **,int,const char *);
