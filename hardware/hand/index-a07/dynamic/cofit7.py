from cofeed7 import *
from net7 import *
from collections import Counter
import manifold3d as md
from pathlib import Path
def fits():
 cu=load('continuous')
 bodies={}
 for n in ('proximal','distal','X3','X4','X5'):
  if n.startswith('X'):e=[n+'_tail']
  else:e=[k for k in select(n[:4])[0]if not k.startswith(('Cu_','X','Cover'))]
  arr=[solid(Z[k])for k in e]
  bad=[name for name,v in zip(e,arr)if v.is_empty()]
  assert not bad,bad
  u=md.Manifold.batch_boolean(arr,md.OpType.Add)
  print(n,len(e),u.status(),u.volume(),flush=True)
  bodies[n]=u
 rows=[]
 for n,m in cu.items():
  k=n.split('_')[0]
  v=solid(m)
  gap=v-bodies[k]
  rows.append([n,v.volume(),gap.volume(),gap.status()==md.Error.NoError])
  if abs(gap.volume())>1e-8:print(n,v.volume(),gap.volume(),gap.bounding_box(),flush=True)
 print('n',len(rows),'positive',len([r for r in rows if r[2]>1e-8]),'worst',max(rows,key=lambda r:r[2]))
 table('cofit7.csv','net copper_mm3 outside_mm3 boolean_ok',rows)
if __name__=='__main__':fits()
