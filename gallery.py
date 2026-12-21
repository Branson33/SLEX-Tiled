from pathlib import Path
import sys
if '--prepare' in sys.argv:
    # Limit the instrumented build to the executable and its data.
    p=Path("Source/rebuild.sh")
    s=p.read_text().split('cp "$here"/Play.cmd')[0]
    assert "bash build/game" in s
    p.write_text(s.replace("bash build/game",'python3 "$here/../gallery.py"\nbash build/game'))
    p=Path("Source/tiles/view.c")
    s=p.read_text()
    assert all(token in s for token in ('static void paint(HWND','w=max(704,r.right);','case WM_PAINT:'))
    s=s.replace("static void paint(HWND","static int captureWidth,captureHeight,clockPreview;\nstatic void paint(HWND")
    s=s.replace("w=max(704,r.right);","if(captureWidth){r.right=captureWidth;r.bottom=captureHeight;}\n w=max(704,r.right);")
    s=s.replace("skytime=quiet_motion?0:moon_time();","skytime=clockPreview ? (unsigned)clockPreview : quiet_motion?0:moon_time();")
    s=s.replace("case WM_PAINT:",r"""
    case WM_APP+32:
      clockPreview=(int)wp;
      return 1;
    case WM_APP+29: case WM_APP+30: case WM_APP+31:{
      int answer=0;
      if(wp<704 || wp>1920 || lp<461 || lp>1080)return 0;
      HDC ref=GetDC(win),out=CreateCompatibleDC(ref);
      BITMAPINFO bi={0};void *ptr=NULL;
      bi.bmiHeader.biSize=sizeof(BITMAPINFOHEADER);bi.bmiHeader.biWidth=(int)wp;
      bi.bmiHeader.biHeight=-(int)lp;bi.bmiHeader.biPlanes=1;bi.bmiHeader.biBitCount=32;
      HBITMAP shot=CreateDIBSection(ref,&bi,DIB_RGB_COLORS,&ptr,NULL,0);
      if(shot){
        HGDIOBJ prev=SelectObject(out,shot);
        captureWidth=(int)wp;captureHeight=(int)lp;
        sample();paint(win,out);
        if(msg!=WM_APP+29){
          int k,chosen=0,score=-1;
          for(k=0;k<best_count && k<best_rows;k++){
           OracleMonster *entry=oracle.monsters+best_ids[k];
           int weight=entry->attack_count*3+(entry->traits[0]?4:0)+(entry->defenses[0]?4:0)+(entry->attitude==0?3:0);
           if(weight>score){score=weight;chosen=k;}
          }
          answer=(msg==WM_APP+31?astral_click(84,captureHeight-77):astral_click(captureWidth-100,best_y+chosen*best_row+best_row/2));
          paint(win,out);
        }
        captureWidth=captureHeight=0;
        GdiFlush();
        FILE *fp=fopen("capture.bin","wb");
        if(fp){
          fwrite(ptr,4,(size_t)wp*lp,fp);
          fclose(fp);
        }
        SelectObject(out,prev);DeleteObject(shot);
      }
      DeleteDC(out);ReleaseDC(win,ref);
      return answer;
    }
    case WM_PAINT:""")
    p.write_text(s)
    sys.exit(0)
p=Path('sys/share/pcmain.c')
s=p.read_text('latin1')
assert 'moveloop();' in s
p.write_text(s.replace('moveloop();',r'''
     if (getenv("PHOTO_LEVEL") && atoi(getenv("PHOTO_LEVEL"))==1) {
       FILE *note=fopen("photo.txt","w");
       if(note){fprintf(note,"Ordinary starting game, no additions\n");fclose(note);}
       moveloop();
     } else {
       d_level photo_level;
       int ix,iy,ii,nfloor=0,nbeast=0,nloot=0;
       int fx[COLNO*ROWNO],fy[COLNO*ROWNO];
       int classes[]={WEAPON_CLASS,ARMOR_CLASS,RING_CLASS,AMULET_CLASS,TOOL_CLASS,FOOD_CLASS,POTION_CLASS,SCROLL_CLASS,SPBOOK_CLASS,WAND_CLASS,GEM_CLASS};
       struct monst *creature;
       FILE *receipt;
       photo_level=u.uz;
       photo_level.dlevel=atoi(getenv("PHOTO_LEVEL"));
       goto_level(&photo_level,FALSE,FALSE,FALSE);
       for(iy=0;iy<ROWNO;iy++)for(ix=1;ix<COLNO;ix++){
         if(levl[ix][iy].typ==ROOM && !m_at(ix,iy) && !level.objects[ix][iy] && !(u.ux==ix && u.uy==iy)){
           fx[nfloor]=ix;fy[nfloor++]=iy;
         }
       }
       for(ii=0;ii<94 && nfloor;ii++){
         int pick=rn2(nfloor);
         ix=fx[pick];iy=fy[pick];
         --nfloor;fx[pick]=fx[nfloor];fy[pick]=fy[nfloor];
         if(ii%2==0){
            if(makemon((struct permonst *)0,ix,iy,NO_MM_FLAGS))nbeast++;
         }else if(mkobj_at(classes[(ii/2)%11],ix,iy,TRUE,FALSE))nloot++;
       }
       /* Illustrate wounds, spent energy and a low HP warning without modifying any player saves. */
       u.uhpmax=128;u.uhp=(photo_level.dlevel==18?21:91);
       u.uenmax=84;u.uen=49;
       u.ulevel=u.ulevelmax=12;
       clear_nhwindow(WIN_MESSAGE);
       clear_nhwindow(WIN_MAP);
       clear_glyph_buffer();
       for(iy=0;iy<ROWNO;iy++)for(ix=1;ix<COLNO;ix++){
          viz_array[iy][ix]=IN_SIGHT|COULD_SEE;
          levl[ix][iy].seenv=255;
          levl[ix][iy].waslit=1;
          map_location(ix,iy,1);
          creature=m_at(ix,iy);
          if(creature && !creature->mundetected && !creature->minvis && !creature->m_ap_type){
            if(((ix+iy)%3)==0 && creature->mhp>3)creature->mhp-=creature->mhp/3;
            show_glyph(ix,iy,creature->mtame?pet_to_glyph(creature):mon_to_glyph(creature));
          }
       }
       display_self();
       flags.botl=flags.botlx=1;
       bot();
       flush_screen(1);
       display_nhwindow(WIN_MAP,FALSE);
       receipt=fopen("photo.txt","w");
       if(receipt){
          fprintf(receipt,"level %d, added %d monsters and %d items\n",(int)depth(&u.uz),nbeast,nloot);
          fclose(receipt);
       }
       for(;;){int key=nhgetch();if(key=='i') (void)ddoinv();}
     }
'''),encoding='latin1')
