"""Extra release checks for a completed Linux live.py QA directory.

Run python3 test_actions.py /absolute/path/to/gear5-qa-directory. Copies only
the instrumented binary, nhdat and license. All three characters are fresh
test games in a new temporary directory. No player saves are loaded.
"""
from pathlib import Path
import argparse
import os
import shutil
import tempfile

import pexpect

from live_inventory import read_menu
from live_sheets import ESC, END, MORE, _read_pages, release299

HERO='-p Valkyrie -r human -g female -a neutral'
DIGGER='-p Archeologist -r human -g male -a lawful'


def start(step):
    # Satisfy the sheet fixture with exactly two choices, then enter the
    # normal command loop. These setup pages are excluded from the results.
    step('','QA multiple selection','(1 of 3)')
    step('12a|','(3 of 3)')
    step('a\r','QA reading line 65',MORE)
    step(' ','QA-SHEETS-READY',MORE)
    step(' ')


def starting_state(run):
    pets=[]
    items={}
    for row in (run/'start.tsv').read_text('latin1').splitlines():
        kind,*fields=row.split('\t')
        if kind=='pet':
            x,y,name=fields
            pets.append((int(x),int(y),name))
        else:
            key,count,buc,name=fields
            items.setdefault(name,(key,count,{'0':'uncursed','1':'blessed','-1':'cursed'}[buc]))
    return pets,items


def target_and_history(step,state,v299):
    pets,_=state
    x,y,name=min(pets,key=lambda p:max(abs(p[0]),abs(p[1])))
    movement=('l' if x>0 else 'h')*abs(x)+('j' if y>0 else 'k')*abs(y)
    pet='tame '+name
    step(':','There is a staircase up here.')
    step(';','Pick an object with the cursor')
    step('?','Use [hjkl] to move the cursor',MORE)
    step(' ')
    step(movement+'.',pet,'Base statistics of this monster type:',MORE)
    step(ESC,'Exp1 T1')
    step('\x10',pet,MORE)
    step('\x10','Pick an object with the cursor')
    step('/','Specify unknown object by cursor?', '[ynq]')
    step('y','Please move the cursor',MORE)
    step(' ')
    step(ESC,'Exp1 T1')
    step('_','Where do you want to travel to?',MORE)
    step(' ','when at target location')
    step(ESC,'Exp1 T1')
    step('C','when at target location')
    step(ESC,'Exp1 T1')
    for command,label in [('c','In what direction?'),('o','In what direction?'),
                          ('#untrap\r','In what direction?'),('#chat\r','Talk to whom?'),
                          ('#name\r','Name an individual object?'),
                          ('#annotate\r','call this dungeon level?')]:
        step(command,label)
        step(ESC,'Exp1 T1')
    step('#adjust\r','What do you want to adjust?')
    step('?','Weapons',END)
    step(ESC,'Never mind.')
    step('O','number pad','[yn]')
    step('n','[yn]')
    step('n','Set what options?', '(1 of ')
    step('|<' if v299 else '|','msg_window','number_pad')
    step('f\r' if v299 else 'd\r','Select message history display type:',END)
    step('f','Exp1 T1')
    step('\x10','Message History',MORE)
    step(ESC,'Exp1 T1')


def carried_items(step,state,v299):
    _,items=state
    dagger,count,buc=items['dagger']
    stack=f'{count} {buc} +0 daggers'
    step('i','Weapons',stack,'food ration',END)
    step(ESC)
    step('a',"don't have anything to use or apply",MORE)
    step(' ')
    for key,action,item in [('e','eat','food ration'),('Q','ready','daggers'),
                            ('w','wield','Weapons'),('r','read','Scrolls'),
                            ('t','throw','Weapons')]:
        step(key,'What do you want to '+action+'?')
        step('?',item,MORE if key in ('e','Q') else END)
        step(ESC,'Never mind.')
    step('d','What do you want to drop?')
    step('1'+dagger,'You drop a','+0 dagger')
    step(':','You see here a','+0 dagger')
    step(',',dagger+' - a','+0 dagger')
    step('w','What do you want to wield?')
    step(dagger,stack+' (wielded)',MORE)
    step(' ','Exp1 T2')
    step(')','+0 daggers (wielded)')
    step('e','What do you want to eat?')
    step(items['food ration'][0],'You finish eating the food ration.')
    step(None)  # Wait for any item dropped by the pet.
    step('i','+0 daggers (wielded)',END)
    step(ESC)


def tools_and_sack(step,state,v299):
    _,items=state
    torch='torch' in items
    light='torch' if torch else 'oil lamp'
    step('i','3 uncursed food rations',light,END)
    step(ESC)
    step('a','What do you want to use or apply?')
    step('?','Tools','pick-axe',light,END)
    if torch:
        step(items[light][0],'You now wield','torch',MORE)
        step(' ','Exp1 T2')
    else:
        step(items[light][0],'Your lamp is now on.')
    step('i',light,'(lit)',END)
    step(ESC)
    step('a'+items['sack'][0],'Your sack is empty.', 'Put something into the sack',END)
    step('i','Put in what type of objects?',END)
    # Some starting inventories fit on one page. Exercise both page
    # directions whenever the menu actually offers another page.
    if step('a\r','Put in what?','food rations',[END,'(1 of ']):
        step('>','(2 of ')
        step('<','(1 of ')
    step('1d\r','You put an uncursed food ration','into the sack.')
    step('a'+items['sack'][0],'Take something out of the sack',END)
    step('o','Take out what?','food ration',END)
    step('a\r','d - an uncursed food ration')
    step(None)  # A pet may pick up gold and create a second message.
    step('i','3 uncursed food rations',light,'(lit)',END)
    step(ESC)
    if torch:
        step('a'+items[light][0],'You snuff out your torch')
    else:
        step('a'+items[light][0],'Your lamp is now off.')


def finish(step, reports):
    step('#quit\r','Really quit?', '[yes/no]?')
    step('yes\r','DYWYPI?', '[ynq]')
    if reports:
        step('y','Weapons','daggers (wielded)',END)
        step(' ','see your attributes?', '[ynq]')
        step('y','Final Attributes:',MORE)
        step(' ',MORE)
        step(ESC,'see your discoveries?', '[ynq]')
        step('y','Discoveries','(1 of ')
        step('>','(2 of ')
        step(ESC,'account of creatures vanquished?', '[ynq]')
        step('y','Vanquished creatures:',MORE)
        step(' ','see your conduct?', '[ynq]')
        step('y','Voluntary challenges:',MORE)
        step(' ','Farvel ActionQA','You quit in The Dungeons of Doom',MORE)
        step(' ',pexpect.EOF)
    else:
        step('q',pexpect.EOF)


def verify(run,scenario,state):
    assert 'Unknown command' not in (run/'tty.log').read_text('latin1')
    assert 'ActionQA,quit' in (run/'logfile').read_text('latin1')
    assert not list((run/'save').iterdir())
    pages=_read_pages(run)
    pos=next(i for i,page in enumerate(pages) if 'QA reading line 65' in page[3])
    pages=pages[pos+1:]
    rows=[row for kind,page,prompt,lines in pages for row in lines]
    inventories=read_menu(run/'inventory.tsv')
    assert inventories
    def labels(menu):
        return [(icon,line) for _,_,_,lines in menu for icon,line in lines]
    initial=labels(inventories[0])
    final=labels(inventories[-1])
    if scenario is target_and_history:
        for marker in ('Use [hjkl]', 'Select message history display type:',
                       'Message History','Where do you want to travel to?', 'What do you want to adjust?'):
            assert any(marker in line for line in rows),marker
        assert any('tame '+name in (run/'messages.txt').read_text('latin1') for _,_,name in state[0])
    elif scenario is carried_items:
        assert any('food ration' in label for _,label in initial)
        assert not any('food ration' in label for _,label in final)
        dagger=next(icon for icon,line in initial if '+0 daggers' in line)
        assert dagger and any(icon==dagger and 'daggers (wielded)' in label
                              for icon,label in final)
        # Check the report order and content as the renderer received it.
        pos=0
        for marker in ('daggers (wielded)','Final Attributes:', 'Discoveries',
                       'Vanquished creatures:', 'Voluntary challenges:',
                       'Farvel ActionQA', 'You quit in The Dungeons of Doom',
                       'hit points when you quit.'):
            pos=next(i for i in range(pos,len(rows)) if marker in rows[i])+1
        assert pages[-1][0]==4
    else:
        for marker in ('Put in what type of objects?', 'Put in what?',
                       'd # [1] 3 uncursed food rations','Take out what?'):
            assert any(marker in line for line in rows),marker
        for inventory in (initial,final):
            assert any(icon and '3 uncursed food rations' in label for icon,label in inventory)
        assert any(icon and ('oil lamp' in label or 'torch' in label) and '(lit)' in label for icon,label in final)
    print(f'PASS {scenario.__name__}, generic updates={len(pages)}, '
          f'inventory windows={len(inventories)}, clean quit',flush=True)


def exercise(root,scenario,v299):
    run=root/scenario.__name__
    run.mkdir()
    for name in ('nhdat','license'):
        shutil.copyfile(root/name,run/name)
    for name in ('record','perm','logfile','xlogfile','livelog'):
        (run/name).touch()
    (run/'save').mkdir()
    env=dict(TERM='xterm',HOME=str(run),NETHACKDIR=str(run),
             PATH=os.environ['PATH'],TILE_QA_SHEETS='1',TILE_QA_ACTIONS='1')
    role=DIGGER if scenario is tools_and_sack else HERO
    with (run/'tty.log').open('w',encoding='latin1') as log:
        p=pexpect.spawn(str(root/'live'),['-u','ActionQA',*role.split()],
                        cwd=str(run),env=env,dimensions=(30,80),encoding='latin1',timeout=6)
        p.logfile_read=log
        p.delaybeforesend=0.05

        def step(keys,*markers):
            if keys is None:
                for _ in range(8):
                    if p.expect_exact([MORE,pexpect.TIMEOUT],timeout=0.2)==1:
                        return
                    p.send(' ')
                raise AssertionError('Excess messages after a turn')
            if keys:
                p.send(keys)
            for marker in markers:
                if isinstance(marker,list):
                    return p.expect_exact(marker)
                # Some turns generate extra messages from companions.
                for _ in range(32):
                    choices=[marker] if marker==MORE else [marker,MORE]
                    if p.expect_exact(choices)==0:
                        break
                    p.send(' ')
                else:
                    raise AssertionError((scenario.__name__,keys,marker))
        try:
            start(step)
            state=starting_state(run)
            print(scenario.__name__,state,flush=True)
            scenario(step,state,v299)
            finish(step,scenario is carried_items)
        finally:
            p.close()
    assert p.exitstatus==0
    verify(run,scenario,state)


def main():
    if not __debug__:
        raise SystemExit('Assertions are required, run without -O.')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('lab',type=Path)
    lab=parser.parse_args().lab.resolve()
    root=Path(tempfile.mkdtemp(prefix='slex-actions-')).resolve()
    print('Isolated action checks',root,flush=True)
    for name in ('live','nhdat','license'):
        shutil.copy2(lab/name,root/name)
    for scenario in (target_and_history,carried_items,tools_and_sack):
        exercise(root,scenario,release299(lab))


if __name__=='__main__':
    main()
