from lap7 import *
from net7 import load
from local7 import fm,obj,gap
import numpy as np
cu=load('busCu')
source=next(c for c in cases()if c[0]=='M5'and c[1]=='J1')
_,_,_,_,_,plates,wires=source
def thinpad(h):
 m=tm.creation.extrude_polygon(h,.018,engine='manifold')
 T=np.eye(4);T[:3,:3]=np.eye(3)[:,[1,2,0]];T[0,3]=48.67
 return m.apply_transform(T)
P={n:fm(thinpad(p))for n,p in plates.items()}
M={n:fm(cu['B3_out_pad_'+n])for n in plates}
rows=[]
for mode in ['flat','axial']:
 d=.04 if mode=='axial'else 0.
 steps=[(d,h)for h in np.arange(8.25,-.0001,-.025)]
 if d:steps+=[(h,0.)for h in np.arange(.035,-.0001,-.005)]
 for x0,y0 in steps:
  plates0={n:obj(p,[x0,0,0])for n,p in P.items()}
  wires0={n:obj(m,[0,y0,0])for n,m in M.items()}
  own=[];diff=[]
  for n,p in plates0.items():
   for k,w in wires0.items():
    d0=gap(p,w)
    (own if n==k else diff).append(d0)
  rows.append([mode,x0,y0,min(own),min(diff),sum(z<1.e-7 for z in own),sum(z<1.e-7 for z in diff)])
 this=[r for r in rows if r[0]==mode]
 print(mode,len(this),sum(r[-1]>0 for r in this),max(r[-1]for r in this),min(r[-3]for r in this),this[-1])
table('seating7.csv','mode offset_mm y_mm closest_mm other_mm right wrong',rows)
