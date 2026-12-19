from pathlib import Path
p=Path('sys/share/pcmain.c')
s=p.read_text('latin1')
assert 'moveloop();' in s
p.write_text(s.replace('moveloop();',r'''
     {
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
       clear_nhwindow(WIN_MESSAGE);
       clear_nhwindow(WIN_MAP);
       clear_glyph_buffer();
       for(iy=0;iy<ROWNO;iy++)for(ix=1;ix<COLNO;ix++){
          levl[ix][iy].seenv=255;
          levl[ix][iy].waslit=1;
          map_location(ix,iy,1);
          creature=m_at(ix,iy);
          if(creature)show_glyph(ix,iy,creature->mtame?pet_to_glyph(creature):mon_to_glyph(creature));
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
       for(;;)nhgetch();
     }
'''),encoding='latin1')