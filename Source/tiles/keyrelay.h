/* SLEX Tiled 1.3. Included by view.c on the thread that owns the window.
 * Translate exactly once, using that thread's keyboard layout. The matching
 * nhdefkey.c hook accepts VK_PACKET text without invoking ToAscii again.
 * The game still owns number_pad, counts, menu input and command bindings.
 */
#ifndef SLEX_KEYRELAY_H
#define SLEX_KEYRELAY_H

/* Numeric VK constants are used for the Win32 keys absent in older SDKs
 * and the lightweight drawing test. Real keyboards provide scan codes.
 * Also support accessibility keyboards that supply just the virtual key. */
static WORD slex_pad_scan(UINT vk,WORD scan){
 static const BYTE pad[]={0x52,0x4f,0x50,0x51,0x4b,0x4c,0x4d,0x47,0x48,0x49};
 if(vk>=0x60 && vk<=0x69)return pad[vk-0x60]; /* VK_NUMPAD0..9 */
 switch(vk){
 case 0x21:return 0x49; /* PageUp */
 case 0x22:return 0x51; /* PageDown */
 case 0x23:return 0x4f; /* End */
 case 0x24:return 0x47; /* Home */
 case VK_LEFT:return 0x4b;
 case VK_RIGHT:return 0x4d;
 case VK_UP:return 0x48;
 case VK_DOWN:return 0x50;
 case 0x0c:return 0x4c; /* Clear */
 case 0x2d:return 0x52; /* Insert */
 case 0x2e:return 0x53; /* Delete */
 case 0x6b:return 0x4e; /* keypad + */
 case 0x6d:return 0x4a; /* keypad - */
 case 0x6e:return 0x53; /* Decimal */
 }
 /* VK_PACKET has the character in the scan field. 'G' through 'S' are
  * not keypad events. Other non-navigation keys can also have remapped
  * scans in this range. */
 return (scan>=0x47 && scan<=0x53) ? 0 : scan;
}

static void sendkey(UINT vk,LPARAM lp){
 INPUT_RECORD rec[2]={{0}};
 KEY_EVENT_RECORD *k=&rec[0].Event.KeyEvent;
 BYTE keys[256];
 WCHAR chars[8]={0};
 DWORD num=0,state=0;
 WORD scan=(WORD)((lp>>16)&255);
 int count,i,pad,meta,ctrl;
 if(vk>=256||!vk||vk==VK_SHIFT||vk==VK_CONTROL||vk==VK_MENU||
    vk==VK_CAPITAL||vk==VK_NUMLOCK||vk==VK_SCROLL||
    vk==VK_LWIN||vk==VK_RWIN||(vk>=0xa0 && vk<=0xa5)||
    (vk>=0x70 && vk<=0x87))return; /* Function keys have no game byte. */
 /* Never let a held key outrun the game. Two taps of the same key are
  * always two distinct commands, even when generating a level. */
 if((lp&(1L<<30))&&GetNumberOfConsoleInputEvents(in,&num)&&num)return;
 if(!GetKeyboardState(keys)){slex_trace("keyboard state unavailable");return;}
 /* System shortcuts (e.g. Win+Shift+S) must never send a game command. */
 if((keys[VK_LWIN]|keys[VK_RWIN])&128)return;
 if(keys[VK_SHIFT]&128)state|=SHIFT_PRESSED;
 if(keys[VK_RCONTROL]&128)state|=RIGHT_CTRL_PRESSED;
 if((keys[VK_LCONTROL]&128)||((keys[VK_CONTROL]&128)&&!(keys[VK_RCONTROL]&128)))state|=LEFT_CTRL_PRESSED;
 if(keys[VK_RMENU]&128)state|=RIGHT_ALT_PRESSED;
 if((keys[VK_LMENU]&128)||((keys[VK_MENU]&128)&&!(keys[VK_RMENU]&128)))state|=LEFT_ALT_PRESSED;
 if(keys[VK_CAPITAL]&1)state|=CAPSLOCK_ON;
 if(keys[VK_NUMLOCK]&1)state|=NUMLOCK_ON;
 if(keys[VK_SCROLL]&1)state|=SCROLLLOCK_ON;
 if(lp&(1L<<24))state|=ENHANCED_KEY;
 k->wVirtualScanCode=slex_pad_scan(vk,scan);
 pad=k->wVirtualScanCode>=0x47 && k->wVirtualScanCode<=0x53;
 meta=(state&(LEFT_ALT_PRESSED|RIGHT_ALT_PRESSED))!=0;
 ctrl=(state&(LEFT_CTRL_PRESSED|RIGHT_CTRL_PRESSED))!=0;
 if(vk==0xe7){
  count=1;chars[0]=scan;
 }else if(pad){
  /* Pass physical movement through, regardless of Windows NumLock.
   * Include the printable value for alternate text handlers. */
  count=1;chars[0]=(WCHAR)"789-456+1230."[k->wVirtualScanCode-0x47];
 }else{
  if(meta && !ctrl){
   /* Alt + Shift + N and Alt + N are distinct SLEX bindings. */
   keys[VK_LMENU]=keys[VK_RMENU]=keys[VK_MENU]=keys[VK_CAPITAL]=0;
  }
  count=ToUnicode(vk,scan,keys,chars,8,0);
  if(count<0)return; /* Dead key. The next call performs composition. */
  if(meta && ctrl){
   /* AltGr (also Ctrl+Alt on many layouts) is for literal text.
    * An unmapped chord must not accidentally invoke a Meta command. */
   if(!count || chars[0]<32)return;
   state&=~(LEFT_ALT_PRESSED|RIGHT_ALT_PRESSED|LEFT_CTRL_PRESSED|RIGHT_CTRL_PRESSED);
   meta=0;
  }else if(ctrl && !meta && vk>='A' && vk<='Z'){
   count=1;chars[0]=(WCHAR)(vk&31);
  }else if(vk==8||vk==9||vk==13||vk==27){
   count=1;chars[0]=(WCHAR)vk; /* Backspace, Tab, Enter, Escape */
  }else if(!count && meta && vk>='A' && vk<='Z'){
   count=1;chars[0]=(WCHAR)((state&SHIFT_PRESSED)?vk:vk+32);
  }
  if(meta && count==1 && chars[0]=='/')chars[0]='?'; /* NetHack Alt+/ */
 }
 rec[0].EventType=KEY_EVENT;k->bKeyDown=TRUE;k->wRepeatCount=1;
 k->dwControlKeyState=state;
 k->wVirtualKeyCode=pad?(WORD)vk:0xe7; /* VK_PACKET */
 for(i=0;i<count && i<8;i++){
  /* SLEX commands are 7-bit plus an explicit Meta bit. Do not turn a
   * Unicode character into a random Meta command via an OEM conversion. */
  if(!chars[i]||chars[i]>127)continue;
  k->uChar.UnicodeChar=chars[i];
  /* Windows may merge identical adjacent down records. The game reads
   * one command per event regardless of repeat count, so separate taps. */
  rec[1]=rec[0];rec[1].Event.KeyEvent.bKeyDown=FALSE;
  if(!WriteConsoleInputW(in,rec,2,&num)||num!=2){
   slex_trace("key relay write failed");return;
  }
 }
}
#endif
