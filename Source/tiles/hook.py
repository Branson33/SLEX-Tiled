"""Install the tile port in a fresh source tree. Run from the game root.

Every edit is restricted to the expected function or a unique signature.
Check all six inputs before replacing any file, even with python -O.
"""
from pathlib import Path
import re

def change(text, old, new, scope, expected=1):
    count=text.count(old)
    if count!=expected:
        raise ValueError(f'{scope} expected {expected} matches, found {count} for {old[:80]!r}')
    return text.replace(old,new)

class Source:
    def __init__(self,path):
        self.path=Path(path)
        self.raw=self.path.read_bytes()
        self.newline='\r\n' if b'\r\n' in self.raw else '\n'
        self.s=self.raw.decode('latin1').replace(self.newline,'\n')
        if '/* SLEX tile hooks */' in self.s:
            raise ValueError(f'{path} already has tile hooks. Use a fresh source tree.')
    def edit(self,fn,old,new,expected=1):
        starts=list(re.finditer(r'^'+re.escape(fn)+r'\(',self.s,re.M))
        if len(starts)!=1:
            raise ValueError(f'{self.path} expected one {fn} definition, found {len(starts)}')
        i=starts[0].start()
        j=self.s.index('\n}',i)+2
        body=self.s[i:j]
        if '\n{\n' not in body:
            raise ValueError(f'Unexpected body in {self.path} {fn}')
        self.s=self.s[:i]+change(body,old,new,f'{self.path} {fn}',expected)+self.s[j:]
    def replace(self,old,new):
        self.s=change(self.s,old,new,str(self.path))
    def write(self):
        out='/* SLEX tile hooks */\n'+self.s
        self.path.write_bytes(out.replace('\n',self.newline).encode('latin1'))

def install():
    tty=Source('win/tty/wintty.c')
    topl=Source('win/tty/topl.c')
    pickup=Source('src/pickup.c')
    invent=Source('src/invent.c')
    hack=Source('src/hack.c')
    display=Source('src/display.c')
    tty.replace('void\ntty_init_nhwindows(argcp,argv)', '''#include "bridge.h"
#include "zone.h"
#include "itemgate.h"
#include "inventory.h"
#ifdef WIN32CON
ORACLE_CAPTURE
#else
#define oracle_sync() ((void)0)
#endif
extern void tile_equipment(int,int,int);
static int held_icon(struct obj *o,int shield,int *fallback){
    int t,row,visible;
    if(!o||o->where!=OBJ_INVENT||!o->dknown||o->oinvis||o->oinvisreal)return 0;
    t=o->otyp;
    if(t<0||t>=NUM_OBJECTS)return 0;
    if(shield ? !is_shield(o) : (o->oclass!=WEAPON_CLASS&&!is_weptool(o)))return 0;
    row=tile_object_row(objects[t].oc_descr_idx);
    if(row<0)return 0;
    visible=tileObj[row];
    *fallback=visible;
    return tile_identified(visible,o,t);
}
static void publish_gear(void){
    int w=0,s=0,base=0,unused=0;
    if(!program_state.gameover && !restoring && !zone_obscured() &&
       !UninformationXtra && !Upolyd && !nohands(youmonst.data)){
        w=held_icon(uwep,0,&base);
        s=held_icon(uarms,1,&unused);
    }
    tile_equipment(w,s,base);
}
static int pile_window = -1;
static int tile_pending_clear;
static int tile_menu_redraw;
/* A full-screen menu dismisses through docrt(). It stages the level
 * without printing it. Preserve the view for an immediate next menu,
 * and clear it at the game's next glyph flush without generating extra
 * glyphs or advancing its RNG. Non-menu resets still happen at once. */
void tile_before_flush(void){
    publish_gear();
    if(tile_pending_clear){
        tile_pending_clear=0;
        zone_blank();
        tile_reset();
    }
}
void tile_after_flush(void){oracle_sync();}
void tile_pile_id(int id){
    pile_window=id;
    tile_page(NULL,id>=0?-1:0,NULL);
}

void
tty_init_nhwindows(argcp,argv)'''.replace('ORACLE_CAPTURE',Path(__file__).with_name('oracle.inc').read_text('ascii')))
    tty.edit('tty_init_nhwindows','tty_display_nhwindow(BASE_WINDOW, FALSE);\n}',
             'tty_display_nhwindow(BASE_WINDOW, FALSE);\n    tile_start(ttyDisplay->cols,ttyDisplay->rows);\n}')
    tty.edit('tty_clear_nhwindow','switch(cw->type)', '''if(cw->type==NHW_MAP){
        tile_forget_objects();
        tile_pending_clear=1;
        if(!tile_menu_redraw && inv_top.active<0 && pile_window<0)tile_before_flush();
    }
    if(cw->type==NHW_MESSAGE || cw->type==NHW_MAP || cw->type==NHW_BASE)
        tile_letter(-1,0,0);
    switch(cw->type)''')
    # A full-screen dialog may dismiss *after* its input loop has returned.
    # Keep the old map until docrt's staged replacement is actually flushed.
    tty.edit('erase_menu_or_text','docrt();','{ ++tile_menu_redraw; docrt(); --tile_menu_redraw; }')
    # Only pickup() supplies this private marker. Remove it before passing
    # the options to any normal game code. No reliance on translated prompts.
    pickup.s='''#define SLEX_QUERY_PICKUP 0x40000000
extern void tile_pickup_id(int);
'''+pickup.s
    pickup.edit('pickup','traverse_how|','traverse_how|SLEX_QUERY_PICKUP|',3)
    pickup.edit('query_objlist','boolean printed_type_name;', '''boolean printed_type_name;
        int tile_floor_pick=(qflags & SLEX_QUERY_PICKUP) && (qflags & BY_NEXTHERE) &&
                isok(u.ux,u.uy) && olist && olist==level.objects[u.ux][u.uy];
        qflags &= ~SLEX_QUERY_PICKUP;''')
    # Register after early exits for single objects, danger and empty lists.
    # Wait through the tty dismissal, then close before game objects can move.
    seq='end_menu(win, qstr);\n\tn = select_menu(win, how, pick_list);'
    pickup.edit('query_objlist',seq,'''if(tile_floor_pick)tile_pickup_id(win);
        '''+seq+'''
        if(tile_floor_pick)tile_pickup_id(-1);''')
    # Traditional mode's ':' preview uses a separate text list.
    pickup.edit('simple_look','putstr(tmpwin, 0, "");','''if(here){extern void tile_pile_begin(void);tile_pile_begin();}
            putstr(tmpwin, 0, "");''')
    pickup.edit('simple_look','putstr(tmpwin, 0, doname(otmp));','''{
                    char *label=doname(otmp);
                    if(here){extern void tile_pile_note(int,struct obj *);tile_pile_note(tmpwin,otmp);}
                    putstr(tmpwin,0,label);
                }''')
    pickup.edit('simple_look','display_nhwindow(tmpwin, TRUE);\n\t    destroy_nhwindow(tmpwin);','''{
                extern void tile_pile_id(int);
                if(here)tile_pile_id(tmpwin);
                display_nhwindow(tmpwin,TRUE);
                destroy_nhwindow(tmpwin);
                if(here)tile_pile_id(-1);
            }''')
    # Register only real inventory menus. Keep the tty's own rows, glyphs,
    # key handling and page boundaries, including when asking for a count.
    inv_call='end_menu(win, (char *) 0);\n\n\tn = select_menu(win, want_reply ? PICK_ONE : PICK_NONE, &selected);'
    if invent.s.count(inv_call.split('\t')[-1])!=1:
        raise ValueError('src/invent.c expected a single inventory selection call')
    invent.replace(inv_call,'''{
            extern void tile_inventory_id(int);
            tile_inventory_id(win);
            '''+inv_call+'''
            tile_inventory_id(-1);
        }''')
    clip='curr->str[strlen(curr->str) - (len - ttyDisplay->cols)] = 0;'
    tty.edit('tty_end_menu',clip,'inv_save(window,curr);\n            '+clip)
    # Clipped labels and streamed text numbering belong to the window, not
    # the last selector opened. Clear them on both reuse and destruction.
    for fn,flag in (('tty_clear_nhwindow','FALSE'),('tty_destroy_nhwindow','TRUE')):
        release=f'free_window_info(cw, {flag});'
        tty.edit(fn,release,'sheet_release(window);\n    '+release)
    tty.edit('tty_exit_nhwindows','wins[i] = 0;', 'sheet_release(i);\n            wins[i] = 0;')
    tty.edit('tty_display_nhwindow','register struct WinDesc *cw = 0;',
             'register struct WinDesc *cw = 0;\n    int sheet_kind = 0;')
    wipe='if(cw->offx == 10 || cw->maxrow >= (int) ttyDisplay->rows) {'
    tty.edit('tty_display_nhwindow',wipe,'''if(window==inv_top.target && cw->type==NHW_MENU && !cw->data &&
           cw->maxrow>0 && !program_state.gameover && youmonst.data){
            if(inv_top.active!=window){
                inv_top.active=window;
                inv_notify(NULL,NULL,-1,NULL,0);
            }
        }else if(window!=pile_window){
            sheet_kind=(cw->data || !cw->maxrow) ? SHEET_TEXT : SHEET_MENU;
            tile_menu(1);
            tile_sheet(sheet_kind,NULL,NULL,-1,NULL,0);
        }
        '''+wipe)
    for wait in ('dmore(cw, resp);','xwaitforspace(resp);'):
        tty.edit('process_menu_window',wait,'''inv_publish(window,page_start,page_end,cw->morestr,curr_page+1,counting,count);
            '''+wait)
    # Both processors are blocking. Pair the callbacks outside them so that
    # Escape, hangup, automore and streamed file pages unwind the same way.
    tty.edit('tty_display_nhwindow','process_menu_window(window, cw);',
             '''process_menu_window(window, cw);
        if(sheet_kind){
            tile_sheet(sheet_kind,NULL,NULL,0,NULL,0);
            tile_menu(-1);
        }''')
    tty.edit('process_text_window','dmore(cw, quitchars);','''if(window==pile_window){
            if(n>0)pile_publish(cw->data+i-n,i-n,n,cw->morestr ? cw->morestr : defmorestr);
        }else sheet_text(window,cw,i-n,n,cw->morestr ? cw->morestr : defmorestr);
        dmore(cw, quitchars);''',2)
    # The only direct WIN_MAP strings are the save/restore progress labels
    # and dots. A warning can also bypass normal windows and wait for Enter.
    tty.edit('tty_putstr','case NHW_MAP:', 'case NHW_MAP:\n        sheet_progress(str);')
    for fn in ('tty_raw_print','tty_raw_print_bold'):
        tty.edit(fn,'if(ttyDisplay) ttyDisplay->rawprint++;',
                 'if(ttyDisplay){ ttyDisplay->rawprint++; sheet_raw(ttyDisplay->rawprint,str); }')
    tty.edit('tty_wait_synch','getret();','''int show_raw=ttyDisplay && ttyDisplay->rawprint>0 && iflags.window_inited && youmonst.data;
        if(show_raw){
            tile_menu(1);
            tile_sheet(SHEET_TEXT,NULL,NULL,-1,NULL,0);
#ifdef WIN32CON
            sheet_warnings(ttyDisplay->rawprint,"Hit <Enter> to continue.");
#else
            sheet_warnings(ttyDisplay->rawprint,iflags.cbreak?"Hit space to continue: ":"Hit return to continue: ");
#endif
        }
        getret();
        if(show_raw){
            tile_sheet(SHEET_TEXT,NULL,NULL,0,NULL,0);
            tile_menu(-1);
        }''')
    tty.edit('tty_print_glyph','mapglyph(glyph, &ch, &color, &special, x, y);',
             '''mapglyph(glyph, &ch, &color, &special, x, y);
    if(window==WIN_MAP && isok(x,y)){
        int hero=(x==u.ux && y==u.uy && glyph_is_monster(glyph) && !glyph_is_pet(glyph));
        tile_publish(x,y,glyph,ch,hero,tile_tone(glyph,color,special));
    }''')
    for fn in ('tty_nhgetch','tty_nh_poskey'):
        tty.edit(fn,'(void) fflush(stdout);','zone_sync(); oracle_sync();\n    (void) fflush(stdout);')
    tty.edit('docorner','for (y = 0; y < ymax; y++) {',
             'if(xmin<=1 && ymax>0) tile_letter(-1,0,0);\n    for (y = 0; y < ymax; y++) {')

    # Scope the pile to the read-only menu in look_here, never a selection menu.
    invent.edit('look_here','"Things that are here:");\n\t    for ( ; otmp; otmp = otmp->nexthere)',
                '''"Things that are here:");
            { extern void tile_pile_begin(void); tile_pile_begin(); }
            for ( ; otmp; otmp = otmp->nexthere)''')
    invent.edit('look_here','putstr(tmpwin, 0, doname(otmp));','''{
                    extern void tile_pile_note(int,struct obj *);
                    char *display_name=doname(otmp);
                    tile_pile_note(tmpwin,otmp);
                    putstr(tmpwin,0,display_name);
                }''')
    invent.edit('look_here','display_nhwindow(tmpwin, TRUE);\n\t    destroy_nhwindow(tmpwin);','''{
                extern void tile_pile_id(int);
                tile_pile_id(tmpwin);
                display_nhwindow(tmpwin, TRUE);
                destroy_nhwindow(tmpwin);
                tile_pile_id(-1);
            }''')

    # Count actual presentations, not calls to pline suppressed by the game.
    topl.s='''unsigned long tile_message_serial;
extern void tile_letter(int,int,int);
extern void tile_joined(const char *);
'''+topl.s
    topl.edit('redotoplin','home();','++tile_message_serial;\n        tile_letter(-1,0,0);\n        home();')
    topl.edit('redotoplin','g_putch((int)*str++);',
              'tile_letter(0,0,(unsigned char)*str);\n                g_putch((int)*str++);')
    topl.edit('addtopl','tty_curs(BASE_WINDOW,cw->curx+1,cw->cury);',
              '++tile_message_serial;\n    tty_curs(BASE_WINDOW,cw->curx+1,cw->cury);')
    anchor='#ifdef WIN32CON\n    (void) putchar(c);\n#endif\n\tttyDisplay->curx++;'
    topl.edit('topl_putsym',anchor,'        tile_letter(ttyDisplay->curx,ttyDisplay->cury,(unsigned char)c);\n'+anchor)
    topl.edit('more','ttyDisplay->toplin = 0;\n    ttyDisplay->inmore = 0;',
              'tile_letter(-1,0,0);\n    ttyDisplay->toplin = 0;\n    ttyDisplay->inmore = 0;')
    topl.edit('update_topl','if(!(cw->flags & WIN_STOP))\n\t\t    addtopl(bp);','''if(!(cw->flags & WIN_STOP)) {
                    addtopl(bp);
                    if (!cw->cury) tile_joined(toplines);
                }''')

    hack.s='''extern unsigned long tile_message_serial;
extern void zone_leave(int);
extern void zone_enter(int,int,unsigned long);
'''+hack.s
    hack.edit('check_special_room','move_update(newlev);','move_update(newlev);\n        zone_leave(newlev);')
    hack.edit('check_special_room','if (*u.ushops_entered)\n\t    u_entered_shop(u.ushops_entered);',
              '''if (*u.ushops_entered){
            int shopid=(unsigned char)u.ushops_entered[0]-ROOMOFFSET;
            unsigned long before_shop=tile_message_serial;
            u_entered_shop(u.ushops_entered);
            if(shopid>=0 && shopid<2*(MAXNROFROOMS+1))
                zone_enter(shopid,rooms[shopid].rtype,before_shop);
        }''')
    hack.edit('check_special_room','/* Did we just enter some other special room? */',
              '''unsigned long before_room=tile_message_serial;
            /* Did we just enter some other special room? */''')
    hack.edit('check_special_room','if (rt != 0) {',
              'zone_enter(roomno,rooms[roomno].rtype,before_room);\n            if (rt != 0) {')

    # An ordinary show_glyph call cannot authorize an identified item image.
    # Certify only an accepted object glyph from the actual top floor object.
    display.s='''extern void tile_origin(int,int,unsigned long);
extern void tile_forget_objects(void);
extern void tile_refresh_objects(void);
extern void tile_before_flush(void);
extern void tile_after_flush(void);
static int tile_accepted_object, tile_memory_object;
'''+display.s
    for fn in ('show_glyph','show_glyphX'):
        display.edit(fn,'\n{\n    /*\n     * Check for bad positions and glyphs.',
                     '\n{\n    tile_accepted_object=0;\n    tile_origin(x,y,0UL);\n    /*\n     * Check for bad positions and glyphs.')
    display.edit('show_glyph','if (transp || gbuf[y][x].glyph != glyph) {',
                 'tile_accepted_object=glyph_is_normal_object(glyph);\n    if (transp || gbuf[y][x].glyph != glyph) {')
    display.edit('map_object','if (show) show_glyph(x, y, glyph);','''if (show) {
        show_glyph(x, y, glyph);
        /* A mimic's temporary object is only partially initialized. */
        if (tile_accepted_object && isok(x,y) && level.objects[x][y]==obj)
            tile_origin(x,y,(unsigned long)obj->o_id);
    }''')
    # A spell can substitute a random glyph while reading this layer. Matching
    # the final numeric ID alone cannot distinguish that case from a real item.
    direct='return objnum_to_glyph(levl[x][y].mem_obj - 1);'
    display.replace(direct,'{ tile_memory_object=1; '+direct+' }')
    start=display.s.index('#define _map_location(x,y,show)')
    stop=display.s.index('} else if ((obj = vobj_at(x,y))',start)
    display.s=display.s[:start]+change(display.s[start:stop],
        'if (show) show_glyph(x, y, memory_glyph(x, y));',
        'if (show) { tile_memory_object=0; show_glyph(x,y,memory_glyph(x,y)); '
        'if(tile_memory_object && tile_accepted_object && obj && level.objects[x][y]==obj) '
        'tile_origin(x,y,(unsigned long)obj->o_id); }','foreground object layer')+display.s[stop:]
    display.edit('clear_glyph_buffer','reset_glyph_bbox();','tile_forget_objects();\n    reset_glyph_bbox();')
    display.edit('flush_screen','for (y = 0; y < ROWNO; y++) {',
                 'tile_before_flush();\n    for (y = 0; y < ROWNO; y++) {')
    display.edit('flush_screen','display_nhwindow(WIN_MAP, FALSE);',
                 'tile_refresh_objects();\n    tile_after_flush();\n    display_nhwindow(WIN_MAP, FALSE);')
    for part in (tty,topl,invent,pickup,hack,display):
        part.write()

if __name__=='__main__':install()

