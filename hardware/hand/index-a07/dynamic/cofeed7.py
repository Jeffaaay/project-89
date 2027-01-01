from envelope7 import model
from net7 import *
import fcl,time
from functools import lru_cache
def loadset():
 meshes,grp=model(False)
 meshes={n:m for n,m in meshes.items() if not n.startswith(('case','feed'))}
 full=load('continuous')
 for n,m in full.items():
  if n.startswith(('proximal','distal')):meshes['Cu_'+n]=m
 partial={**load('busCu'),**load('copper')}
 for n,m in partial.items():
  if n.startswith(('B2_in_','F3_')):meshes['shortCu_'+n]=m
 return meshes
Z=loadset()
bb={n:v.bounds for n,v in Z.items()}
@lru_cache(None)
def trans(n):return fm(Z[n])
@lru_cache(None)
def fixed(n):return obj(trans(n))
@lru_cache(None)
def V(n):return solid(Z[n])
def select(name):
 a=[];b=[]
 sections={'prox':('B0_','B1_','B2_in','F2_','F3_','Cover2_','Cover3_','X3_busBond','Cu_proximal_'),'dist':('B2_out','F4_','B3_out','Cover4_','X4_busBond','Cu_distal_'),'F3':('F3_','Cover3_','B2_in','X3_busBond','shortCu_')}
 pending={'P_L2_out','P_L3_in','P_L4_out'}
 for n in Z:
  if n.startswith(sections[name]):a.append(n)
  elif n.startswith(('Cu_','shortCu_')):continue
  else:b.append(n)
 return a,b,pending
def path(a,b,vec,step=.2):
 u=np.array(vec,float);u=u/np.linalg.norm(u)
 length=max(float(np.max(bb[n]@u))for n in b)-min(float(np.min(bb[n]@u))for n in a)
 # projected extent is exact for a coordinate axis, use conservative interval for diagonal slides
 length=max(float(np.maximum(bb[n][0]*u,bb[n][1]*u).sum())for n in b)-min(float(np.minimum(bb[n][0]*u,bb[n][1]*u).sum())for n in a)
 if length<0:return [0,0,0,0,'','',0]
 offsets=np.arange(0.,length+step*1.1,step)
 if step<.15:offsets=np.r_[0.,offsets[1:]-step*.5]
 aa=np.array([bb[n]for n in a]);bb0=np.array([bb[n]for n in b])
 baseA=aa[:,1,None,:]-bb0[None,:,0,:]
 baseB=bb0[None,:,1,:]-aa[:,0,None,:]
 count=0
 for idx,d in enumerate(offsets):
  v=u*d
  ai,bi=np.where(np.min(np.minimum(baseA+v,baseB-v),axis=2)>2.e-6)
  poses={}
  for i,j in zip(ai,bi):
   m=a[i];k=b[j];count+=1
   if m not in poses:poses[m]=obj(trans(m),v)
   if not fcl.collide(poses[m],fixed(k),fcl.CollisionRequest(),fcl.CollisionResult()):continue
   if V(m).is_empty()or V(k).is_empty():
    return [idx+1,count,-1,d,m,k,-1]
   inter=V(m).translate(v)^V(k)
   vol=inter.volume()
   if vol>1.e-7:return [idx+1,count,1,d,m,k,vol]
 return [len(offsets),count,0,offsets[-1],'','',0]
def go():
 rows=[]
 for name in ['prox','dist','F3']:
  a,b,pending=select(name)
  for mode in ['installed','delayed']:
   left=[n for n in b if mode=='installed'or n not in pending]
   for vec in itertools.product([-1,0,1],repeat=3):
    if not any(vec):continue
    r=path(a,left,vec)
    rows.append([name,mode,.2,*vec,len(a),len(left),*r])
   print(name,mode,len(a),len(left),Counter((r[-5],r[-2])for r in rows[-26:]),flush=True)
  for vec in [[0,-1,0],[0,0,1],[0,1,0],[0,-1,1]]:
   left=[n for n in b if n not in pending]
   r=path(a,left,vec,.1)
   rows.append([name,'held',.1,*vec,len(a),len(left),*r])
   print(name,vec,r,flush=True)
 table('cofeed7.csv','harness mode step dirX dirY dirZ moving installed samples pairs blocked first_d_moving_from_seated a b overlap_mm3',rows)
if __name__=='__main__':
 from collections import Counter
 go()
