"""Drive the real full-inventory picker and the 'i' command in a fresh game."""
from pathlib import Path
import os
import re
import shutil
import tempfile

import pexpect


def read_menu(path):
    """Read copies made by the observer at the tty-to-UI boundary."""
    menus=[]
    current=None
    for event in path.read_text('latin1').splitlines():
        if event.startswith('menu\t'):
            _,n,page,hero,tiles,prompt=event.split('\t',5)
            n=int(n)
            if n==-1:
                assert current is None
                current=[]
            elif n==0:
                assert current
                menus.append(current)
                current=None
            else:
                assert current is not None and int(hero)>=1 and int(tiles)>1
                current.append((int(page)-1,prompt,n,[]))
        else:
            _,tile,line=event.split('\t',2)
            current[-1][3].append((int(tile),line))
    assert current is None
    return menus


def test_inventory(work):
    run=Path(tempfile.mkdtemp(dir=work,prefix='inventory-'))
    for name in ('nhdat','license'):
        shutil.copyfile(work/name,run/name)
    for name in ('record','perm','logfile','xlogfile','livelog'):
        (run/name).touch()
    (run/'save').mkdir()
    env=dict(TERM='xterm',HOME=str(run),NETHACKDIR=str(run),PATH=os.environ['PATH'],
             TILE_QA_INVENTORY='1')
    options='-u InvQA -p Valkyrie -r human -g female -a neutral'.split()
    with (run/'tty.log').open('w',encoding='latin1') as log:
        p=pexpect.spawn(str(work/'live'),options,cwd=str(run),env=env,
                        dimensions=(30,80),encoding='latin1',timeout=12)
        p.logfile_read=log

        def wait(text):
            for _ in range(24):
                if p.expect_exact([text,'--More--'])==0:
                    return
                p.send(' ')
            raise AssertionError(f'Missing inventory prompt {text}')

        try:
            wait('(1 of 2)')
            expected={}
            for line in (run/'inventory.expected').read_text().splitlines():
                label,letter,base,named=line.split('\t')
                expected[label]=(letter,int(base),int(named))
            p.send('>')
            wait('(2 of 2)')
            selected=expected['luck'][0]
            p.send('2')
            p.send(selected)
            wait('(1 of 2)')
            p.send('>')
            wait('(2 of 2)')
            p.send('\x1b')
            wait('QA-INVENTORY-READY')
            p.expect_exact('--More--')
            p.send(' ')
            p.send('i')
            wait('(1 of 2)')
            p.send('>')
            wait('(2 of 2)')
            p.send('<')
            wait('(1 of 2)')
            p.send(expected['arrow'][0])
            wait('This is a weapon.')
            wait('A standard arrow.')
            p.send('i')
            wait('(1 of 2)')
            p.send('\x1b')
            p.send('S')
            for _ in range(18):
                step=p.expect_exact(['--More--','[yn]','[ynq]',pexpect.EOF])
                if step==3:break
                p.send(' ' if step==0 else 'y')
            else:raise AssertionError('No return to the game after closing inventory')
        finally:
            p.close()
    assert p.exitstatus==0 and any((run/'save').iterdir())
    assert (run/'inventory.reply').read_text().split()==[str(ord(selected)),'27']
    assert 'mode switch' not in (run/'panel.txt').read_text(), 'Inventory switched to ASCII'
    normal,hidden,command,reopened=read_menu(run/'inventory.tsv')
    assert reopened and all(page==0 for page,*_ in reopened)
    for menu in (normal,hidden,command):
        for page,prompt,n,rows in menu:
            assert len(rows)==n and f'({page+1} of 2)' in prompt
        # A selector update may republish the same page before it closes.
        sequence=[k for i,(k,*_) in enumerate(menu) if not i or k!=menu[i-1][0]]
        assert sequence==([0,1,0] if menu is command else [0,1]),sequence

    def indexed(menu):
        result={}
        headers=0
        for page,prompt,n,rows in menu:
            for tile,line in rows:
                match=re.match(r'^\s*([a-zA-Z$#]) [-+#] (.+)$',line)
                if not match:
                    headers+=1
                    assert tile==0,(tile,line)
                    continue
                result[match[1]]=(tile,match[2])
        assert headers>0 and len(result)>=38
        return result

    before,after=indexed(normal),indexed(command)
    assert any('Count 2' in prompt for _,prompt,*_ in normal)
    for visible in (before,after):
        assert 'END-LABEL' in visible[expected['wand'][0]][1]
    assert not any(tile for _,_,_,rows in hidden for tile,_ in rows)
    for name,(letter,base,known) in expected.items():
        assert base and before[letter][0]==base,(name,letter,base,before[letter])
        assert after[letter][0]==(known if name=='luck' else base),(name,letter,after[letter])
    for name in ('luck','touch'):
        assert 'gray stone' in before[expected[name][0]][1].lower()
    assert 'luckstone' in after[expected['luck'][0]][1].lower()
    assert 'gray stone' in after[expected['touch'][0]][1].lower()
    assert expected['luck'][1]==expected['touch'][1]!=expected['luck'][2]
    print('PASS inventory via i, two pages forward and back, selector and Escape, '
          'unchanged tiled map, matching letters and icons, concealed and identified items.')
