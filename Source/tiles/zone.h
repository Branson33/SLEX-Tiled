/* Only the engine thread reads visibility. Never consult the undisplayed
 * terrain content, trap table, object chain or monster pointers here. */
extern unsigned long tile_message_serial;
extern void tile_ground(const int *);
static int active_number,active_type,active_branch,active_depth;
static int zone_published;
static void zone_blank(void){
 static const int empty[79*21]={0};
 if(zone_published)tile_ground(empty);
 zone_published=0;
}
static void zone_clear(void){
 active_number=active_type=0;
 zone_blank();
}
static int zone_member(int n){
 unsigned i;
 for(i=0;i<sizeof u.urooms && u.urooms[i];i++)
  if((unsigned char)u.urooms[i]==n)return 1;
 return 0;
}
void zone_leave(int newlevel){
 if(newlevel || !active_number || !zone_member(active_number))zone_clear();
}
static int zone_obscured(void){
 return !youmonst.data || !viz_array || u.uswallow || Blind || Hallucination ||
        FunnyHallu || MessagesSuppressed || PlayerUninformation || ThereIsNoLite;
}
void zone_enter(int index0,int kind,unsigned long before){
 if(index0<0||index0>=2*(MAXNROFROOMS+1)||kind<2||kind>MAXRTYPE||
    kind>=(int)(sizeof roomBase/sizeof *roomBase)||kind>=(int)(sizeof roomAccent/sizeof *roomAccent)||
    !roomBase[kind]||!roomAccent[kind]||before==tile_message_serial||zone_obscured()||
    !zone_member(index0+ROOMOFFSET)||rooms[index0].rtype!=kind)return;
 active_number=index0+ROOMOFFSET;active_type=kind;
 active_branch=u.uz.dnum;active_depth=u.uz.dlevel;
}
static void zone_sync(void){
 int x,y,map[21*79]={0};
 if(!active_number)return;
 if(active_number && (active_branch!=u.uz.dnum||active_depth!=u.uz.dlevel||
    !zone_member(active_number)||rooms[active_number-ROOMOFFSET].rtype!=active_type))
   zone_clear();
 if(!active_number || zone_obscured()){zone_blank();return;}
 {
  for(y=0;y<21;y++)for(x=1;x<=79;x++)
   if(cansee(x,y)&&levl[x][y].roomno==active_number)
    map[y*79+x-1]=((x+2*y)%5?roomBase:roomAccent)[active_type];
 }
 tile_ground(map);zone_published=1;
}
static unsigned tile_tone(int glyph,int color,unsigned flags0){
 int k;
 if(glyph<GLYPH_CMAP_OFF)return flags0;
 k=glyph-GLYPH_CMAP_OFF;
 if(color>=0&&color<16&&color!=NO_COLOR){
  if((k>=S_vwall&&k<=S_trwall)||k==S_corr||k==S_litcorr||
     ((k==S_upstair||k==S_dnstair)&&color==CLR_BRIGHT_MAGENTA))
     flags0|=((unsigned)(1+color)<<16);
 }
 return flags0;
}
