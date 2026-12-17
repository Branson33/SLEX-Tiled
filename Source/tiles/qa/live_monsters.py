"""Independently resolve installed map drawings and compare live publications."""
import csv,json
from pathlib import Path

class MonsterChecks:
    def __init__(self, catalog:Path, work:Path, old:bool):
        self.work=work
        self.unseen,self.unknown=json.loads((catalog.parent/'effects.json').read_text())['tileMarker']
        with catalog.open(encoding='utf8',newline='') as stream:
            rows=list(csv.DictReader(stream,delimiter='\t'))
        monsters=[r for r in rows if r['kind']=='monster']
        self.gap=next(int(r['slot']) for r in monsters if r['name']=='mail daemon')
        self.old=old
        self.samples={int(r['slot']):r for r in monsters if int(r['tile']) and not (old and int(r['slot'])==self.gap)}
        self.studies=len(self.samples)
        self.sky={}
        if old:
            for name in ('misnamed starlit sky','wrong named starlit sky','erroneous starlit sky'):
                runtime=next(int(r['slot']) for r in monsters if r['name']==name)
                assert runtime>self.gap
                self.samples[runtime+1]=monsters[runtime+1]
                self.sky[runtime+1]=runtime
        # Both sides of the optional MAIL row are exercised even if upstream
        # changes or Workshop overrides retire all drawings from one side.
        for group in (monsters[:self.gap],monsters[self.gap+1:]):
            for covered in (True, False):
                control=next((r for r in group if bool(int(r['tile']))==covered and
                    r['status'] in ('Missing','Candidate','Recipe') and r['family'] not in ('worm_tail','light')),None)
                if control:self.samples[int(control['slot'])]=control
        assert self.samples,'No monster controls'
        (work/'studies.txt').write_text(''.join(f'{i}\n' for i in sorted(self.samples)),encoding='ascii')
        def lookup(kind,name):
            return int(next(r['tile'] for r in rows if r['kind']==kind and r['name']==name))
        self.gold=lookup('object','gold piece')
        self.body=lookup('object','corpse')
        self.floor=lookup('dungeon','S_room')
        assert self.gold and self.body and self.floor

    def verify(self,restored=False):
        name='restored-monsters.tsv' if restored else 'monsters.tsv'
        with (self.work/name).open(encoding='cp1252',errors='replace',newline='') as f:
            log=list(csv.DictReader(f,delimiter='\t',quoting=csv.QUOTE_NONE))
        modes=('seen','pet','detected','ridden','unseen','revealed','corpse','gold')
        assert len(log)==len(self.samples)*len(modes)+1
        names={}
        if self.old:
            data=(self.work/('restored-sky.tsv' if restored else 'sky.tsv')).read_text('cp1252',errors='replace')
            names={int(k):v for k,v in (line.split('\t',1) for line in data.splitlines())}
            assert set(names)==set(self.sky.values()) and all(names.values())
        data=(self.work/('restored-dynamic.tsv' if restored else 'dynamic.tsv')).read_text('cp1252',errors='replace')
        dynamic={int(k):v for k,v in (line.split('\t',1) for line in data.splitlines())}
        assert len(dynamic)==29 and all(dynamic.values())
        for i,(slot,entry) in enumerate(sorted(self.samples.items())):
            expected=self.unknown if slot in self.sky else int(entry['tile'])
            expected_name=dynamic.get(slot-int(self.old and slot>self.gap),entry['name'])
            if slot in self.sky:assert expected_name==names[self.sky[slot]]
            for j,mode in enumerate(modes):
                row=log[i*len(modes)+j]
                assert int(row['slot'])==slot and int(row['runtime'])==slot-int(self.old and slot>self.gap),row
                assert row['name']==expected_name and row['mode']==mode,(entry,row)
                assert row['glyph']==row['requested'] and row['hero']=='0',row
                want={'unseen':self.unseen,'gold':self.gold,'corpse':self.body}.get(mode,expected)
                assert int(row['tile'])==want,(entry,row,want)
        last=log[-1]
        assert last['mode']=='floor' and last['glyph']==last['requested'] and last['hero']=='0' and int(last['tile'])==self.floor,last
        if restored:
            original=(self.work/'dynamic.tsv').read_text('cp1252',errors='replace')
            assert sorted(dynamic.values())==sorted(line.split('\t',1)[1] for line in original.splitlines())
            # Every new and restored label was verified independently.
            with (self.work/'monsters.tsv').open('rb') as before,(self.work/name).open('rb') as after:
                for a,b in zip(before,after,strict=True):
                    if a==b:continue
                    x,y=a.split(b'\t'),b.split(b'\t')
                    assert int(x[1]) in dynamic and x[:2]+x[3:]==y[:2]+y[3:]
        print('PASS', 'restored' if restored else 'new',len(self.samples),'monster cases, 29 dynamic name buffers checked, including',self.studies,
            'assigned entries, pet, detected, ridden, invisible, reappearance, corpse, gold and floor restoration.'+(' Verified three randomized sky names and neutral sky markers.' if self.old else ''))
