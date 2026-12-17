"""Exercise real character selection, game menus and paged text through tty."""
from pathlib import Path
import os
import re
import shutil
import tempfile

import pexpect

ESC='\x1b'
MORE='--More--'
END='(end)'


def release299(work):
    # The compound options span an extra page in 2.99. Read the
    # generated game version so tests use the corresponding selectors.
    return '#define VERSION_STRING "2.9.9"' in (work/'verinfo.h').read_text('latin1')


def _run(work, run, mode):
    env=dict(TERM='xterm',HOME=str(run),NETHACKDIR=str(run),
             PATH=os.environ['PATH'],TILE_QA_SHEETS='1')
    args=['-u','SheetQA']
    if mode!='creation':
        args.extend('-p Valkyrie -r human -g female -a neutral'.split())
    p=pexpect.spawn(str(work/'live'),args,cwd=str(run),env=env,
                    dimensions=(30,80),encoding='latin1',timeout=8)
    p.delaybeforesend=0.04

    def step(keys,*markers):
        if keys:
            p.send(keys)
        for marker in markers:
            p.expect_exact(marker)

    def startup(marker):
        for _ in range(32):
            if p.expect_exact([marker,MORE])==0:
                return
            p.send(' ')
        raise AssertionError('Startup stopped before '+marker)

    def creation():
        step('','[ynq]')
        step('n','Pick a role','(1 of ')
        step('>','(2 of ')
        step('<','(1 of ')
        step('i','Pick the race','(1 of ')
        step('a','Add hybrid races','[yn]')
        step('n','Pick the gender',END)
        step('m','Pick the alignment',END)
        step(ESC,pexpect.EOF)

    def fixture():
        startup('QA multiple selection')
        step('','(1 of 3)')
        # Page selection, inversion, all pages, group toggle, count cancellation
        # and a real split quantity. The C fixture verifies select_menu's reply.
        step(',\\~.@-$$9'+ESC+'12a>','(2 of 3)')
        step('<','(1 of 3)')
        step('|','(3 of 3)')
        step('a^','(1 of 3)')
        step('\r','QA reading line 01',MORE)
        step(' ','QA reading line 30',MORE)
        step(' ','QA reading line 59','QA reading line 65',MORE)
        step(' ','QA-SHEETS-READY',MORE)
        p.send(' ')

    def main_menu():
        step(ESC,'Main Menu',END)
        for key,label in [('g','Redraw Screen'),('i','Inventory List by Type'),
                          ('a','Cast a spell'),('p','Use Techniques'),
                          ('d','View known spells'),('?','Help Contents')]:
            step(key,label,END)
            step(ESC,'Main Menu',END)
        step(ESC)

        # Exercise both former shortcut collisions. Cancel before using
        # an item, so a wrong action cannot silently consume anything.
        for key,action in [('v','invoke'),('p','dip'),('d','drop'),('i',None)]:
            step(ESC,'Main Menu',END)
            step('i','Inventory List by Type',END)
            if action:
                step(key,'What do you want to '+action+'?')
                step(ESC,'Never mind.')
            else:
                step(key,'Weapons',END)
                step(ESC)

    def finish_listing():
        for _ in range(16):
            p.send(' ')
            if p.expect_exact(['Exp1 T1',MORE])==0:
                return
        raise AssertionError('Failed to leave a paged help listing')

    def numpad():
        for state in ('ON','OFF'):
            step(ESC,'Main Menu',END)
            step('g','Switch Number Pad',END)
            step('n','Number pad mode is '+state)
            if state=='ON':
                step('0','Weapons',END)
                step(ESC)
                step('h','Select one item:',END)
                step('h','Full Current Key Bindings List',MORE)
                finish_listing()

    def help_pages():
        # Enter all ten normal Help branches through the lettered menu.
        pages={'a':'Welcome to NetHack!', 'b':'Move commands:', 'c':'History file',
               'f':'Options Help', 'g':'Boolean options',
               'h':'Full Current Key Bindings List', 'i':'Extended Commands List',
               'j':'NETHACK GENERAL PUBLIC LICENSE'}
        for key,heading in pages.items():
            step('?','Select one item:',END)
            step(key,heading,MORE)
            if key in ('h','i'):
                # Read every page of the actual command and key listings.
                finish_listing()
            else:
                step(ESC)
        step('?','Select one item:',END)
        step('d','Specify unknown object by cursor?', '[ynq]')
        step('q')
        step('?','Select one item:',END)
        step('e','What command?')
        step('i','Show your inventory')

    def play():
        main_menu()
        help_pages()
        numpad()
        step('O','number pad','[yn]')
        step('n','[yn]')
        step('n','Set what options?', '(1 of ')
        step('>','hilite_pet' if release299(work) else 'autopickup','(2 of ')
        step('|<' if release299(work) else '|','menustyle','number_pad')
        step('^','Set what options?', '(1 of ')
        step('|<' if release299(work) else '|','menustyle','number_pad')
        step('d\r' if release299(work) else 'b\r','Select menustyle:',END)
        step(ESC)
        step('\\','Discoveries','(1 of ')
        step('>','(2 of ')
        step(ESC)
        step('\x18','Current status effects',MORE)
        step(' ','Base Attributes',END)
        step(ESC)
        step('D','Drop what type of items?',END)
        step('a\r','What would you like to drop?',END)
        step('2b'+ESC)
        step('I','What type of object',END)
        step('a','Weapons',END)
        step(ESC)
        step('d','What do you want to drop?')
        step('?','Weapons',END)
        step(ESC,'Never mind.')
        step('#?\r','Extended Commands List',MORE)
        step(ESC,'#')
        step(ESC)
        for command,heading,end in [('conduct','Voluntary challenges:',MORE),
                                    ('overview','You are here',MORE),
                                    ('enhance','Current skills:', '(1 of '),
                                    ('versionext','Options compiled',MORE),
                                    ('seeall','weapon in hand',END)]:
            step('#'+command+'\r',heading,end)
            step(ESC)
        step('#technique\r','Choose a technique',END)
        step('?','Pick tech to sort',END)
        step(ESC)
        step('\x12','Exp1 T1')
        step('S','Really save?', '[yn]')
        step('n')
        step('#quit\r','Really quit?')
        step('no\r')

    def save():
        step('S','Really save?', '[yn]')
        step('y')
        for _ in range(18):
            choice=p.expect_exact([MORE,'[yn]','[ynq]',pexpect.EOF])
            if choice==3:
                return
            p.send(' ' if choice==0 else 'y')
        raise AssertionError('Unable to save after menus')

    with (run/(mode+'.log')).open('w',encoding='latin1') as log:
        p.logfile_read=log
        try:
            if mode=='creation':
                creation()
            else:
                if mode=='new':
                    fixture()
                    play()
                else:
                    startup('QA-SHEETS-RESTORED')
                    step('',MORE)
                    step(' ')
                    step('?','Select one item:',END)
                    step(ESC)
                save()
        finally:
            p.close()
    assert p.exitstatus==0
    assert 'Unknown command' not in (run/(mode+'.log')).read_text('latin1')
    if mode!='creation':
        assert any((run/'save').iterdir())


def test_sheets(work):
    run=Path(tempfile.mkdtemp(dir=work,prefix='sheets-'))
    for name in ('nhdat','license'):
        shutil.copyfile(work/name,run/name)
    for name in ('record','perm','logfile','xlogfile','livelog'):
        (run/name).touch()
    (run/'save').mkdir()
    for mode in ('creation','new','restore'):
        _run(work,run,mode)
    pages=_read_pages(run)
    _verify_pages(pages)
    counts=_verify_bindings([row for _,_,_,rows in pages for row in rows])
    print(f'PASS {len(pages)} generic menu/text updates, all 6 normal Escape branches, '
          f'10 Help choices, {counts[0]} vi and {counts[1]} number pad bindings, {counts[2]} extended '
          'commands, creation, paging, counts, cancellations, save and restore.')


def _read_pages(run):
    pages=[]
    opened=None
    expected=0
    pairs=0
    # Key-list entries can contain tabs. Split only the protocol delimiters.
    for event in (run/'sheets.tsv').read_text('latin1').split('\n'):
        if not event:
            continue
        if event.startswith('row\t'):
            _,icon,label=event.split('\t',2)
            assert opened and icon=='0' and expected>0
            pages[-1][3].append(label)
            expected-=1
            continue
        assert expected==0
        tag,kind,n,page,playing,hero,tiles,prompt=event.split('\t',7)
        n,page=int(n),int(page)
        assert tag=='sheet' and kind in ('3','4')
        if playing=='1':
            assert int(hero)>0 and int(tiles)>1
        if n<0:
            assert not opened and n==-1
            opened=kind
            before=len(pages)
        elif n==0:
            assert opened==kind and len(pages)>before
            opened=None
            pairs+=1
        else:
            assert opened==kind and page>0 and n<=29
            assert prompt.strip() and (kind=='3' or MORE in prompt)
            expected=n
            pages.append((int(kind),page,prompt,[]))
    assert not opened and not expected
    # In this run every generic toggle must have real tiled content behind it.
    switches=re.findall(r'mode switch (-?\d+)',(run/'panel.txt').read_text('latin1'))
    assert switches==['1','-1']*pairs
    return pages


def _verify_pages(pages):
    menus=[row for kind,_,_,rows in pages if kind==3 for row in rows]
    text=[row for kind,_,_,rows in pages if kind==4 for row in rows]
    for label in ('Pick a role','Pick the race','Pick the gender','Pick the alignment',
                  'Main Menu','Redraw Screen','View known spells','Cast a spell',
                  'p - Dip an object','v - Invoke your weapon','d - Drop an object',
                  'i - Inventory List','[#enhance]','[#removeimarkers]','[#youpoly]',
                  'Help Contents','Set what options?', 'Select menustyle:',
                  'Base Attributes','What type of object','b # [2]', 'Current skills:',
                  'Choose a technique','Pick tech to sort'):
        assert any(label in row for row in menus),label
    assert menus.count('Select one item:')>=11  # help again after restore
    for label in ('Welcome to NetHack!', 'Move commands:', 'History file',
                  'Options Help','Boolean options','NETHACK GENERAL PUBLIC LICENSE',
                  'Voluntary challenges:', 'You are here', 'Options compiled'):
        assert any(label in row for row in text),label
    choices=[(page,prompt,rows) for kind,page,prompt,rows in pages
             if kind==3 and any('QA choice' in row for row in rows)]
    assert [page for page,_,_ in choices]==[1]*14+[2,1,3,3,1]
    assert [sum(' + ' in row for row in rows) for _,_,rows in choices[:9]]==[
        0,27,0,27,27,0,0,2,0]
    assert [prompt.split('Count ')[-1] for _,prompt,_ in choices if 'Count ' in prompt]==[
        '9','1','12']
    assert 'a + QA choice 57' in choices[-2][2]
    assert 'a # [12] QA choice 01' in choices[-1][2]
    reading=[(page,rows) for kind,page,_,rows in pages
             if kind==4 and rows[0].startswith('QA reading line')]
    assert [page for page,_ in reading]==[1,2,3]
    assert [line for _,rows in reading for line in rows]==[
        f'QA reading line {i:02d}' for i in range(1,66)]


def _verify_bindings(rows):
    # The key and command help screens come from separate game tables. Read
    # both from the renderer boundary and match every displayed description,
    # including entries that wrap in the 80-column tty.
    modes=[]
    for i,row in enumerate(rows):
        if row=='Command keys:':
            keys=[r.split('\t',1) for r in rows[i+1:rows.index('',i+1)]]
            assert len(keys)>=75 and len(dict(keys))==len(keys)
            modes.append(dict(keys))
    assert len(modes)==2
    start=next(i for i,row in enumerate(rows) if row.strip()=='Extended Commands List')
    stop=next(i for i,row in enumerate(rows) if 'Commands marked with a *' in row)
    commands={}
    for row in rows[start:stop]:
        match=re.match(r'^\s*\*?\s*(\S+)\s+-\s+(.+)$',row)
        if match:
            name,desc=match.groups()
            assert name not in commands,name
            commands[name]=desc
        elif commands and row:
            commands[name]+=' '+row.strip()
    assert len(commands)>=90
    for mapping in modes:
        for key,desc in mapping.items():
            assert desc+'.' in commands.values(),(key,desc)
        for key,name in [('i','inventory'),(',','pickup'),('D','dropall'),('S','save'),
                         ('M-i','invoke'),('M-d','dip'),('M-e','enhance'),('?','help')]:
            assert mapping[key]+'.'==commands[name]
    assert 'h' not in modes[0] and modes[1]['h']+'.'==commands['help']
    return len(modes[0]),len(modes[1]),len(commands)
