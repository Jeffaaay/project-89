"""Baseline adapter. All dimensions are millimetres, hinges ordered MCP flex, side, PIP, DIP."""
import sys,os
from pathlib import Path
R8=Path(__file__).resolve().parent
R7=R8.parent/'A07';sys.path.insert(0,str(R7))
from motion7 import *
from functools import lru_cache
@lru_cache(maxsize=1)
def scene():
 os.chdir(R7)
 ck,gr=model()
 for file in ('sleeve7','lidparts'):imported(file)
 st=Scan();os.chdir(R8)
 return st,gr
def combine8(bodies):
 a=md.Manifold.batch_boolean(list(bodies),md.OpType.Add)
 assert a.status()==md.Error.NoError
 return a
def union8(ck,*names):return combine8([ck.mesh(n) for n in names])
def stats(a):
 return [round(x.volume(),8) for x in a.decompose() if abs(x.volume())>1e-7]
def near(bs,bt):return np.min(np.minimum(bs[1],bt[1])-np.maximum(bs[0],bt[0]))
def write8(n,head,rows):
 with (R8/(n+'.csv')).open('w',newline='',encoding='utf-8')as f:
  w=csv.writer(f);w.writerow(head.split());w.writerows(rows)
if __name__=='__main__':
 ck,gr=scene()
 for n,m in ck.t.items():
  if n.startswith(('case','lid','pad','ARM')):print(n, np.round(m.bounds.flatten(),3),stats(ck.mesh(n)))
 for sign,name in enumerate(('ventral','dorsal')):
  for g,ids in [(2,[11]),(3,[13,21]),(4,[15,19])]:
   keys=[f'lid{g}_{s+sign}' for s in ids]+([f'case{g}_{name}'] if g<4 else [])
   u=union8(ck,*keys)
   print(keys,stats(u),sum(ck.mesh(x).volume()for x in keys)-u.volume(),u.status())
   if g==4:print('pad',stats(u+ck.mesh('pad4_'+str(17+sign))))
