"""Repair the Escape menu in a fresh SLEX tree. Game key bindings stay intact."""
from pathlib import Path
import re


def repair(source):
    def replace(old,new):
        nonlocal source
        if source.count(old)!=1:
            raise ValueError('Unexpected src/cmd.c menu, review '+repr(old))
        source=source.replace(old,new)

    # The tty only acts on the first matching selector in a PICK_ONE menu.
    replace("""{'i', TRUE, doinvoke, "Invoke your weapon"}""",
            """{'v', TRUE, doinvoke, "Invoke your weapon"}""")
    replace("""{'d', FALSE, dodip, "Dip an object [M-d]"}""",
            """{'p', FALSE, dodip, "Dip an object [M-d]"}""")
    # These three stale hints advertised different actions or unbound keys.
    # The long commands also work if individual keys have been remapped.
    replace('Weapon Skills [M-k]', 'Weapon Skills [#enhance]')
    replace("Remove 'I' markers [M-u]", "Remove 'I' markers [#removeimarkers]")
    replace('Self-Polymorph [M-y]', 'Self-Polymorph [#youpoly]')

    # The keypad 0 handler already opened the inventory. Returning here
    # prevents dispatching it again as an unbound command on menu close.
    inventory='(void)ddoinv(); /* a convenience borrowed from the PC */\n\t    flags.move = FALSE;\n\t    multi = 0;'
    replace(inventory,inventory+'\n\t    return;')

    # Reuse the header index from the existing strcmp lookup. Comparing
    # addresses of literal strings made Escape depend on compiler pooling.
    # A new menu for each descent AND ascent used to grow the C stack and
    # leak the selected array on every click.
    replace('const struct menu_tab *current_menu;',
            'const struct menu_tab *current_menu;\n\nredisplay_menu:')
    replace('i = selected[0].item.a_int - 1;\n                func = current_menu[i].m_funct;',
            'i = selected[0].item.a_int - 1;\n                free((void *)selected);\n'
            '                func = current_menu[i].m_funct;')
    replace('''if (func == (void *)0)
                        return (makemenu(current_menu[i].m_item, menu_struct));
                else return (*func)();            /* perform the command */
        } else if (n < 0) {
                for (i = 0; menu_struct[i].m_header; i++){
                   if (menuname == menu_struct[i].m_header) {
                    if (menu_struct[i].m_parent)
                      return (makemenu(menu_struct[i].m_parent, menu_struct));
                    else return (0);
                }
        }
        }''', '''if (func == (void *)0) {
                        menuname = current_menu[i].m_item;
                        goto redisplay_menu;
                }
                return (*func)();
        } else if (n < 0 && menu_struct[i].m_parent) {
                menuname = menu_struct[i].m_parent;
                goto redisplay_menu;
        }''')

    # Check the other Escape menus as well, including the wizard table.
    menus=re.findall(r'static const struct menu_tab (\w+)\[\] = \{(.*?)\n\};',source,re.S)
    if len(menus)<8:
        raise ValueError('Missing SLEX Escape menu tables')
    for name,body in menus:
        active=re.sub(r'/\*.*?\*/|//[^\n]*','',body,flags=re.S)
        keys=re.findall(r"\{\s*'(.)'\s*,",active)
        if not keys or len(keys)!=len(set(keys)):
            raise ValueError('Missing or conflicting SLEX shortcuts in '+name)
    return source


if __name__=='__main__':
    path=Path('src/cmd.c')
    data=path.read_bytes()
    newline='\r\n' if b'\r\n' in data else '\n'
    output=repair(data.decode('latin1').replace(newline,'\n'))
    path.write_bytes(output.replace('\n',newline).encode('latin1'))
