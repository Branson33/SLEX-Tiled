import sys,random,copy
from pathlib import Path
from atlas import *
root=Path(sys.argv[1])
rows=load(root,here/'entities.tsv')
baseline=read(here/'baseline.json')
def run(r,changes={}):
 return compile_rows(r,legacy(root),changes,baseline)
def must_fail(f):
 try:f()
 except ValueError:return
 raise AssertionError('invalid input accepted')
m,s,b,d=run(rows)
assert b==baseline and not any(d.values())
assert len(rows)==59757 and len(b)==59174
shuffle=rows.copy()
random.Random(302).shuffle(shuffle)
assert run(shuffle)[0]==m
a=list(rows[0]);a[1],a[2]=49673,'QA specimen'
m2,s2,b2,d2=run([*rows,tuple(a)])
assert len(d2['new'])==1 and m2[key(a)][0]==0
def approved(k,p):return {k:dict(signature=s[k],pixels=p)}
k=key(rows[0]);original=build()['ant','small ant']
test=approved(k,original)
assert run(rows,test)[0][k][1]=='Reviewed'
assert run(rows,approved(k,None))[0][k][1]=='Blocked'
alt=list(rows[0]);alt[-1]='23'
assert run([alt]+rows[1:])[0][k][1]=='Changed'
must_fail(lambda:run([alt]+rows[1:],test))
must_fail(lambda:run(rows,approved(k,'A'*256)))
must_fail(lambda:run(rows,approved(k,'Z'*256)))
must_fail(lambda:run(rows,approved(k,build()['ant','ant'])))
must_fail(lambda:run(rows,approved(k,build()['ant','ant'].replace('M','D'))))
must_fail(lambda:run(rows,{'bad':{}}))
must_fail(lambda:unique_pairs([('x',1),('x',1)]))
reorder=list(rows)
for j in (0,1):
 r=list(rows[j]);r[1]=1-j;reorder[1-j]=tuple(r)
a,_,_,d=run(reorder,test)
assert a[k][1]=='Reviewed' and len(d['moved'])==2
items=[r for r in rows if r[0]=='object']
ruby={r[4]:m[key(r)][0] for r in items if r[3]=='ruby'}
assert ruby['potion']!=ruby['ring'] and ruby['ring']*ruby['potion']>0
red={m[key(r)][0] for r in items if r[3]=='red' and r[4]=='gem'}
assert len(red)==1 and 0 not in red
assert all(m[key(r)][0] for r in items)
assert len({key(r) for r in items if r[3]=='gray' and r[4]=='gem'})==1
assert len({key(r) for r in rows if r[2]=='weregiantant'})==2
assert set(build())<=set((r[4],r[2]) for r in rows if r[0]=='monster')
print('PASS baseline, shuffle, insertion, moved IDs, stale decisions, acceptance, rejection, colors, duplicate keys, class and appearance isolation')
