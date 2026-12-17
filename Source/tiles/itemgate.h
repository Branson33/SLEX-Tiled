/* The map contains synthetic, detected and remembered glyphs. Only map_object
 * can certify a real current floor object. Cache its numeric ID, never a pointer.
 * Re-check the actual top object and visibility on the game thread. */
static unsigned long item_source[ROWNO][COLNO];
void tile_origin(int x,int y,unsigned long id){
 if(x>0&&x<COLNO&&y>=0&&y<ROWNO)item_source[y][x]=id;
}
static int tile_identified(int base,struct obj *o,int t){
 int a,row;
 if(!base||t<0||t>=NUM_OBJECTS||!o||o->otyp!=t||!o->dknown||
    o->oinvis||o->oinvisreal||zone_obscured()||UninformationXtra)return base;
 row=tile_object_row(t);
 if(row<0)return base;
 a=o->oartifact;
 if(a>0&&a<=NROFARTIFACTS&&a<(int)(sizeof(tileRelic)/sizeof(tileRelic[0]))&&
    !o->fakeartifact&&relicType[a]==row&&tileRelic[a]&&o->known&&
    (objects[t].oc_descr_idx==t||relicHue[a])&&
    obj_is_pname(o)&&!undiscovered_artifact(a)&&
    artiname(a)&&!strcmp(ONAME(o),artiname(a)))return tileRelic[a];
 /* Keep the in-game color or inscription when this appearance was shuffled. */
 if(objects[t].oc_descr_idx==t&&objects[t].oc_name_known&&tileNamed[row]&&
    (!objects[t].oc_unique||o->known))return tileNamed[row];
 return base;
}
static int tile_visible(int g,int hero,int x,int y){
 int base=tile_choice(g,hero),t;
 struct obj *o;
 if(!base||!glyph_is_normal_object(g))return base;
 /* No appearance hint when the game explicitly hides the description. */
 if(youmonst.data && !program_state.gameover && (PlayerUninformation||UninformationXtra))return 0;
 if(!isok(x,y)||!item_source[y][x]||program_state.gameover||
    !viz_array||!cansee(x,y))return base;
 t=g-GLYPH_OBJ_OFF;
 o=level.objects[x][y];
 if(!o||o->o_id!=item_source[y][x]||o->where!=OBJ_FLOOR||o->ox!=x||o->oy!=y)return base;
 return tile_identified(base,o,t);
}
/* Remember only values already published by the tty, never pointers.
 * SLEX can use its random number generator when choosing a tty glyph color.
 * Refresh an unchanged glyph's artwork without calling mapglyph again. */
struct tile_object_frame {
 int glyph,ch,tile;
 unsigned flags0;
};
static struct tile_object_frame tile_frames[ROWNO][COLNO];
void tile_forget_objects(void){
 memset(item_source,0,sizeof item_source);
 memset(tile_frames,0,sizeof tile_frames);
}
static void tile_publish(int x,int y,int g,int ch,int hero,unsigned flags0){
 struct tile_object_frame *f;
 int tile,center;
 if(x<=0||x>=COLNO||y<0||y>=ROWNO)return;
 f=&tile_frames[y][x];
 /* The engine uses a literal space for S_explode5. Only an emitted
  * explosion center may draw there. Other blank cells stay blank. */
 center=glyph_is_explosion(g)&&(g-GLYPH_EXPLODE_OFF)%MAXEXPCHARS==S_explode5-S_explode1;
 tile=ch==' '&&!center?0:tile_visible(g,hero,x,y);
 f->glyph=ch!=' '&&glyph_is_normal_object(g)?g:0;
 f->ch=ch;f->tile=tile;f->flags0=flags0;
 tile_cell(x-1,y,ch,tile,hero,flags0);
}
void tile_refresh_objects(void){
 int x,y,tile;
 struct tile_object_frame *f;
 if(program_state.gameover||!youmonst.data||!viz_array)return;
 for(y=0;y<ROWNO;y++)for(x=1;x<COLNO;x++){
  f=&tile_frames[y][x];
  if(!f->glyph||glyph_at(x,y)!=f->glyph)continue;
  tile=tile_visible(f->glyph,0,x,y);
  if(tile!=f->tile){
   f->tile=tile;
   tile_cell(x-1,y,f->ch,tile,0,f->flags0);
  }
 }
}
#define TILE_PILE_LIMIT 4096
static int pile_art[TILE_PILE_LIMIT];
void tile_pile_begin(void){memset(pile_art,0,sizeof pile_art);}
void tile_pile_note(int w,struct obj *o){
 int row,t,base;
 if(w<0||w>=MAXWIN||!wins[w])return;
 row=wins[w]->cury;
 if(row<0||row>=TILE_PILE_LIMIT)return;
 pile_art[row]=0;
 if(!o||!o->dknown||o->oinvis||o->oinvisreal||o->where!=OBJ_FLOOR||
    o->ox!=u.ux||o->oy!=u.uy||zone_obscured()||UninformationXtra)return;
 t=o->otyp;
 if(t<0||t>=NUM_OBJECTS)return;
 base=tile_choice(GLYPH_OBJ_OFF+t,0);
 pile_art[row]=tile_identified(base,o,t);
}
extern void tile_page_icons(int *,int);
static void pile_publish(char **lines,int off,int n,const char *prompt){
 tile_page(lines,n,prompt);
 if(n>0&&off>=0&&off<TILE_PILE_LIMIT)
  tile_page_icons(pile_art+off,n>TILE_PILE_LIMIT-off?TILE_PILE_LIMIT-off:n);
}
