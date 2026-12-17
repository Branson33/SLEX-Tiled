"""Install Windows startup diagnostics and the tiled keyboard relay."""
from pathlib import Path
from align import Patches

patches = Patches()
main = 'sys/share/pcmain.c'
if b"slex_trace(" in Path(main).read_bytes():
    raise ValueError(f"{main}: startup hooks already present")
patches.replace(main, '#include "hack.h"', '#include "hack.h"\nextern void slex_trace(const char *);')
for statement, stage in [
        ('pcmain(argc,argv);', None),
        ('choose_windows(DEFAULT_WINDOW_SYS);', 'select tty'),
        ('initoptions();', 'read options'),
        ('init_nhwindows(&argc,argv);', 'open console'),
        ('if (!*plname)', 'name prompt'),
        ('vision_init();', 'init vision'),
        ('dlb_init();', 'open game data'),
        ('display_gamewindows();', 'display windows'),
        ('if ((fd = restore_saved_game()) >= 0) {', 'check saves'),
        ('player_selection();', 'character creation'),
        ('newgame();', 'generate dungeon'),
        ('moveloop();', 'game loop')]:
    prefix = f'slex_trace("{stage}"); ' if stage else 'slex_trace(0); '
    patches.replace(main, statement, prefix + statement,
                    2 if stage == 'open console' else 1)
# The UI thread translates keys with the active keyboard layout. Preserve
# VK_PACKET bytes through both tty input paths. Other physical console keys
# retain each DLL's original behavior, including keypad movement and counts.
# nhraykey peeks at the queue. The other handlers have already read it.
for handler in ('nhdefkey', 'nh340key', 'nhraykey'):
    path = 'sys/winnt/' + handler + '.c'
    anchor = 'else if (altseq > 0) { /* ALT sequence */'
    consume = 'ReadConsoleInput(hConIn,ir,1,&count); ' if handler == 'nhraykey' else ''
    packet = ('else if (vk == 0xe7 && ch) { /* SLEX Tiled VK_PACKET */\n'
              '            ' + consume + '*valid = TRUE;\n'
              '            if (altseq > 0) ch = M(ch);\n'
              '        }\n        ')
    patches.replace(path, anchor, packet + anchor)
    if handler == 'nhraykey':
        # Ray's separate prompt handler returns literal text, without Meta.
        anchor = 'ch = keypad_nums[scan - KEYPADLO];\n        }'
        patches.replace(path, anchor, anchor + '\n\telse if (vk == 0xe7 && ch) {\n'
                        '\t    ' + consume + '*valid = TRUE;\n\t}')
# All supplied keypad tables hard-code NW as y in vi mode. In a QWERTZ
# game the direction is z. Never remap text typed on the alphabetic row.
tty = 'sys/winnt/nttty.c'
anchor = 'int\ntgetch()'
patches.replace(tty, anchor, '''static int slex_key_direction(int ch)
{
    if (!iflags.num_pad && sdir[1] == 'z' && ir.EventType == KEY_EVENT
        && ir.Event.KeyEvent.wVirtualScanCode == 0x47) {
        if (ch == 'y') return 'z';
        if (ch == 'Y') return 'Z';
        if (ch == ('Y' & 31)) return 'Z' & 31;
    }
    return ch;
}

''' + anchor)
for mode in (0, 1):
    call = 'pCheckInput(hConIn, &ir, &count, iflags.num_pad, ' + ('1, mod' if mode else '0, &mod') + ', &cc)'
    patches.replace(tty, call, 'slex_key_direction(' + call + ')')
patches.write()
