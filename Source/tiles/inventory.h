/* The tty owns object order, labels, quantities, selection and key bindings.
 * These snapshots are copied synchronously. No pointers reach the GUI. */
extern void tile_inventory(char **,int *,int,const char *,int);
extern void tile_pickup(char **,int *,int,const char *,int);
extern void tile_sheet(int,char **,int *,int,const char *,int);
extern void tile_joined(const char *);
#define SHEET_MENU 3
#define SHEET_TEXT 4
/* Each specialized selector can open another window. A child may return
 * early without ever reaching display_nhwindow. Only pop a visible sheet
 * when its matching display actually ran. */
struct inv_context { int target,active,pickup; };
static struct inv_context inv_top={-1,-1,0},inv_stack[MAXWIN];
static int inv_depth;
#define INV_ROWS 256
/* tty_end_menu truncates text for its own console width. Keep a private
 * copy for each clipped label, including beyond the first few pages. */
struct inv_saved {
 const tty_menu_item *key;
 struct inv_saved *next;
 char label[1];
};
static struct inv_saved *inv_labels[MAXWIN];
static int sheet_pages[MAXWIN];
/* raw_print() may precede a blocking tty_wait_synch(). Keep the last
 * screenful in the engine's own sequence, which resets at display or wait.
 * No call into the renderer is made while the tty is starting up. */
static char sheet_messages[INV_ROWS][BUFSZ];
static void sheet_raw(int sequence,const char *str){
 if(sequence>0)
  snprintf(sheet_messages[(sequence-1)%INV_ROWS],BUFSZ,"%s",str?str:"");
}
static void sheet_warnings(int sequence,const char *prompt){
 char *lines[INV_ROWS];
 int i,n=sequence<INV_ROWS?sequence:INV_ROWS;
 for(i=0;i<n;i++)lines[i]=sheet_messages[(sequence-n+i)%INV_ROWS];
 tile_sheet(SHEET_TEXT,lines,NULL,n,prompt,1);
}
/* Save and restore print their label and each progress dot directly to
 * WIN_MAP. Send the same text to the message area, never to map cells. */
static void sheet_progress(const char *str){
 static char progress[BUFSZ];
 size_t n;
 if(strcmp(str,"."))snprintf(progress,sizeof progress,"%s",str);
 else if((n=strlen(progress))+1<sizeof progress){
  progress[n]='.';progress[n+1]=0;
 }
 tile_joined(progress);
}
static void sheet_release(int window){
 while(inv_labels[window]){
  struct inv_saved *old=inv_labels[window];
  inv_labels[window]=old->next;
  free((void *)old);
 }
 sheet_pages[window]=0;
}
/* A file can arrive one bufferful at a time in tty_putstr(). Each batch
 * starts at row zero, while display_nhwindow can also page within a buffer.
 * Drop only the tty style byte. Never change or retain the engine's rows. */
static void sheet_text(int window,struct WinDesc *cw,int first,int n,const char *prompt){
 char *lines[INV_ROWS];
 int i;
 if(n>INV_ROWS)n=INV_ROWS;
 for(i=0;i<n;i++){
  char *row=cw->data[first+i];
  lines[i]=row?row+1:"";
 }
 /* An empty page may still ask for input. Zero rows means close. */
 if(n<=0){lines[0]="";n=1;}
 tile_sheet(SHEET_TEXT,lines,NULL,n,prompt,++sheet_pages[window]);
}
static void inv_notify(char **lines,int *icons,int n,const char *prompt,int page){
 if(inv_top.pickup)tile_pickup(lines,icons,n,prompt,page);
 else tile_inventory(lines,icons,n,prompt,page);
}
static void inv_register(int id,int floor_list){
 if(id>=0){
  /* There can be at most MAXWIN live, distinct tty windows. */
  if(inv_depth<MAXWIN){
   inv_stack[inv_depth]=inv_top;
   inv_top.target=id;
   inv_top.active=-1;
   inv_top.pickup=floor_list;
  }
  ++inv_depth;
 }else if(inv_depth>0 && --inv_depth<MAXWIN){
  if(inv_top.active>=0)inv_notify(NULL,NULL,0,NULL,0);
  inv_top=inv_stack[inv_depth];
 }
}
void tile_inventory_id(int id){inv_register(id,0);}
void tile_pickup_id(int id){inv_register(id,id>=0);}
static void inv_save(int window,tty_menu_item *entry){
  size_t length=strlen(entry->str);
  struct inv_saved *saved;
  if(length>BUFSZ-1)length=BUFSZ-1;
  saved=(struct inv_saved *)malloc(sizeof *saved+length);
  if(!saved)return; /* The shortened tty string is still valid. */
  saved->key=entry;saved->next=inv_labels[window];
  memcpy(saved->label,entry->str,length);
  saved->label[length]=0;
  inv_labels[window]=saved;
}
static const char *inv_label(int window,const tty_menu_item *entry){
 const struct inv_saved *saved;
 for(saved=inv_labels[window];saved;saved=saved->next)
  if(saved->key==entry)return saved->label;
 return entry->str;
}
static int inv_picture(const tty_menu_item *entry){
 int g=entry->glyph,t;
 struct obj *o;
 if(!entry->selector||g<0||g>=MAX_GLYPH||!glyph_is_object(g)||
    zone_obscured()||UninformationXtra||program_state.gameover)return 0;
 t=glyph_is_body(g)?CORPSE:g-GLYPH_OBJ_OFF;
 if(inv_top.pickup){
  /* Floor selectors are assigned per page. Compare the menu identifier
   * against live objects here, never against the player's inventory letters. */
  if(!isok(u.ux,u.uy))return 0;
  for(o=level.objects[u.ux][u.uy];o;o=o->nexthere)
   if(o==entry->identifier.a_obj)break;
  if(!o||o->where!=OBJ_FLOOR||o->ox!=u.ux||o->oy!=u.uy)return 0;
 }else{
  for(o=invent;o;o=o->nobj)if(o->invlet==entry->identifier.a_char)break;
  if(!o||o->where!=OBJ_INVENT)return 0;
 }
 if(o->otyp!=t||!o->dknown||o->oinvis||o->oinvisreal)return 0;
 return tile_identified(tile_choice(g,0),o,t);
}
static void inv_publish(int window,tty_menu_item *it,tty_menu_item *end,const char *prompt,
                        int page,int counting,long count){
 static char labels[INV_ROWS][BUFSZ+48];
 char *lines[INV_ROWS],suffix[QBUFSZ+48];
 int n=0,ids[INV_ROWS];
 for(;it && it!=end && n<INV_ROWS;it=it->next,n++){
  const char *name=inv_label(window,it);
  int selected=it->identifier.a_void && it->selected;
  lines[n]=labels[n];
  if(it->selector&&selected&&it->count>=0)
   snprintf(lines[n],sizeof labels[n],"%c # [%ld] %s",it->selector,(long)it->count,name);
  else if(it->selector)
   snprintf(lines[n],sizeof labels[n],"%c %c %s",it->selector,selected?'+':'-',name);
  else snprintf(lines[n],sizeof labels[n],"%s",name);
  /* Generic menus can encode arbitrary integers, pointers or characters.
   * Only look up icons for a positively identified, live item selector. */
  ids[n]=window==inv_top.active?inv_picture(it):0;
 }
 if(counting){
  snprintf(suffix,sizeof suffix,"%s   Count %ld",prompt?prompt:"",count);
  prompt=suffix;
 }
 if(!n){lines[0]="";ids[0]=0;n=1;}
 if(window==inv_top.active)inv_notify(lines,ids,n,prompt,page);
 else tile_sheet(SHEET_MENU,lines,ids,n,prompt,page);
}
