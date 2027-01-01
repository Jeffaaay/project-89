"""Assemble one digital index. Dimensions in mm, radian key traces, degree CAD axes."""
from pathlib import Path
import os,sys,json,csv
D=Path(__file__).resolve().parent
P8=D.parent/'A08'
sys.path[:0]=[str(P8),str(D/'anchor')]
from path8 import *
D=Path(__file__).resolve().parent
from anchor9 import load9
from tool8 import equipment
from functools import lru_cache
def log(name,cols,items):
 with (D/(name+'.csv')).open('w',newline='',encoding='utf8')as f:
  w=csv.writer(f);w.writerow(cols.split());w.writerows(items)
def init():
 a=Rig8(True)
 os.chdir(D)
 b=load9();a.parts.update(b)
 for n,(m,*_) in b.items():a.attach(n,m)
 ck=a.core
 extra={}
 for path,names in [('palm/leads9',['L1_lead1','L1_lead2','L1_lead3']),('end/arm9',['ARM4_drive']),('drive',['L2_sleeve','L2_keyshaft','L2_fill'])]:
  z=np.load(D/(path+'.npz'))
  for n in names:
   m=tm.Trimesh(z[n+'_v'],z[n+'_f'])
   assert m.is_volume,n
   j=0 if n.startswith('L1_') else 3 if n=='ARM4_drive'else 1
   ck.t[n]=m;ck.bs[n]=m.bounds;ck.m.pop(n,None);ck.a.pop(n,None)
   a.gr[n]=ck.gc[n]=j;ck.cc[n]=c='wire' if j==0 else 'adh' if n.endswith('fill')else 'fork' if n.startswith('ARM')else 'shaft'
   ck.rc[n]='fixed' if j==0 else 'joint'
   a.attach(n,ck.mesh(n))
   if n not in a.ints:a.ints.append(n)
   extra[n]=(solid(m),c,j,(0,0,0),0)
 assert len(a.ints)==263
 return a,extra
def sample(hz=240,name='trace'):
 trace=np.loadtxt(D/'key'/(name+'.csv'),delimiter=',',skiprows=1)
 x=np.arange(-round(.3*hz),round(.625*hz)+1)/hz
 return np.array([np.interp(x,trace[:,0],v)for v in trace.T]).T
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
 zz=np.load(D/'end'/'tool9.npz')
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
 package(*init())
