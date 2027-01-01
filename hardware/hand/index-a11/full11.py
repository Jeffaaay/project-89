"""Assemble one digital index. Dimensions in mm, radian key traces, degree CAD axes."""
from pathlib import Path
import os,sys,json,csv
D=Path(__file__).resolve().parent
P9=D.parent/'A09'
sys.path[:0]=[str(P9),str(D.parent/'A10/pad')]
from full9 import *
import full9,pad10
D=Path(__file__).resolve().parent
P9=D.parent/'A09'
def log(name,cols,items):
 with (D/(name+'.csv')).open('w',newline='',encoding='utf8')as f:
  w=csv.writer(f);w.writerow(cols.split());w.writerows(items)
def init():
 a,e=full9.init()
 os.chdir(D)
 b=pad10.load10();a.parts.update(b)
 for n,(m,*_) in b.items():a.attach(n,m)
 z=np.load(D/'sensor/candidate.npz')
 ck=a.core
 for n,c,j,role in json.load(open(D/'sensor/candidate.json')):
  m=tm.Trimesh(z[n+'_v'],z[n+'_f'],process=False)
  assert m.is_volume and n in a.ints
  ck.t[n]=m;ck.bs[n]=m.bounds;ck.m.pop(n,None);ck.a.pop(n,None)
  a.attach(n,ck.mesh(n));e[n]=(solid(m),c,j,(0,0,0),0)
 return a,e
def sample():
 return np.loadtxt(D/'visual/poses.csv',delimiter=',',skiprows=1)
def coil():
 angle=np.rad2deg(sample()[:,3:7])
 np.savez_compressed(D/'visual/rolling.npz',**{'F%d_spiral'%k:np.array([j7.spiral(k,p[k-2]).vertices for p in angle],dtype=np.float32)for k in (2,3,4)})
def package(a,e):
 from tool8 import test
 t,r=equipment(a)
 for n in a.added:
  for m in t:
   if t[m][-1]==a.parts[n][-1] and n.startswith('piece4'):assert (a.parts[n][0]^t[m][0]).volume()<1e-7
 rec=[];z={}
 for n,(m,c,g,d,st)in {**a.parts,**t,**e}.items():
  v=asmesh(m)
  rec.append([n,c,g,[float(x)for x in d],st]);z[n+'_v']=v.vertices;z[n+'_f']=v.faces
 zz=np.load(P9/'end'/'tool9.npz')
 for n in ('jig_base','jig_slide'):
  rec.append([n,'tool',0,[0,-1,0],212]);z[n+'_v']=zz[n+'_v'];z[n+'_f']=zz[n+'_f']
 np.savez_compressed(D/'visual/case.npz',**z)
 json.dump(rec,open(D/'visual/case.json','w'),indent=1)
 q=a.static()
 log('final_seats','shell peer mm3 hit',q)
 print('final',len(q),[r for r in q if r[-1]],flush=True)
 a.motion(.025)
 log('closure','station body dx dy dz step offsets against tests failures',a.ticks)
 log('closure_hit','station body peer at_mm volume',a.bad)
 print('closure',sum(r[-2]for r in a.ticks),len(a.bad),flush=True)
 a.bad=[];a.ticks=[]
 # Route all A08 tool results into this candidate folder.
 import tool8 as tool,path8 as ph
 tool.write8=ph.write8=log
 test(a,t,r)
if __name__=='__main__':
 package(*init());coil()
