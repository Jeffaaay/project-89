"""Affected motion studies with A08 rebuilt full conductors. Units mm."""
from end9 import *
from collections import defaultdict
from copy import deepcopy
def conductors():
 patches=dict(np.load(B/'rail/overlay.npz'))
 raw={**dict(np.load(A/'dynamic/busCu.npz')),**dict(np.load(A/'dynamic/copper.npz')),**patches}
 parts=defaultdict(list)
 for row in csv.DictReader((A/'dynamic/unionparts.csv').open(encoding='utf-8-sig')):parts[row['conductor']].append(row['part'])
 base=np.load(A/'dynamic/continuous.npz')
 for n in parts:
  s.Z[n]=base
  if any(k+'_v'in patches for k in parts[n]):
   bodies=[md.Manifold(md.Mesh64(np.ascontiguousarray(raw[k+'_v'],dtype=float).round(9),np.ascontiguousarray(raw[k+'_f'],dtype='uint64'))) for k in parts[n]]
   put(n,md.Manifold.batch_boolean(bodies,md.OpType.Add))
  assert s.mesh(n).is_volume and s.mesh(n).body_count==1
 assert len(parts)==52
 def attached(group):
  tags=[k for ref,k in [('B0_palm','proximal'),('B2_out','distal'),('X3_tail','X3'),('X4_tail','X4'),('X5_tail','X5')] if ref in group]
  return [n for n in parts if n.split('_')[0] in tags]
 return attached
def invalidate():
 for cache in (s.bb,s.V,s.BV,s.obj):cache.cache_clear()
def reg():
 m=np.load(E/'arm9.npz')
 s.M[arm]=tm.Trimesh(m[arm+'_v'],m[arm+'_f'],process=False)
 invalidate()
def rerun():
 attached=conductors();reg();rows=[];marks=[]
 for dx in [.10,.15,.20]:
  for n in list(s.M):
   if n.startswith('g5@'):s.M.pop(n)
  invalidate()
  seq=deepcopy(plan)
  for d in seq:
   if 'jig_offset'in d:d['jig_offset']['mm'][0]=dx
   elif d['id']==226.5:d['start'][0]=dx
   else:continue
   if d['path']=='preformed':continue
   mov=d['moving'];fix=d['fixed'];mc=attached(mov);bc=attached(fix)
   for kind,groups in [('body',[(mov,fix)]),('Cu',[(mc,fix+bc),(mov,bc)])]:
    fails=[];pairs=0;events=0
    for a,b in groups:
     if not a or not b:continue
     hits,count,positions=s.shift({**d,'moving':a,'fixed':b},.10,True)
     fails+=[h for h in hits if h[-1] in ('blocked','unresolved')]
     pairs+=count;events+=len(hits)
     marks.extend(dict(dx=dx,stage=d['id'],role=kind,moving=p[1],obstacle=p[2],n=p[3],first=p[4],last=p[5],max_mm3=p[6],treatment=p[-1])for p in hits)
    rows.append(dict(dx=dx,id=d['id'],name=d['label'],role=kind,positions=positions,examined=pairs,touches=events,fail=len(fails)))
    if fails:print('FAIL',fails[:5],flush=True)
  if dx==.15:
   (E/'stages9.json').write_text(json.dumps([d for d in seq if ('jig_offset'in d or d['id']==226.5)and d['path']!='preformed'],indent=1))
  for kind in ('body','Cu'):
   zz=[r for r in rows if r['dx']==dx and r['role']==kind]
   print(dx,kind,len(zz),*[sum(r[k]for r in zz)for k in ('positions','examined','fail')],flush=True)
 save('feed',rows);save('touch',marks)
if __name__=='__main__':rerun()
