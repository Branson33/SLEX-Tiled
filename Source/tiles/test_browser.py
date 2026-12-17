"""Offline browser regression tests. Requires Playwright and Chromium.

    python3 test_browser.py ../Audit --sheets /path/to/SLEX
    python3 test_browser.py ../Audit --pages /path/to/SLEX --chromium /path/to/chromium

With --pages, exercise the actual four release documents. Otherwise rebuild
temporary copies from the audit tables. Neither mode edits the release.
"""
import argparse
import csv
import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
from playwright.sync_api import sync_playwright, expect

HERE = Path(__file__).resolve().parent


def read(path, name):
    return json.loads((path/(name + '.json')).read_text(encoding='utf8'))


def tables(path):
    with (path/'catalog.tsv').open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def generate(root, audit, sheets=None):
    if sheets:
        directory = root/'win/share'
        directory.mkdir(parents=True)
        for stem in ('other', 'monsters', 'objects'):
            shutil.copy(sheets/(stem + '.txt'), directory)
    for stem in ('preview', 'field', 'item_atlas'):
        subprocess.run([sys.executable, HERE/(stem+'.py'), audit], cwd=root, check=True)
    rows = [[int(v) if k in ('slot','tile','sharing') else v for k,v in r.items()]
            for r in tables(audit)]
    payload = json.dumps([rows, *[read(audit,n) for n in ('art','duplicates','summary')]],
                         separators=(',',':')).replace('<','\\u003c')
    text = (HERE/'workshop.html').read_text(encoding='utf8').replace('/*PAYLOAD*/',payload)
    (root/'SLEX-Workshop.html').write_text(text,encoding='utf8')


MARKUP = '</script><script>window.unexpected=1</script>'


def fixture(root):
    # Sparse, unsorted source slots and a relocated artifact with a known variant.
    # Include stale size metadata, an invalid tile and a deliberately blank tile.
    art = [['ASCII',''], ['coin','M'*120+'X'*7+'M'*129],
           ['alternate','QD'*128], ['blank','M'*256]]
    rows = [
        ('object',91,MARKUP,'','tool','k1','s1',0,'Unresolved',1),
        ('object',9001,'gold piece','','coin','k2','s2',1,'Frozen',1),
        ('object',15,'gray cloth','','armor','k3','s3',3,'Generated',1),
        ('object',37,'blue cloth','','armor','k4','s4',92,'Preserved',1),
        ('object',28,'old coin','','coin','k5','s5',1,'Reviewed',1),
        ('object',95,'old armor','','armor','k6','s6',0,'Blocked',1),
        ('dungeon',75,'S_new','','map','k7','s7',2,'Terrain',1),
        ('dungeon',31,'S_room','','map','k8','s8',1,'Legacy',1)
    ]
    with (root/'catalog.tsv').open('w', encoding='utf8', newline='') as f:
        out = csv.writer(f, delimiter='\t')
        out.writerow('kind slot name appearance family key signature tile status sharing'.split())
        out.writerows(rows)
    m = dict(tile=1,inks='X',form='Coin',extent=[1,1,1])
    k = dict(tile=2,inks='QD',form='Identified')
    data = dict(art=art,items={'9001':dict(visible=m,known=k),'91':dict(visible=m,known=k)},
                artifacts=[dict(id=842,slot=9001,label='The Red Sword',**k),
                           dict(id=7,slot=9001,label='Fallback',tile=0),
                           dict(id=56,slot=0,label='Unresolved',tile=0)],
                rooms={'NEW':dict(id=42,style=MARKUP,silent=False,tiles=[2])},
                duplicates=dict(exact=[],palette=[]),summary=dict(keys=len(rows),distinct=2))
    for n,d in data.items():
        (root/(n+'.json')).write_text(json.dumps(d),encoding='utf8')
    generate(root,root)


def open_page(p,root,name):
    p.goto((root/('SLEX-'+name+'.html')).as_uri())
    for width,height in ((320,560),(390,760),(920,740),(1360,820)):
        p.set_viewport_size(dict(width=width,height=height))
        assert p.evaluate('document.documentElement.scrollWidth <= innerWidth'),(name,width)
    assert not p.evaluate('window.unexpected')


def download(p,selector):
    with p.expect_download() as result:
        p.click(selector)
    return result.value.path().read_bytes()


def item_test(p,root,audit):
    open_page(p,root,'Item-Atlas')
    obj = [r for r in tables(audit) if r['kind']=='object']
    relics = [a for a in read(audit,'artifacts') if a.get('label')]
    expect(p.locator('#count')).to_have_text(f'{len(obj):,} object slots')
    assert p.evaluate('lists.every(l=>new Set(l).size===l.length)&&lists.flat().length===rows.length')
    assert p.evaluate('examples[3][2][0]>examples[2][2][0]&&examples[2][2][2]>examples[1][2][2]')
    assert p.evaluate("Array.from(document.querySelectorAll('canvas')).every(c=>c.width===16&&c.height===16)")
    if len(obj)>30:
        p.click('#next')
        assert p.evaluate('selected===rows[hits[30]]')
        p.click('#prev')
    wand = next(r for r in obj if r['family']=='wand' and r['appearance'])
    p.fill('#query','#'+wand['slot'])
    assert wand['appearance'] in p.inner_text('#title')
    p.click('#clear')
    p.select_option('#family','wand')
    expect(p.locator('#count')).to_have_text(f"{sum(r['family']=='wand' for r in obj):,} object slots")
    p.click('#clear')
    p.fill('#query','purple-red potion')
    assert 'purple-red' in p.inner_text('#title')
    p.select_option('#shade','D')
    assert p.locator('.card').count()
    p.click('#artifacts')
    expect(p.locator('#count')).to_have_text(f'{len(relics):,} artifacts')
    p.fill('#query','the red sword')
    expect(p.locator('#title')).to_have_text('The Red Sword')
    raw = download(p,'#save')
    assert raw[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',raw[16:24])==(16,16)
    p.set_viewport_size(dict(width=360,height=500))
    p.locator('.card').first.click()
    expect(p.locator('#focus')).to_be_visible()
    p.keyboard.press('Escape')
    expect(p.locator('#focus')).to_be_hidden()
    p.fill('#query','#-1')
    expect(p.locator('#save')).to_be_disabled()
    print('PASS item search, colors, families, pagination, responsive details and native PNG export')


def upload(p,data,accept=True):
    if accept:
        p.once('dialog',lambda d:d.accept())
    p.set_input_files('#file',dict(name='decisions.json',mimeType='application/json',buffer=data))
    p.wait_for_function("document.querySelector('#file').value===''")


def workshop_test(p,root,audit):
    rows=tables(audit)
    special=sum(r['kind']=='monster' and r['status']=='Special' for r in rows)
    traps=sum(r['kind']=='trap' for r in rows)
    assert special and traps
    open_page(p,root,'Workshop')
    p.click('#clear')
    p.select_option('#kind','object')
    p.select_option('#state','Item')
    p.fill('#q','gold piece')
    expect(p.locator('#name')).to_have_text('gold piece')
    assert p.input_value('#state')=='Item'
    p.fill('#q','')
    expect(p.locator('#next')).to_be_enabled()
    p.click('#next')
    assert p.evaluate('selected===matched[36]')
    p.click('#prev')
    p.click('#clear')
    p.select_option('#kind','monster')
    p.select_option('#state','Special')
    assert p.evaluate("n => matched.length===n && matched.every(r=>current(r))",special)
    p.select_option('#state','Missing')
    expect(p.locator('.card')).to_have_count(0)
    p.select_option('#kind','trap')
    expect(p.locator('.card')).to_have_count(0)
    p.select_option('#state','')
    assert p.evaluate('n => matched.length===n && matched.every(r=>current(r))',traps)
    p.locator('.card').first.click()
    p.click('#block')
    assert p.evaluate("pixels===blank")
    p.click('#keep')
    assert '256 pixels' in p.inner_text('#msg')
    p.click('#grid')
    p.locator('#board').scroll_into_view_if_needed()
    b=p.locator('#board').bounding_box()
    x,y=b['x']+b['width']/32,b['y']+b['height']/32
    p.mouse.move(x,y)
    p.mouse.down()
    p.mouse.move(x+b['width']*15/16,y)
    p.mouse.up()
    assert p.evaluate("pixels.startsWith('A'.repeat(16))")
    p.click('#undo')
    assert p.evaluate('pixels===blank')
    p.locator('#board').click(position=dict(x=6,y=7))
    p.locator('#board').click(position=dict(x=41,y=62))
    p.locator('#board').click(position=dict(x=78,y=102))
    p.locator('#board').click(position=dict(x=144,y=150))
    p.locator('#board').click(position=dict(x=270,y=231))
    p.locator('#board').click(position=dict(x=100,y=12),button='right')
    assert p.evaluate("ink==='M'&&historyStack.length===5")
    p.locator('#board').click(position=dict(x=6,y=7),button='right')
    assert p.evaluate("ink==='A'&&historyStack.length===5")
    signature, key, drawing=p.evaluate('[selected[6],selected[5],pixels]')
    p.once('dialog',lambda d:d.dismiss())
    upload(p,b'{}',False)
    assert p.evaluate('dirty&&pixels')==drawing
    p.click('#next')
    assert p.evaluate('pixels')==drawing
    p.once('dialog',lambda d:d.dismiss())
    p.locator('.card').first.click()
    assert p.evaluate('pixels')==drawing
    p.click('#exporter')
    assert 'revert' in p.inner_text('#notice')
    p.click('#keep')
    p.select_option('#state','Staged')
    expect(p.locator('#result')).to_have_text('1 matching slots')
    saved=download(p,'#exporter')
    assert json.loads(saved)=={key:dict(signature=signature,pixels=drawing)}
    p.click('#block')
    assert json.loads(download(p,'#exporter'))[key]['pixels'] is None
    upload(p,saved)
    assert p.evaluate('pixels')==drawing
    for invalid in [b'[]',b'{"__proto__":null}',saved.replace(signature.encode(),b'old'),
                    saved.replace(b'"pixels":',b'"pixels":null,"pixels":'),
                    saved.replace(b'"pixels":',b'"unknown":0,"pixels":'),
                    saved.replace(drawing.encode(),b'Q'*256)]:
        upload(p,invalid,False)
        assert p.evaluate('pixels')==drawing and p.inner_text('#notice')!='Decisions loaded'
    recolor=p.evaluate("art.find(t=>valid(t?.[1]))[1].replace(/[A-Z]/g,s=>s==='A'?'Z':String.fromCharCode(s.charCodeAt(0)-1))")
    upload(p,saved.replace(drawing.encode(),recolor.encode()),False)
    assert 'recolor' in p.inner_text('#notice') and p.evaluate('pixels')==drawing
    p.click('#discard')
    expect(p.locator('#editor')).to_be_hidden()
    assert json.loads(download(p,'#exporter'))=={}
    p.click('#clear')
    for state in ('Exact duplicates','Palette variants','Shared'):
        p.select_option('#state',state)
        assert p.locator('.card').count()
    print('PASS editor drag, undo, blank designs, dirty navigation, staging, import validation and export')


def other_test(p,root,audit):
    open_page(p,root,'Dungeon-Atlas')
    rooms=read(audit,'rooms')
    assert p.locator('#pick option').count()==len(rooms)
    p.evaluate("for(const k of Object.keys(rooms)){select.value=k;show()}")
    p.locator('#tools button').first.click()
    assert p.locator('#gallery button').count()==sum(r['kind']=='dungeon' for r in tables(audit))
    p.locator('#gallery button').last.click()
    assert p.inner_text('#focus').startswith('CENTER')
    p.select_option('#pick',index=0)
    assert p.inner_text('#focus')==''
    open_page(p,root,'Tile-Preview')
    p.click('#b')
    assert p.get_attribute('#b','aria-pressed')=='true'
    p.click('#toggle')
    expect(p.locator('#toggle')).to_have_text('Show tiles')
    p.click('#toggle')
    p.click('#a')
    p.locator('#c').click(position=dict(x=5,y=5))
    assert ' / ' in p.inner_text('#info')
    print('PASS every room, gallery placement, replay turns, ASCII toggle and map inspection')


def fixture_test(p,root):
    fixture(root)
    open_page(p,root,'Item-Atlas')
    expect(p.locator('#title')).to_have_text('gold piece')
    assert '#9001' in p.inner_text('#tag') and '7 × 1 px' in p.inner_text('#spec')
    p.click('#variant button:last-child')
    assert '16 × 16 px' in p.inner_text('#spec')
    p.select_option('#shade','D')
    assert p.evaluate('named') and p.locator('.card').count()==1
    p.click('#clear')
    for i in (15,37,91):
        p.fill('#query','#'+str(i))
        expect(p.locator('#save')).to_be_disabled()
        assert 'Marker' in p.inner_text('#spec')
    expect(p.locator('#title')).to_have_text(MARKUP)
    p.click('#artifacts')
    expect(p.locator('#title')).to_have_text('The Red Sword')
    assert '#842' in p.inner_text('#tag') and '#9001' in p.inner_text('#spec')
    p.fill('#query','#7')
    assert 'Base item fallback' in p.inner_text('#spec')
    p.fill('#query','#56')
    assert 'Marker' in p.inner_text('#spec')
    open_page(p,root,'Workshop')
    for state in ('Frozen','Generated','Unresolved','Preserved'):
        p.select_option('#state',state)
        assert p.locator('.card').count()==1
    saved=json.loads(download(p,'#exporter'))
    assert set(saved)=={'k5','k6'} and saved['k6']['pixels'] is None
    other_test(p,root,root)
    assert 'ASCII' in p.inner_text('#info')
    print('PASS relocated slots, unknown, missing and blank artwork, imported statuses and literal markup')


def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('audit',type=Path)
    a.add_argument('--pages',type=Path)
    a.add_argument('--sheets',type=Path)
    a.add_argument('--chromium')
    args=a.parse_args()
    audit=args.audit.resolve()
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as tools:
        root=args.pages.resolve() if args.pages else Path(tmp)
        if not args.pages:
            generate(root,audit,args.sheets)
        browser=tools.chromium.launch(executable_path=args.chromium,args=['--disable-gpu'])
        p=browser.new_page()
        p.set_default_timeout(5000)
        errors=[]
        p.on('pageerror',lambda err:errors.append(str(err)))
        item_test(p,root,audit)
        workshop_test(p,root,audit)
        other_test(p,root,audit)
        special=Path(tmp)/'special'
        special.mkdir()
        fixture_test(p,special)
        assert not errors,errors
        browser.close()


if __name__=='__main__':
    main()
