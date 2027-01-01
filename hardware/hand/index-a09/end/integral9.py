"""Full A07 integral mechanics + A08 conductor artwork + modified A09 ARM4, no other changes."""
from feed9 import *
def full():
 patch={u['id']:u for u in json.loads((E/'stages9_integral.json').read_text())}
 stages=json.loads((A/'mech/sequence-cofeed-integral-staged.json').read_text())
 for n in ['feed_motor','feed_signal']:s.Z[n]=np.load(A/'shell7.npz')
 for n in ['L2_keyshaft','L2_sleeve']:
  s.Z[n]=np.load(A/'mech/integral.npz');s.M.pop(n,None)
 reg();attached=conductors()
 rows=[];bad=[]
 for stored in stages:
  d=patch.get(stored['id'],stored)
  if d['path']=='preformed':continue
  m=d['moving'];b=d['fixed'];mc=attached(m);bc=attached(b)
  for mode,groups in [('body',[(m,b)]),('Cu',[(mc,b+bc),(m,bc)])]:
   if not any(a and z for a,z in groups):continue
   pairs=failed=0
   for a,z in groups:
    if not a or not z:continue
    ff,cnt,N=s.shift({**d,'moving':a,'fixed':z},.1,True)
    err=[x for x in ff if x[-1]in ('blocked','unresolved')]
    bad.extend(err);pairs+=cnt;failed+=len(err)
    if err:print('failed',d['id'],err[:3],flush=True)
   rows.append(dict(stage=d['id'],label=d['label'],role=mode,poses=N,neighbors=pairs,fail=failed))
 save('integral',rows)
 for mode in ['body','Cu']:
  z=[r for r in rows if r['role']==mode]
  print(mode,len(z),*[sum(r[k]for r in z)for k in ('poses','neighbors','fail')])
 assert not bad
if __name__=='__main__':full()
