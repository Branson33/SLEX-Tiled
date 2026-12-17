"""Real comma pickup with selection, cancellation and save/restore."""
import os
import re
import shutil
import tempfile
from pathlib import Path

import pexpect
from live_inventory import read_menu

def test_pickup(work):
    run=Path(tempfile.mkdtemp(dir=work,prefix='pickup-'))
    for name in ('nhdat','license'):
        shutil.copyfile(work/name,run/name)
    for name in ('record','perm','logfile','xlogfile','livelog'):
        (run/name).touch()
    (run/'save').mkdir()
    env=dict(TERM='xterm',HOME=str(run),NETHACKDIR=str(run),PATH=os.environ['PATH'],
             TILE_QA_PICKUP='1')
    options='-u PickQA -p Valkyrie -r human -g female -a neutral'.split()
    def text(name):
        return (run/name).read_text('latin1')
    def session(restore):
        with (run/('restore.log' if restore else 'tty.log')).open('w',encoding='latin1') as log:
            p=pexpect.spawn(str(work/'live'),options,cwd=str(run),env=env,
                            dimensions=(30,80),encoding='latin1',timeout=12)
            p.logfile_read=log
            def wait(marker):
                for _ in range(32):
                    if p.expect_exact([marker,'--More--'])==0:return
                    p.send(' ')
                raise AssertionError(f'No pickup prompt {marker}')
            try:
                if restore:
                    wait('QA-PICKUP-RESTORED')
                    wait('--More--')
                    p.send(' ')
                else:
                    # Two supplemental invocations exercise page boundaries
                    # and concealment before the ordinary command loop.
                    wait('(1 of 2)')
                    p.send('>');wait('(2 of 2)')
                    p.send('<');wait('(1 of 2)')
                    p.send('\x1b');wait('(end)')
                    p.send('\x1b');wait('QA-PICKUP-READY')
                    wait('--More--');p.send(' ')
                    p.send(',');wait('Pick up what?');wait('(end)')
                    assert 'mode switch' not in text('panel.txt'), 'Pickup switched to ASCII'
                    # Use actual selectors. New upstream items may move the keys.
                    lines=text('pickup.tsv').split('menu\t-1\t')[-1].splitlines()
                    def key(label):
                        item,= [s.split('\t',2)[2] for s in lines if s.startswith('row\t') and label in s]
                        assert re.match(r'[a-zA-Z] - ',item),item
                        return item[0]
                    full=key('QA-DAGGER')
                    part=key('QA-SPLIT')
                    p.send(full);p.send(full);p.send(part);p.send('\x1b')
                    p.send(',');wait('Pick up what?');wait('(end)')
                    p.send(full);p.send('2');p.send(part);p.send('\r')
                    # Wait for both acquisition messages. Their order follows
                    # the engine's own sorted menu, not the key order.
                    for _ in range(16):
                        i=p.expect_exact(['QA-DAGGER','QA-SPLIT','--More--'])
                        if i==2:p.send(' ')
                        else:break
                    else:raise AssertionError('No pickup message')
                    wait('QA-DAGGER' if i==1 else 'QA-SPLIT')
                    # A confirmation may still need --More-- before ':'.
                    for _ in range(10):
                        if p.expect_exact(['--More--',pexpect.TIMEOUT],timeout=.3):break
                        p.send(' ')
                    else:raise AssertionError('Pickup confirmations failed to finish')
                    p.send(':');wait('Things that are here:');wait('--More--');p.send(' ')
                    p.send(',');wait('Pick up what?');wait('(end)');p.send('\x1b')
                    p.send('i');wait('(end)');p.send('\x1b')
                p.send('S')
                for _ in range(18):
                    step=p.expect_exact(['--More--','[yn]','[ynq]',pexpect.EOF])
                    if step==3:break
                    p.send(' ' if step==0 else 'y')
                else:raise AssertionError('Unable to save after pickup')
            finally:p.close()
        assert p.exitstatus==0 and any((run/'save').iterdir())
    session(False)
    assert 'mode switch' not in text('panel.txt')
    expected={s.split('\t')[0]:int(s.split('\t')[2]) for s in text('pickup.expected').splitlines()}
    assert all(expected.values()) and expected['QA-LUCK']!=expected['QA-STONE']
    pages,hidden,cancel,accept,reopen=read_menu(run/'pickup.tsv')
    assert [pg for pg,*_ in pages]==[0,1,0] and all(len(rows)==n for _,_,n,rows in pages)
    assert not any(tile for _,_,_,rows in hidden for tile,_ in rows)
    def row(frame,tag):
        page,prompt,n,rows=frame
        assert page==0 and len(rows)==n and n>=3
        tile,s=next((i,s) for i,s in rows if tag in s)
        assert tile==expected[tag],(s,tile,expected[tag])
        return s
    for frame in cancel+accept:
        for tag in expected:row(frame,tag)
    assert [row(frame,'QA-DAGGER')[2] for frame in cancel][:3]==['-','+','-']
    assert row(cancel[-1],'QA-SPLIT')[2]=='+'
    assert all(row(accept[0],tag)[2]=='-' for tag in expected)
    assert row(accept[-1],'QA-DAGGER')[2]=='+'
    assert ' # [2] ' in row(accept[-1],'QA-SPLIT') and any('Count 2' in prompt for _,prompt,*_ in accept)
    def arrows(label,n):
        assert re.search(r'\b'+str(n)+r' [^\n]*arrows named QA-SPLIT',label),label
    arrows(row(accept[0],'QA-SPLIT'),5)
    arrows(row(reopen[0],'QA-SPLIT'),3)
    assert not any('QA-DAGGER' in s for _,_,_,rows in reopen for _,s in rows)
    ground=text('panel.txt').split('Things that are here:')[-1]
    arrows(ground,3)
    assert 'QA-DAGGER' not in ground and 'open=0' in ground
    carried=text('inventory.tsv')
    arrows(carried,2)
    assert 'QA-DAGGER' in carried
    for marker in ('QA-LUCK','QA-STONE','QA-WAND'):
        assert marker in ground and marker not in carried
    for marker in ('QA-SPLIT','QA-DAGGER'):
        assert any(row.startswith('row\t'+str(expected[marker])+'\t') and marker in row for row in carried.splitlines())
    session(True)
    counts={(where,label):int(n) for line in text('after-reload.tsv').splitlines()
            for where,label,n in [line.split('\t')] if label.startswith('QA-')}
    assert counts=={('carried','QA-DAGGER'):1,('carried','QA-SPLIT'):2,
                    ('floor','QA-SPLIT'):3,('floor','QA-WAND'):1,('floor','QA-LUCK'):1,('floor','QA-STONE'):1},counts
    print('PASS comma pickup, paging, hidden icons, selection toggles, Escape, split stack, '
          'ice and floor tiles, ground list, inventory, save and restore.')
